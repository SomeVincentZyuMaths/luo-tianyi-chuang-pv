"""逐音对齐木又寸的主旋律谱，并测量同一录音上的鼓组、低音及伴奏。"""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path

import mido
import numpy as np
from scipy import fft, ndimage, signal
import soundfile as sf


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MIDI = ROOT / 'midi' / '【洛天依原创】窗【张卡斯】.mid'
AUDIO = ROOT / 'music' / '张卡斯、洛天依 - 窗.mp3'
FPS, RATE, HOP = 60, 44100, 735


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def public_melody(rows):
    midi = mido.MidiFile(MIDI, charset='utf8')
    lyrics, notes, pending = {}, [], defaultdict(list)
    time = 0.
    for msg in midi:
        time += msg.time
        if msg.type == 'lyrics':
            lyrics[round(time, 6)] = msg.text
        if msg.type not in ('note_on', 'note_off'):
            continue
        key = (msg.channel, msg.note)
        if msg.type == 'note_on' and msg.velocity:
            pending[key].append(time)
        else:
            notes.append((pending[key].pop(0), time, msg.note))
    notes.sort()
    if any(pending.values()) or len(notes) != 207:
        raise ValueError('曲谱声部和预期不一致')
    tags = [lyrics[round(n[0], 6)] for n in notes]
    words = [w for row in rows for w in row['words']]
    attacks = [i for i, word in enumerate(tags) if word != '-']
    if len(attacks) != len(words):
        raise ValueError('谱词和逐字歌词数量不匹配')
    aliases = {'满':'漫', 'yang':'漾', 'guo':'过', 'yi':'以', 'wang':'往'}
    if any(aliases.get(tags[i], tags[i]) != w['c'] for i, w in zip(attacks, words)):
        raise ValueError('谱词和录音文字次序不一致')
    original = np.array([notes[i][0] for i in attacks])
    sung = np.array([w['s'] for w in words])
    if np.max(np.abs(original-sung)) > .18:
        raise ValueError('曲谱和发行录音的局部偏差超出预期')
    def warp(t):
        return t + np.interp(t, original, sung-original)
    starts, stops, pitches = np.array(notes).T
    transcribed = np.column_stack((warp(starts), warp(stops), pitches)).astype('f4')
    written = np.full(len(notes), '', dtype='<U1')
    written[attacks] = [w['c'] for w in words]
    tempos = {msg.tempo for tr in midi.tracks for msg in tr if msg.type == 'set_tempo'}
    if len(tempos) != 1:
        raise ValueError('需要分段节拍图')
    print(f'{len(notes)} notes, {len(attacks)} syllables, median shift {np.median(sung-original)*1000:.1f} ms, '
          f'max {max(abs(sung-original))*1000:.1f} ms', flush=True)
    return dict(notes=transcribed, syllables=written, beat=tempos.pop()/1e6)


def spectrum(path, count, size):
    audio, sr = sf.read(path, dtype='float32', always_2d=True)
    if sr != RATE or abs(len(audio)-count*HOP) > HOP*3:
        raise ValueError(f'分轨时间轴不一致 {path.name}')
    # Sum stereo power to preserve panned and anti-phase instruments.
    pad = np.pad(audio, ((size//2, size+HOP), (0,0)))
    windows = np.lib.stride_tricks.sliding_window_view(pad, size, axis=0)[::HOP]
    taper = np.hanning(size).astype('f4')
    result = np.empty((count, size//2+1), 'f4')
    for a in range(0, count, 96):
        block = fft.rfft(windows[a:min(a+96,count)]*taper, axis=-1)
        result[a:a+len(block)] = np.sqrt(np.mean(np.abs(block)**2, axis=1)) / size
    return result, fft.rfftfreq(size, 1/RATE)


def norm(values, floor=.015, pct=97.5):
    reference = max(1e-7, float(np.percentile(values, pct)))
    return np.clip((values/reference-floor)/(1-floor), 0., 1.).astype('f4')


def percussion(path, count):
    mag, freq = spectrum(path, count, 2048)
    result = []
    for name, low, high, distance in [('底鼓',35,147,7), ('军鼓',230,3400,6), ('镲',6000,15500,3)]:
        bins = mag[:, (freq>=low)&(freq<high)]
        power = np.sqrt(np.sum(bins*bins, axis=1))
        change = np.maximum(0., bins-np.vstack((bins[:1], bins[:-1]))).sum(axis=1)
        flux = norm(change, .010, 99)
        baseline = ndimage.median_filter(flux, size=17)
        heights = np.maximum(0., flux - .86*baseline)
        peaks, _ = signal.find_peaks(heights, distance=distance, height=.082, prominence=.065)
        strength = np.sqrt(heights[peaks] * norm(power, .018)[peaks])
        keep = strength > (.13 if name == '军鼓' else .105)
        result.append(np.column_stack((peaks[keep]/FPS, strength[keep])).astype('f4'))
        print(f'{name}: {keep.sum()} transients', flush=True)
    return dict(zip(('kick','snare','hats'),result))


def bass_track(path, count):
    mag, freq = spectrum(path, count, 8192)
    notes = np.arange(25, 56)
    hz = 440*2**((notes-69)/12.)
    floor = ndimage.uniform_filter1d(mag[:,:200], size=19, axis=1)
    whitened = mag[:,:200] / np.maximum(2.0e-5, floor)**.57
    step = freq[1]
    peak = np.zeros((count,len(hz)), 'f4')
    for part, weight in [(1,1.),(2,.45),(3,.27),(4,.13)]:
        indices = hz*part/step
        left = np.floor(indices).astype(int)
        frac = indices-left
        peak += weight * (whitened[:,left]*(1-frac) + whitened[:,left+1]*frac)
    # Keep octave changes only when the harmonic pattern persists.
    lowest = ndimage.median_filter(notes[np.argmax(peak, axis=1)], size=7)
    energy = norm(np.sqrt(np.sum(mag[:,(freq>28)&(freq<280)]**2,axis=1)), .032)
    return np.column_stack((lowest,energy)).astype('f4')


def instrument(path, count):
    mag, freq = spectrum(path, count, 2048)
    edges = np.geomspace(115,9400,17)
    bands = np.stack([np.sqrt(np.sum(mag[:,(freq>=a)&(freq<b)]**2,axis=1))
                      for a,b in zip(edges,edges[1:])],axis=1)
    scale = np.maximum(1.e-5, np.percentile(bands,97,axis=0))
    # Partially equalise the columns, preserving the instrument's spectral colour.
    balanced = bands / (scale**.50 * float(scale.max())**.50)
    energy = norm(np.linalg.norm(bands,axis=1), .026)
    bands = np.clip(balanced,0,1)**.68 * np.minimum(1.,energy[:,None]*8.)
    return np.column_stack((energy,bands)).astype('f4')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dest', type=Path, default=HERE/'data'/'arrangement.npz')
    target = parser.parse_args().dest
    rows = json.loads((ROOT/'src/v1/data/aligned.json').read_text('utf8'))
    with np.load(ROOT/'src/v7/data/music.npz') as old:
        count = len(old['lead'])
        if str(old['audio_sha256']) != digest(AUDIO):
            raise ValueError('音源与 V7 分轨不一致')
    old = ROOT/'output/V7/分轨'
    new = ROOT/'output/V7.2/分轨'
    result = public_melody(rows)
    result.update(percussion(next(old.glob('03 *.flac')),count))
    result['bass'] = bass_track(next(old.glob('04 *.flac')),count)
    for name, prefix in [('lead_timbre','01'),('harmony_timbre','02')]:
        result[name] = instrument(next(old.glob(prefix+' *.flac')),count)
    for name, prefix in [('piano','01'),('guitar','02'),('residual','03')]:
        result[name] = instrument(next(new.glob(prefix+' *.flac')),count)
    target.parent.mkdir(exist_ok=True,parents=True)
    np.savez_compressed(target, fps=FPS, audio_sha=digest(AUDIO), midi_sha=digest(MIDI), **result)


if __name__ == '__main__':
    main()
