"""Audio-derived controls, sampled at the same 60 Hz as the picture."""
from pathlib import Path
import subprocess

import numpy as np


SOURCE = Path(__file__).resolve().parent
PROJECT = SOURCE.parents[1]
DATA = SOURCE.parent / 'v1' / 'data'
AUDIO = PROJECT / 'music' / '张卡斯、洛天依 - 窗.mp3'
FPS = 60
BAND_COUNT = 32


def spectrum(audio, count):
    rate, size = 24000, 2048
    result = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', str(audio), '-vn',
                             '-ac', '1', '-ar', str(rate), '-f', 'f32le', 'pipe:1'],
                            stdout=subprocess.PIPE, check=True)
    signal = np.frombuffer(result.stdout, '<f4')
    padded = np.pad(signal, (size // 2, size))
    windows = np.lib.stride_tricks.sliding_window_view(padded, size)[::rate // FPS][:count]
    window = np.hanning(size).astype('f4')
    edges = np.round(np.geomspace(45, 9800, BAND_COUNT + 1) * size / rate).astype(int)
    levels = np.zeros((count, BAND_COUNT), dtype='f4')
    for start in range(0, len(windows), 200):
        chunk = np.abs(np.fft.rfft(windows[start:start + 200] * window))
        for j, (lo, hi) in enumerate(zip(edges, edges[1:])):
            levels[start:start + len(chunk), j] = np.sqrt(np.mean(chunk[:, lo:max(hi, lo + 1)] ** 2, axis=1))
    db = 20 * np.log10(np.maximum(levels, 1e-5))
    ceiling = np.maximum(np.percentile(db, 97, axis=0), -24)
    return np.clip((db - ceiling + 41) / 41, 0, 1).astype('f4')


def impulses(curve, minimum, spacing):
    out = np.zeros_like(curve)
    last = -spacing
    for i in range(2, len(curve) - 2):
        if curve[i] < minimum or curve[i] != max(curve[i - 2:i + 3]):
            continue
        if i - last < spacing:
            if curve[i] <= out[last]:
                continue
            out[last] = 0
        out[i] = curve[i]
        last = i
    return out


class Score:
    def __init__(self):
        info = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'a:0',
                                        '-show_entries', 'stream=duration', '-of', 'csv=p=0', str(AUDIO)])
        self.duration = float(info)
        self.count = int(np.ceil(self.duration * FPS))
        t = np.arange(self.count) / FPS
        with np.load(DATA / 'motion.npz') as track:
            source_t = np.arange(len(track['drums'])) * .01
            drum, bass = [np.interp(t, source_t, track[k]) for k in ('drums', 'bass')]
        self.bands = spectrum(AUDIO, self.count)
        # Trace real attacks, including small acoustic attacks where the drum stem falls silent.
        prev = np.maximum(np.arange(len(t)) - 2, 0)
        rise = np.maximum(drum - drum[prev], 0)
        kick = impulses(np.clip(rise * 1.35, 0, 1), .081, 7)
        flux = np.maximum(self.bands - self.bands[prev], 0)[:, 3:27].mean(axis=1)
        pluck = impulses(np.clip(flux * 2.2, 0, .26), .074, 12)
        attack = np.maximum(kick, pluck * (1 - .82 * drum))
        kt = np.arange(45) / FPS
        spring = np.sin(kt * 22) * np.exp(-kt * 8.5)
        spring /= spring.max()
        self.lift = np.convolve(attack, spring)[:len(t)]
        signed = attack.copy()
        signed[np.flatnonzero(attack)[1::2]] *= -.75
        self.rock = np.convolve(signed, spring)[:len(t)]
        self.flash = np.minimum(1, np.convolve(attack, np.exp(-kt * 12))[:len(t)])
        self.bass = np.convolve(bass, np.ones(7) / 7, mode='same')
        # Fast attack, slower release for the drawn spectrum.
        for i in range(1, len(self.bands)):
            self.bands[i] = np.maximum(self.bands[i] * .88 + self.bands[i - 1] * .12,
                                       self.bands[i - 1] * .88)
