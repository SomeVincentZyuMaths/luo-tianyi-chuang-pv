"""Render lossless YUV in blocks and encode after releasing the OpenGL context."""
import argparse
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import numpy as np

from v4.film import AUDIO, COLOR, FPS, encoder
from render import check_palette
from directions import Director

WIDTH,HEIGHT = 1920,1080
FRAME_BYTES = WIDTH*HEIGHT*3//2
CHECKS = (4.3,15.7,37.6,50.383333,95.1,107.4,111.4,124.6)
CHECK_FRAMES = {round(t*FPS) for t in CHECKS}


def render_block(film_type,work,path,start,stop,resume=False):
    film = film_type(work,WIDTH,HEIGHT)
    count = film.score.count + getattr(film_type,'tail_frames',0)
    if not 0 <= start < stop <= count:
        raise ValueError('渲染帧范围超出歌曲')
    clock = time.monotonic()
    mode='r+b' if resume and path.exists() else 'w+b'
    with path.open(mode,buffering=4*1024*1024) as out:
        saved=path.stat().st_size//FRAME_BYTES
        if saved>stop-start:
            raise ValueError('无损分段超过指定帧范围')
        if saved:
            for offset in sorted({0,saved//2,saved-1}):
                out.seek(offset*FRAME_BYTES)
                prior=np.frombuffer(out.read(FRAME_BYTES),'u1').astype('i2')
                current=np.frombuffer(film.yuv(start+offset),'u1')
                if np.abs(prior-current).mean()>.15:
                    raise ValueError(f'无损分段与当前场景不匹配，帧 {start+offset}')
            print(f'已复核 {saved} 帧，从第 {start+saved+1} 帧继续',flush=True)
        out.seek(saved*FRAME_BYTES)
        out.truncate()
        for frame in range(start+saved,stop):
            out.write(film.yuv(frame))
            if (frame+1)%300 == 0 or frame==stop-1:
                fps=(frame-start-saved+1)/max(.001,time.monotonic()-clock)
                print(f'{frame+1}/{count} frames, {fps:.1f} fps',flush=True)
    expected=(stop-start)*FRAME_BYTES
    if path.stat().st_size!=expected:
        raise ValueError(f'Incomplete raw block {path.name}')


class PictureReferences:
    width,height = WIDTH,HEIGHT

    def __init__(self,folder):
        self.folder=folder

    def yuv(self,frame):
        return (self.folder/f'check-{frame}.yuv').read_bytes()


def encode_block(raw,destination,start,stop,cuts,codec):
    if raw.stat().st_size!=(stop-start)*FRAME_BYTES:
        raise ValueError(f'无损分段不完整 {raw.name}')
    with raw.open('rb') as stream:
        for frame in sorted(CHECK_FRAMES):
            if start<=frame<stop:
                stream.seek((frame-start)*FRAME_BYTES)
                (destination.parent/f'check-{frame}.yuv').write_bytes(stream.read(FRAME_BYTES))
    keys=[float(sec)-start/FPS for sec in cuts if start/FPS<sec<stop/FPS]
    force=['-force_key_frames',','.join(f'{v:.6f}' for v in keys)] if keys else []
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-filter_threads','1',
        '-threads','1','-f','rawvideo','-pixel_format','yuv420p','-video_size',f'{WIDTH}x{HEIGHT}',
        '-framerate',str(FPS),*COLOR,'-i',str(raw),'-an',*codec,'-g','120',*force,'-profile:v','high',
        '-pix_fmt','yuv420p',*COLOR,'-video_track_timescale','60000',str(destination)],check=True)


def assemble(parts,folder,output,film_type):
    sources=['ffconcat version 1.0']
    for i,(name,count) in enumerate(parts):
        sources.append('file '+name)
        if i<len(parts)-1:
            if count%FPS:raise ValueError('中间分段必须落在整秒')
            sources.append(f'duration {count//FPS}')
    manifest=folder/'frames.ffconcat'
    manifest.write_text('\n'.join(sources)+'\n','ascii')
    audio_filter=[]
    if getattr(film_type,'tail_frames',0):
        samples=sum(length for _,length in parts)*(48000//FPS)
        audio_filter=['-af',f'aresample=48000,apad=whole_len={samples},atrim=end_sample={samples}']
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','1','-i',str(manifest),
        '-i',str(AUDIO),'-map','0:v:0','-map','1:a:0','-c:v','copy','-video_track_timescale','60000',
        *audio_filter,'-c:a','aac','-b:a','320k','-ar','48000','-ac','2','-movflags','+faststart',
        '-metadata','title='+film_type.title,'-metadata','artist=张卡斯、洛天依',
        '-metadata','comment='+film_type.comment,str(output)],check=True)
    check_palette(PictureReferences(folder),output,CHECKS)


def export(work,output,film_type,window_camera):
    duration=float(subprocess.check_output(['ffprobe','-v','error','-select_streams','a:0',
                   '-show_entries','stream=duration','-of','csv=p=0',str(AUDIO)]))
    count=math.ceil(duration*FPS)
    cuts=Director(window_camera()).starts
    codec=encoder()
    if 'libx264' in codec:
        codec+=['-threads:v','2','-x264-params','rc-lookahead=8:sync-lookahead=2']
    # Integer-second joins keep the concat demuxer's microsecond time base exact at 60 fps.
    available=shutil.disk_usage(work).free-700*1024**2
    seconds=min(32,available//(FRAME_BYTES*FPS))
    if seconds<1:
        raise OSError('工作盘没有足够空间容纳一秒的无损画面与待发布的成片')
    print(f'分段渲染，每段至多 {seconds} 秒，视频编码器 {codec[1]}',flush=True)
    with tempfile.TemporaryDirectory(dir=work,prefix='optical-passes-') as tmp:
        folder=Path(tmp)
        parts=[]
        raw=folder/'picture.yuv'
        for i,start in enumerate(range(0,count,seconds*FPS)):
            stop=min(count,start+seconds*FPS)
            subprocess.run([sys.executable,'-B','-u',str(Path(__file__).with_name('film.py')),
                            str(work),str(raw),'--range',str(start),str(stop)],check=True)
            name=f'part-{i:02d}.mp4'
            encode_block(raw,folder/name,start,stop,cuts,codec)
            parts.append((name,stop-start))
            raw.unlink()
        assemble(parts,folder,output,film_type)


def main(film_type,window_camera):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('work',type=Path)
    parser.add_argument('output',type=Path)
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--frames',nargs='+',type=float)
    mode.add_argument('--range',dest='interval',nargs=2,type=int,metavar=('FIRST','STOP'))
    parser.add_argument('--resume-partial',action='store_true',help='核对并续写指定范围的无损帧')
    args=parser.parse_args()
    work,output=args.work.resolve(),args.output.resolve()
    if args.interval:
        render_block(film_type,work,output,*args.interval,resume=args.resume_partial)
    elif args.frames:
        film=film_type(work)
        for t in args.frames:
            if not 0<=t<film.score.duration:parser.error('Frame outside the song')
            path=output if len(args.frames)==1 and output.suffix.lower()=='.png' else output/f'{t:07.3f}.png'
            path.parent.mkdir(parents=True,exist_ok=True)
            film.image(min(round(t*FPS),film.score.count-1)).save(path)
    else:
        export(work,output,film_type,window_camera)
