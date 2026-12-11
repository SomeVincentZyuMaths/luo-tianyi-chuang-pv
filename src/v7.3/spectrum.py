"""Measure 96 non-overlapping auditory bands in the original stereo recording at 60 fps."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

import numpy as np


HERE = Path(__file__).resolve().parent
AUDIO = HERE.parents[1]/'music'/'张卡斯、洛天依 - 窗.mp3'
DEST = HERE/'data'/'spectrum.npz'
FPS, CHANNELS = 60, 96
LOW, HIGH = 25., 20000.


def band_power(audio, rate, count, edges):
    # Equal distances on the ERB-rate scale. Each value is the energy of its own
    # interval. A partially covered FFT bin contributes only its overlap fraction.
    center = np.sqrt(edges[:-1]*edges[1:])
    data = np.zeros((count,len(center)),dtype='f4')
    hop = rate//FPS
    for size, select in ((8192,center<260), (4096,(center>=260)&(center<2100)), (1024,center>=2100)):
        bins = np.fft.rfftfreq(size,1./rate)
        step = rate/size
        intervals = []
        for j in np.flatnonzero(select):
            first = max(0,int(np.floor(edges[j]/step-.5)))
            last = min(len(bins),int(np.ceil(edges[j+1]/step+.5))+1)
            f = bins[first:last]
            w = np.maximum(0.,np.minimum(f+step/2,edges[j+1])-np.maximum(f-step/2,edges[j]))/step
            intervals.append((j,slice(first,last),w.astype('f4')))
        window = np.hanning(size).astype('f4')
        norm = 2./(size*float(np.dot(window,window)))
        pad = np.pad(audio,((size//2,size+hop),(0,0)))
        windows = np.lib.stride_tricks.sliding_window_view(pad,size,axis=0)[::hop]
        for start in range(0,count,96):
            stop = min(count,start+96)
            transformed = np.fft.rfft(windows[start:stop]*window,axis=-1)
            power = np.mean(transformed.real**2 + transformed.imag**2,axis=1)*norm
            for j,part,weights in intervals:
                data[start:stop,j] = power[:,part]@weights
    return data


def meter_response(power):
    db = 10.*np.log10(np.maximum(1e-12,power))
    # Moderately equalise by band, with an absolute floor for codec noise.
    ceiling = np.maximum(np.percentile(db,97.5,axis=0),-47.)
    floor = np.maximum(ceiling-40.,-72.)
    target = np.clip((db-floor)/(ceiling-floor),0.,1.)**1.36
    values = target.astype('f4')
    for i in range(1,len(values)):
        values[i] = np.maximum(.87*target[i]+.13*values[i-1],.836*values[i-1])
    return values


def analyze(audio_path, destination):
    info = json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','a:0',
        '-show_entries','stream=sample_rate,channels,duration','-of','json',str(audio_path)]))['streams'][0]
    rate = int(info['sample_rate'])
    if int(info['channels'])!=2 or rate%FPS or rate/2<HIGH:
        raise ValueError('此版本的分析需要原来的立体声音源、整数帧采样步长和 20 kHz 带宽')
    count = int(np.ceil(float(info['duration'])*FPS))
    raw = subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',str(audio_path),
        '-map','0:a:0','-ac','2','-ar',str(rate),'-f','f32le','-'])
    audio = np.frombuffer(raw,'<f4').reshape(-1,2)
    if abs(len(audio)-count*(rate//FPS))>2*(rate//FPS):
        raise ValueError('解码时长与画面不同步')
    edges = 229.*np.expm1(np.linspace(np.log1p(LOW/229.),np.log1p(HIGH/229.),CHANNELS+1))
    values = meter_response(band_power(audio,rate,count,edges))
    if not np.isfinite(values).all() or np.any(np.ptp(values,axis=0)<.02):
        raise ValueError('频带无有效响应')
    destination.parent.mkdir(parents=True,exist_ok=True)
    np.savez_compressed(destination,levels=values.astype('f2'),edges=edges.astype('f4'),
                        sample_rate=rate,fps=FPS,audio_sha=hashlib.sha256(audio_path.read_bytes()).hexdigest())
    print(f'{count} frames, {CHANNELS} stereo bands, {edges[0]:.0f}–{edges[-1]:.0f} Hz @ {rate} Hz',flush=True)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=DEST)
    analyze(AUDIO,parser.parse_args().output)
