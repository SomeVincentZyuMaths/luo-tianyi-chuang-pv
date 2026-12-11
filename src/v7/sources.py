"""Separate the local master into instrument stems, then estimate lead and backing vocals."""
import argparse
import hashlib
import os
from pathlib import Path
import subprocess
from urllib.request import urlopen

import numpy as np
import soundfile as sf
import torch
from demucs.apply import apply_model
from demucs.pretrained import get_model

HERE = Path(__file__).resolve().parent
AUDIO = HERE.parents[1] / 'music' / '张卡斯、洛天依 - 窗.mp3'
RATE = 44100
MODELS = {
    'karaoke.onnx': (
        'https://github.com/TRvlvr/model_repo/releases/download/all_public_uvr_models/UVR_MDXNET_KARA_2.onnx',
        'bf32e15105a09c0f7dddd2b67346146334d6f3ecb399ed7638eba2ab07cbf5f4'),
    'basic-pitch.onnx': (
        'https://raw.githubusercontent.com/spotify/basic-pitch/main/basic_pitch/saved_models/icassp_2022/nmp.onnx',
        '2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec'),
}


def model_file(work, name):
    url, digest = MODELS[name]
    path = work / name
    if not path.is_file():
        with urlopen(url, timeout=90) as response:
            data = response.read()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f'Unexpected download for {name}')
        path.write_bytes(data)
    elif hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Unexpected model file {path}')
    return path


def session(path):
    import openvino as ov
    core = ov.Core()
    return core.compile_model(str(path), 'CPU', {'INFERENCE_NUM_THREADS':6, 'INFERENCE_PRECISION_HINT':'f32'})


def separate_band(work):
    source = subprocess.check_output(['ffmpeg', '-nostdin', '-v', 'error', '-i', str(AUDIO),
                                      '-vn', '-ar', str(RATE), '-ac', '2', '-f', 'f32le', '-'])
    audio = torch.from_numpy(np.frombuffer(source, '<f4').reshape(-1, 2).T.copy())
    mid = audio.mean(dim=0)
    mean, scale = mid.mean(), mid.std().clamp_min(1e-8)
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    model = get_model('htdemucs').eval()
    with torch.inference_mode():
        tracks = apply_model(model, ((audio - mean) / scale)[None], device=device,
                             shifts=0, split=True, overlap=.25, progress=False)[0].cpu()
    for name, track in zip(model.sources, tracks):
        sf.write(work / (name+'.wav'), (track * scale + mean).numpy().T, RATE, subtype='FLOAT')
    print(f'HTDemucs ({device}): {model.sources}, {audio.shape[1]} samples', flush=True)


def split_voices(work):
    voice, rate = sf.read(work/'vocals.wav', dtype='float32', always_2d=True)
    assert rate == RATE
    model = session(model_file(work, 'karaoke.onnx'))
    # UVR's KARA_2 retains backing vocals in its karaoke output. Run it on the isolated vocals.
    n_fft, hop, freq_bins, frames = 5120, 1024, 2048, 256
    length = hop*(frames-1)
    trim = n_fft//2
    usable = length-2*trim
    stride = usable//2
    stereo = torch.from_numpy(voice.T.copy())
    padded = torch.nn.functional.pad(stereo, (trim, length))
    taper = np.hanning(usable+2)[1:-1].astype('f4').clip(.0001)
    waveform = np.zeros_like(voice.T)
    weight = np.zeros(len(voice), 'f4')
    window = torch.hann_window(n_fft)
    for start in range(0, len(voice), stride):
        block = padded[:, start:start+length]
        stft = torch.stft(block, n_fft, hop, window=window, center=True, return_complex=True)
        channels = torch.view_as_real(stft[:, :freq_bins]).permute(0,3,1,2).reshape(1,4,freq_bins,frames).contiguous().numpy()
        channels[:, :, :3] = 0
        recovered = model([channels])[model.output(0)].reshape(2,2,freq_bins,frames)
        complex_bins = torch.view_as_complex(torch.from_numpy(recovered).permute(0,2,3,1).contiguous())
        complex_bins = torch.nn.functional.pad(complex_bins, (0,0,0,n_fft//2+1-freq_bins))
        signal = torch.istft(complex_bins,n_fft,hop,window=window,length=length).numpy()[:,trim:-trim]
        stop = min(len(voice), start+usable)
        fade = taper[:stop-start]
        waveform[:,start:stop] += signal[:,:stop-start]*fade
        weight[start:stop] += fade
    backing = (waveform / weight * 1.065).T
    sf.write(work/'backing.wav', backing, rate, subtype='FLOAT')
    sf.write(work/'lead.wav', voice-backing, rate, subtype='FLOAT')
    print('KARA_2: lead and backing estimates aligned to original PCM', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('work', type=Path)
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--voices-only', action='store_true')
    group.add_argument('--band-only', action='store_true')
    args = parser.parse_args()
    args.work.mkdir(parents=True, exist_ok=True)
    torch.set_num_threads(min(8, os.cpu_count() or 1))
    if not args.voices_only:
        separate_band(args.work)
    if not args.band_only:
        split_voices(args.work)
