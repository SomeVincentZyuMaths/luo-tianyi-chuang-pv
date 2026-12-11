"""从同一份发行录音估计六声部模型中的钢琴、吉他和其余伴奏。"""
import argparse
import hashlib
import os
from pathlib import Path
import subprocess

import numpy as np
import soundfile as sf
import torch
from demucs.apply import apply_model
from demucs.pretrained import get_model


ROOT = Path(__file__).resolve().parents[2]
AUDIO = next((ROOT / 'music').glob('*.mp3'))
PARTS = {'piano': '01 钢琴（估分）', 'guitar': '02 吉他（估分）', 'other': '03 其余伴奏（六轨模型估分）'}


def separate(destination):
    data = subprocess.check_output(['ffmpeg', '-nostdin', '-v', 'error', '-i', str(AUDIO),
                                    '-map', '0:a:0', '-ar', '44100', '-ac', '2', '-f', 'f32le', '-'])
    audio = torch.from_numpy(np.frombuffer(data, '<f4').reshape(-1, 2).T.copy())
    ref = audio.mean(0)
    mean, scale = ref.mean(), ref.std().clamp_min(1e-8)
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    torch.set_num_threads(min(8, os.cpu_count() or 1))
    model = get_model('htdemucs_6s').eval()
    with torch.inference_mode():
        stems = apply_model(model, ((audio-mean)/scale)[None], device=device,
                            shifts=0, overlap=.25, split=True, progress=False)[0].cpu()
    estimates = [((stems[model.sources.index(key)] * scale) + mean).numpy().T for key in PARTS]
    gain = min(1., .995/max(.001, *(float(np.max(np.abs(track))) for track in estimates)))
    destination.mkdir(parents=True, exist_ok=True)
    for label, track in zip(PARTS.values(), estimates):
        path = destination / (label + '.flac')
        staged = path.with_suffix('.part')
        sf.write(staged, track * gain, 44100, format='FLAC', subtype='PCM_24')
        decoded, rate = sf.read(staged, dtype='float32', always_2d=True)
        if rate != 44100 or decoded.shape != track.shape or np.max(np.abs(decoded-track*gain)) > 1.3e-7:
            raise ValueError(f'FLAC 验证失败 {label}')
        staged.replace(path)
        print(f'{label}: {len(track)} samples, rms {np.sqrt(np.mean(track**2)):.5f}', flush=True)
    print(f'{device}, gain {gain:.6f}, MP3 SHA-256 {hashlib.sha256(AUDIO.read_bytes()).hexdigest()}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=Path)
    separate(parser.parse_args().destination)
