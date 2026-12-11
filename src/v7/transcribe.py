"""Transcribe the separated voices and derive the lighting controls on the 60 fps picture clock."""
import argparse
import hashlib
from pathlib import Path
import subprocess

import mido
import numpy as np
from scipy import ndimage, signal
import soundfile as sf

from sources import AUDIO, HERE, RATE, model_file, session

FPS = 60
STEP = RATE // FPS
FIRST, LAST = 46, 89
PITCHES = np.arange(FIRST, LAST+1)


def levels(samples, count):
    # Centre the RMS window on the same instant as the rendered frame.
    padded = np.pad(samples, (STEP//2, STEP*(count+1)-len(samples)))
    frames = padded[:count*STEP].reshape(count, STEP)
    return np.sqrt(np.mean(frames**2, axis=1))


def gain(values, low, high):
    return np.clip((values-low)/max(.0001,high-low), 0., 1.)


def voice_spectrum(samples, network, count):
    mono = signal.resample_poly(samples, 1, 2).astype('f4')
    window, pad, hop = 43844, 15*256, 142*256
    audio = np.pad(mono, (pad, window))
    times, notes, contours = [], [], []
    for start in range(0, len(mono), hop):
        prediction = network([audio[start:start+window][None,:,None]])
        # Basic Pitch's three output heads have common receptive fields.
        notes.append(prediction[network.output('StatefulPartitionedCall:1')][0,15:-15])
        contours.append(prediction[network.output('StatefulPartitionedCall:0')][0,15:-15])
        times.extend((start+np.arange(len(notes[-1]))*256)/22050.)
    t = np.arange(count)/FPS
    def on_clock(chunks):
        values = np.concatenate(chunks)
        return np.stack([np.interp(t,times,x,right=0.) for x in values.T],axis=1).astype('f4')
    return on_clock(notes), on_clock(contours)


def trace(notes, contour, rms, noise_floor, other_pitch=None, other_rms=None):
    estimates = notes[:, PITCHES-21].copy()
    amp = gain(20*np.log10(np.maximum(rms, 1.e-7)), noise_floor, noise_floor+14.)
    gate = .22
    if other_pitch is not None:
        distance = np.abs(PITCHES[None,:]-other_pitch[:,None])
        # Same notes, particularly echo and unison doubling, are not identifiable counterpoint.
        estimates[distance < 1.65] = 0.
        ratio = 20*np.log10((rms+1.e-6)/(other_rms+.0001))
        amp *= gain(ratio,-29.,-16.)
        amp *= ndimage.maximum_filter1d((other_pitch>0).astype('f4'),size=49)
        gate = .28
    emission = estimates * amp[:,None]
    # A rest competes with the actual note posteriors; a path can end at any frame.
    evidence = np.column_stack((emission, np.full(len(notes),gate)))
    jump = np.minimum(.58, .16+.047*np.abs(PITCHES[:,None]-PITCHES))
    np.fill_diagonal(jump, 0.)
    penalty = np.pad(jump, ((0,1),(0,1)), constant_values=.31)
    penalty[-1,-1] = 0.
    prev = np.zeros(len(PITCHES)+1)
    parents = np.empty(evidence.shape, dtype='u1')
    for i, row in enumerate(evidence):
        scores = prev[:,None] - penalty
        parents[i] = scores.argmax(axis=0)
        prev = scores.max(axis=0) + np.log(np.maximum(.003,row))
        prev -= prev.max()
    path = np.empty(len(notes), dtype=int)
    state = prev.argmax()
    for i in range(len(notes)-1,-1,-1):
        path[i], state = state, parents[i,state]
    voiced = path < len(PITCHES)
    active = np.flatnonzero(voiced)
    centers = PITCHES[path[active]]
    fine = (centers-21)*3
    offsets = np.arange(-2,3)
    weights = contour[active[:,None],fine[:,None]+offsets]**2
    bend = (weights@offsets) / np.maximum(.00001,3.*weights.sum(axis=1))
    pitch = np.zeros(len(notes),'f4')
    confidence = np.zeros_like(pitch)
    pitch[active] = centers + np.clip(bend,-.47,.47)
    confidence[active] = np.clip((emission[active,path[active]]-.10)/.53,.18,1.)
    borders = np.flatnonzero(np.diff(np.r_[False,voiced,False])).reshape(-1,2)
    for start,stop in borders:
        if stop-start < (7 if other_pitch is not None else 4):
            pitch[start:stop] = confidence[start:stop] = 0.
    return pitch,confidence


def reject_bleed(work, backing, pitch, power):
    accompaniment = np.zeros_like(backing)
    for name in ('bass','other','drums'):
        audio,_ = sf.read(work/(name+'.wav'),dtype='float32',always_2d=True)
        accompaniment += audio.mean(axis=1)
    size = 8192
    taper = np.hanning(size).astype('f4')
    def windows(data):
        padded = np.pad(data,(size//2,size+STEP))
        return np.lib.stride_tricks.sliding_window_view(padded,size)[::STEP]
    left,right = windows(backing),windows(accompaniment)
    active = np.flatnonzero(pitch)
    coherent = np.zeros(len(pitch),'f4')
    for start in range(0,len(active),80):
        frames=active[start:start+80]
        fundamental=440.*2.**((pitch[frames]-69.)/12.)
        bins=np.rint(fundamental[:,None]*np.arange(1,8)*size/RATE).astype(int)
        bins=(bins[:,:,None]+np.arange(-1,2)).reshape(len(frames),-1)
        indexes=np.arange(len(frames))[:,None]
        a=np.fft.rfft(left[frames]*taper)[indexes,bins]
        b=np.fft.rfft(right[frames]*taper)[indexes,bins]
        ea=np.square(np.abs(a)).sum(axis=1)
        eb=np.square(np.abs(b)).sum(axis=1)
        corr=np.abs((a*b.conj()).sum(axis=1))/np.sqrt(np.maximum(.000001,ea*eb))
        coherent[frames]=corr*(eb>5.*ea)
    bleed=ndimage.median_filter(coherent,size=7)>.78
    pitch[bleed]=0.
    power[bleed]=0.
    for start,stop in np.flatnonzero(np.diff(np.r_[False,pitch>0,False])).reshape(-1,2):
        if stop-start<7:
            pitch[start:stop]=power[start:stop]=0.


def hits(values, width, release):
    # Positive flux with a causal release. The light opens on the detected transient.
    earlier = np.maximum(0,np.arange(len(values))-width)
    change = np.maximum(0,values-values[earlier])
    threshold = max(.00001,np.percentile(change,84))
    peak = max(threshold+.00001,np.percentile(change,99))
    impulses = gain(change,threshold,peak)
    for i in range(1,len(impulses)):
        impulses[i] = max(impulses[i], impulses[i-1]*release)
    return impulses


def instruments(work,count):
    def read(name):
        stereo, rate = sf.read(work/(name+'.wav'),dtype='float32',always_2d=True)
        assert rate == RATE
        return stereo.mean(axis=1)
    def band(audio, lo, hi):
        sos = signal.butter(3, [lo,hi], fs=RATE, btype='bandpass', output='sos')
        return levels(signal.sosfiltfilt(sos,audio).astype('f4'),count)
    bass = band(read('bass'),32,295)
    bass = gain(np.log1p(bass*32.),.06,np.percentile(np.log1p(bass*32.),96))
    drums = read('drums')
    return {'bass':ndimage.gaussian_filter1d(bass,2.4), 'kick':hits(band(drums,38,190),2,.87),
            'metal':hits(band(drums,5100,13900),1,.83),
            'pluck':hits(band(read('other'),450,5900),2,.89)}


def save_midi(path, parts):
    midi = mido.MidiFile(type=1,ticks_per_beat=480)
    tempo = mido.MidiTrack()
    tempo.append(mido.MetaMessage('set_tempo',tempo=500000))
    midi.tracks.append(tempo)
    for channel,(name,pitch,energy) in enumerate(parts):
        track = mido.MidiTrack()
        midi.tracks.append(track)
        track.name = name
        track.append(mido.Message('program_change',channel=channel,program=(73,52)[channel]))
        semitone = np.rint(pitch).astype(int)
        edges = np.flatnonzero(np.diff(np.r_[0,semitone,0]))
        last_tick = 0
        for start,stop in zip(edges[:-1],edges[1:]):
            note = semitone[start]
            if not note or stop-start < 4:
                continue
            on,off = start*16,stop*16  # 960 ticks/sec at 120 BPM
            track.append(mido.Message('note_on',channel=channel,note=int(note),time=on-last_tick,
                                      velocity=int(43+58*energy[start:stop].mean())))
            track.append(mido.Message('note_off',channel=channel,note=int(note),time=off-on))
            last_tick = off
    midi.save(path)


def analyze(work, destination):
    duration = float(subprocess.check_output(['ffprobe','-v','error','-select_streams','a:0',
                     '-show_entries','stream=duration','-of','csv=p=0',str(AUDIO)]))
    count = int(np.ceil(duration*FPS))
    network = session(model_file(work,'basic-pitch.onnx'))
    results = {}
    lead_rms = None
    for name in ('lead','backing'):
        data,rate = sf.read(work/(name+'.wav'), dtype='float32', always_2d=True)
        assert rate == RATE
        mid = data.mean(axis=1)
        rms = levels(np.sqrt(np.mean(data*data,axis=1)),count)
        cache = work/(name+'-pitch.npz')
        fingerprint=hashlib.sha256(data.tobytes()).hexdigest()
        note=contour=None
        if cache.is_file():
            with np.load(cache) as saved:
                if 'fingerprint' in saved and str(saved['fingerprint'])==fingerprint:
                    note,contour = saved['note'],saved['contour']
        if note is None:
            note,contour = voice_spectrum(mid,network,count)
            np.savez(cache,note=note,contour=contour,fingerprint=fingerprint)
        if name=='lead':
            pitch,power = trace(note,contour,rms,-47.)
            lead_rms = rms
        else:
            pitch,power = trace(note,contour,rms,-52.,results['lead'],lead_rms)
            reject_bleed(work,mid,pitch,power)
        results[name],results[name+'_power'] = pitch,power
        print(f'{name}: {np.count_nonzero(pitch)/FPS:.2f} seconds of voiced pitch',flush=True)
    results.update(instruments(work,count))
    destination.mkdir(exist_ok=True, parents=True)
    np.savez_compressed(destination/'music.npz', audio_sha256=hashlib.sha256(AUDIO.read_bytes()).hexdigest(),
                        fps=FPS, **{k:np.asarray(v,'f4') for k,v in results.items()})
    save_midi(destination/'voices.mid',[(name,results[k],results[k+'_power'])
                                      for name,k in [('Luo Tianyi - lead','lead'),('Backing voice estimate','backing')]])


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('work',type=Path)
    cli.add_argument('--output',type=Path,default=HERE/'data')
    args=cli.parse_args()
    analyze(args.work,args.output)
