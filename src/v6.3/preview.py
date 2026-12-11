"""Build and check a 20-second travelling-camera sample from the verified cut."""
import argparse
from fractions import Fraction
from pathlib import Path
import subprocess
import sys

import numpy as np

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/'v3'),str(HERE.parent/'v2.1')]
from verify import audio_alignment,decoded_audio,ffprobe

FPS=60
# Start and length in source video frames. The assembled sample is exactly 1,200 frames.
CLIPS=((735,294),(1647,180),(2973,156),(6345,306),(7248,264))


def picture(file,frame):
    return np.frombuffer(subprocess.check_output(['ffmpeg','-nostdin','-v','error','-threads','1',
        '-ss',f'{frame/FPS:.6f}','-i',str(file),'-frames:v','1','-vf','scale=320:180',
        '-pix_fmt','rgb24','-f','rawvideo','pipe:1']),'u1').astype('i2')


def verify(movie,preview):
    streams=ffprobe(preview,'-show_streams')['streams']
    video=next(s for s in streams if s['codec_type']=='video')
    audio=next(s for s in streams if s['codec_type']=='audio')
    count=sum(length for _,length in CLIPS)
    pts=sorted(int(row['pts']) for row in ffprobe(preview,'-select_streams','v:0','-show_packets',
               '-show_entries','packet=pts')['packets'])
    step=Fraction(1,FPS)/Fraction(video['time_base'])
    if (video['width'],video['height'],Fraction(video['avg_frame_rate']),video['color_space'])!=(1920,1080,FPS,'bt709') or pts!=[i*step for i in range(count)]:
        raise ValueError('看样画幅、色彩或逐帧时间戳异常')
    if audio['codec_name']!='aac' or int(audio['sample_rate'])!=48000 or abs(float(audio['duration'])-count/FPS)>.002:
        raise ValueError('看样音轨时长或格式异常')
    subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-threads','2','-i',str(preview),
                    '-f','null','-'],check=True)
    audio_ref=decoded_audio(movie)
    timeline=0
    errors=[]
    for start,length in CLIPS:
        for offset in (5,length//2,length-6):
            diff=picture(movie,start+offset)-picture(preview,timeline+offset)
            errors.append(np.abs(diff).mean())
        audio_alignment(preview,audio_ref,(start-timeline)/FPS,[(timeline+24)/FPS,(timeline+length-64)/FPS])
        timeline+=length
    if max(errors)>4.0:raise ValueError(f'看样与原帧不符 {max(errors):.2f}')
    print(f'看样 {count} 帧，5 处剪辑的 15 个画面对照通过，最大 RGB 平均误差 {max(errors):.2f}',flush=True)


def create(movie,output):
    from render import encoder
    selects='+'.join(f'between(n,{start},{start+length-1})' for start,length in CLIPS)
    cuts=['[0:v]select=\''+selects+'\',setpts=N/(60*TB)[v]']
    cuts+=['[0:a]aresample=48000,asplit=5'+''.join(f'[a{i}]' for i in range(len(CLIPS)))]
    for i,(start,length) in enumerate(CLIPS):
        cuts.append(f'[a{i}]atrim=start_sample={start*800}:end_sample={(start+length)*800},'
                    f'asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={length/FPS-.008:.6f}:d=0.008[s{i}]')
    cuts.append(''.join(f'[s{i}]' for i in range(len(CLIPS)))+'concat=n=5:v=0:a=1[a]')
    codec=encoder()
    if 'libx264' in codec:codec+=['-threads:v','2']
    joins=np.cumsum([length for _,length in CLIPS[:-1]])/FPS
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-threads','2','-filter_complex_threads','2',
        '-i',str(movie),'-filter_complex',';'.join(cuts),'-map','[v]','-map','[a]',*codec,
        '-g','120','-force_key_frames',','.join(f'{v:.5f}' for v in joins),'-profile:v','high','-pix_fmt','yuv420p',
        '-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
        '-video_track_timescale','60000','-c:a','aac','-b:a','320k','-ar','48000','-ac','2',
        '-movflags','+faststart','-metadata','title=窗 · V6.3 循光 · 运镜看样',str(output)],check=True)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('movie',type=Path)
    cli.add_argument('preview',type=Path)
    cli.add_argument('--verify',action='store_true')
    args=cli.parse_args()
    if not args.verify:create(args.movie,args.preview)
    verify(args.movie,args.preview)
