"""Check both media streams, all video timestamps, audio alignment, and the matching excerpt."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import re
import subprocess

import numpy as np

PROJECT=Path(__file__).resolve().parents[2]
AUDIO=PROJECT/'music'/'张卡斯、洛天依 - 窗.mp3'
SAMPLE_RATE=12000


def ffprobe(file,*args):
    res=subprocess.run(['ffprobe','-v','error',*args,'-of','json',str(file)],check=True,capture_output=True)
    return json.loads(res.stdout)


def decoded_audio(file):
    raw=subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-i',str(file),'-vn','-ac','1',
                        '-ar',str(SAMPLE_RATE),'-f','f32le','pipe:1'],check=True,stdout=subprocess.PIPE).stdout
    return np.frombuffer(raw,'<f4')


def audio_alignment(file,source,base,times):
    test=decoded_audio(file)
    half=round(.055*SAMPLE_RATE);length=round(.72*SAMPLE_RATE)
    stats=[]
    quiet=0
    for t in times:
        start=round(t*SAMPLE_RATE);ref=round((t+base)*SAMPLE_RATE)
        sample=test[start:start+length]
        reference=source[ref:ref+length]
        if len(sample)!=length or len(reference)!=length:
            raise ValueError(f'Audio verification window truncated at {t:.2f}s')
        if np.max(np.abs(reference))<1e-5:
            if np.max(np.abs(sample))>5e-4:
                raise ValueError(f'Expected silence at {t:.2f}s')
            quiet+=1
            continue
        sample=sample-sample.mean()
        band=source[ref-half:ref+length+half]
        corr=np.correlate(band,sample,mode='valid')
        sq=np.concatenate(([0.],np.cumsum(band.astype('f8')**2)))
        norm=np.sqrt(np.maximum(1e-12,sq[length:]-sq[:-length])*max(1.e-12,float(np.dot(sample,sample))))
        corr=corr/norm
        peak=int(np.argmax(corr));offset=(peak-half)/SAMPLE_RATE
        stats.append((abs(offset),float(corr[peak])))
    if quiet:
        print(f'  Audio: {quiet} silent windows matched',flush=True)
    if not stats:
        return
    offset=max(v[0] for v in stats);weakest=min(v[1] for v in stats)
    if offset>.003 or weakest<.96:
        raise ValueError(f'Audio mismatch at {base=} ({stats})')
    print(f'  Audio: {len(stats)} windows, maximum lag {offset*1000:.2f} ms, minimum correlation {weakest:.5f}',flush=True)


def check_one(file,source,preview,tail_frames=0):
    frames=1800 if preview else 8917; duration=30 if preview else 148.608979
    if tail_frames:
        frames+=tail_frames
        duration=frames/60
    streams=ffprobe(file,'-show_streams')['streams']
    v=next(s for s in streams if s['codec_type']=='video');a=next(s for s in streams if s['codec_type']=='audio')
    if (v['codec_name'],v['width'],v['height'],v['pix_fmt'],v.get('color_space'),Fraction(v['avg_frame_rate']))!=('h264',1920,1080,'yuv420p','bt709',60):
        raise ValueError('Unexpected video format')
    if (a['codec_name'],int(a['sample_rate']),a['channels'])!=('aac',48000,2):
        raise ValueError('Unexpected audio format')
    if abs(float(v['duration'])-duration)>1/60 or abs(float(a['duration'])-duration)>1/60:
        raise ValueError(f"Unexpected durations {v['duration']}, {a['duration']}")
    pts=sorted(int(x['pts']) for x in ffprobe(file,'-select_streams','v:0','-show_packets','-show_entries','packet=pts')['packets'])
    step=Fraction(1,60)/Fraction(v['time_base'])
    if step.denominator!=1 or pts!=[i*int(step) for i in range(frames)]:
        raise ValueError('A frame is missing or a presentation timestamp is discontinuous')
    subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-threads','4','-i',str(file),
                    '-map','0:v:0','-map','0:a:0','-f','null','-'],check=True)
    print(f'{file.name}: {frames} continuous 1080p60 frames, video {v["duration"]} s, audio {a["duration"]} s',flush=True)
    secs=[.8,4.8,10.5,18.9,26.5,28.8] if preview else [.8,12.4,27.7,43.3,55.6,70.8,76.8,85.,93.4,107.6,116.6,130.7,143.3,146.6]
    audio_alignment(file,source,67 if preview else 0,secs)
    if tail_frames:
        tail=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-ss',f'{8917/60+.03:.6f}',
            '-i',str(file),'-map','0:a:0','-ar',str(SAMPLE_RATE),'-ac','2','-f','f32le','pipe:1'])
        samples=np.frombuffer(tail,'<f4').reshape(-1,2)
        if len(samples)<(tail_frames/60-.04)*SAMPLE_RATE or np.max(np.abs(samples))>1e-4:
            raise ValueError('片尾双声道静音段不完整')
        print(f'  片尾 {tail_frames} 帧，双声道静音校验通过',flush=True)


def compare_excerpt(full,preview,work):
    name='excerpt-frame-ssim.txt';stats=work/name
    graph=('[0:v]trim=duration=30,setpts=PTS-STARTPTS[main];[1:v]setpts=PTS-STARTPTS[ref];'
           f'[main][ref]ssim=stats_file={name}:shortest=1[out]')
    subprocess.run(['ffmpeg','-nostdin','-v','error','-threads','4','-ss','67','-i',str(full),
                    '-threads','4','-i',str(preview),'-filter_complex_threads','3','-filter_complex',graph,
                    '-map','[out]','-an','-f','null','-'],check=True,cwd=work)
    try:
        values=[float(v) for v in re.findall(r'All:([\d.]+)',stats.read_text('utf-8'))]
    finally:
        stats.unlink(missing_ok=True)
    if len(values)!=1800 or min(values)<.95:
        raise ValueError(f'Excerpt mismatch: {len(values)} frames, min {min(values) if values else None}')
    print(f'  Excerpt: all {len(values)} frames, SSIM mean {np.mean(values):.6f}, minimum {min(values):.6f}',flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--full',type=Path);parser.add_argument('--preview',type=Path)
    parser.add_argument('--work',type=Path,required=True)
    parser.add_argument('--tail-frames',type=int,default=0)
    args=parser.parse_args()
    if not args.full and not args.preview:parser.error('Choose at least one file.')
    src=decoded_audio(AUDIO)
    if args.preview:check_one(args.preview,src,True)
    if args.full:check_one(args.full,src,False,args.tail_frames)
    if args.full and args.preview:compare_excerpt(args.full.resolve(),args.preview.resolve(),args.work.resolve())

if __name__=='__main__':main()
