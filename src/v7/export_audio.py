"""Write aligned 24-bit stereo stems and the two-voice MIDI to a listening folder."""
import argparse
from pathlib import Path
import shutil

import numpy as np
import soundfile as sf

HERE=Path(__file__).resolve().parent
NAMES={'lead':'01 主唱（估分）','backing':'02 和声（估分）','drums':'03 鼓','bass':'04 贝斯','other':'05 其余伴奏'}


def export(work,dest):
    dest.mkdir(parents=True,exist_ok=True)
    info=sf.info(work/'vocals.wav')
    peak=0.
    for key in NAMES:
        with sf.SoundFile(work/(key+'.wav')) as audio:
            if (audio.frames,audio.channels,audio.samplerate)!=(info.frames,2,44100):
                raise ValueError(f'Unexpected audio length or channel count in {key}')
            peak=max(peak,max(float(np.abs(block).max()) for block in audio.blocks(65536,dtype='float32')))
    common_gain=min(1.,.999/peak)
    for key,label in NAMES.items():
        path=dest/(label+'.flac')
        with sf.SoundFile(work/(key+'.wav')) as audio, sf.SoundFile(
                path,'w',samplerate=44100,channels=2,format='FLAC',subtype='PCM_24') as out:
            for block in audio.blocks(65536,dtype='float32'):
                out.write(block*common_gain)
        # Read every sample back; the difference bound allows one 24-bit quantisation step.
        with sf.SoundFile(work/(key+'.wav')) as audio, sf.SoundFile(path) as out:
            if out.frames!=info.frames or out.samplerate!=44100 or out.channels!=2 or out.subtype!='PCM_24':
                raise ValueError(f'Incomplete stem: {label}')
            for block in audio.blocks(65536,dtype='float32'):
                decoded=out.read(len(block),dtype='float32')
                if np.max(np.abs(decoded-block*common_gain))>1.25e-7:
                    raise ValueError(f'Stem audio mismatch: {label}')
    # Both UVR estimates were constructed on the same timeline, before any FLAC gain.
    with sf.SoundFile(work/'vocals.wav') as vocal, sf.SoundFile(work/'lead.wav') as lead, sf.SoundFile(work/'backing.wav') as backing:
        for block in vocal.blocks(65536,dtype='float32'):
            if np.max(np.abs(block-lead.read(len(block),dtype='float32')-backing.read(len(block),dtype='float32')))>2.e-7:
                raise ValueError('The two voices do not reconstruct the vocal stem')
    shutil.copyfile(HERE/'data'/'voices.mid',dest/'主唱与和声（双轨估谱）.mid')
    print(f'5 stereo FLAC files, {info.frames} samples each, common gain {common_gain:.6f}, plus MIDI',flush=True)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('work',type=Path)
    cli.add_argument('dest',type=Path)
    args=cli.parse_args()
    export(args.work,args.dest)
