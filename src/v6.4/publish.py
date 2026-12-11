"""分段渲染 V6.4 并在释放 GL 后编码。"""
import argparse
import importlib.util
import inspect
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('lossless_blocks',HERE.parent/'v6.3'/'export.py')
blocks=importlib.util.module_from_spec(spec)
spec.loader.exec_module(blocks)
from cut import HIT,THROUGH
from directions import Director
from shots import shot_list

CHECKS=(4.3,12.35,14.10,19.1,37.6,50.383333,71.633333,71.70,THROUGH,72.36,75.86,80.28,94.37,111.4,118.6,124.6)
blocks.CHECKS=CHECKS
blocks.CHECK_FRAMES={round(t*blocks.FPS) for t in CHECKS}

def export(work,output,film_type):
    fps=blocks.FPS
    duration=float(subprocess.check_output(['ffprobe','-v','error','-select_streams','a:0',
        '-show_entries','stream=duration','-of','csv=p=0',str(blocks.AUDIO)]))
    song_frames=math.ceil(duration*fps)
    tail_frames=getattr(film_type,'tail_frames',0)
    count=song_frames+tail_frames
    cuts=set(film_type.edit(Director(shot_list())).starts)|{HIT,THROUGH}
    if tail_frames:
        cuts.add(song_frames/fps)
    cuts=sorted(cuts)
    blocks.CHECKS=tuple(sorted(set(CHECKS+getattr(film_type,'extra_picture_checks',()))))
    blocks.CHECK_FRAMES={round(t*fps) for t in blocks.CHECKS}
    entry=Path(inspect.getfile(film_type)).resolve()
    codec=blocks.encoder()
    if 'libx264' in codec: codec+=['-threads:v','2','-x264-params','rc-lookahead=8:sync-lookahead=2']
    seconds=min(32,(shutil.disk_usage(work).free-1024**3)//(blocks.FRAME_BYTES*fps))
    if seconds<1: raise OSError('工作盘空间不足')
    print(f'每段至多 {seconds} 秒，使用 {codec[1]}',flush=True)
    with tempfile.TemporaryDirectory(dir=work,prefix=entry.parent.name+'-passes-') as tmp:
        folder=Path(tmp)
        raw=folder/'picture.yuv'
        parts=[]
        for index,start in enumerate(range(0,count,seconds*fps)):
            stop=min(count,start+seconds*fps)
            subprocess.run([sys.executable,'-B','-u',str(entry),str(work),str(raw),
                            '--range',str(start),str(stop)],check=True)
            name=f'part-{index:02d}.mp4'
            blocks.encode_block(raw,folder/name,start,stop,cuts,codec)
            parts.append((name,stop-start))
            raw.unlink()
        blocks.assemble(parts,folder,output,film_type)

def main(film_type):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('work',type=Path)
    parser.add_argument('output',type=Path)
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--range',dest='interval',type=int,nargs=2)
    mode.add_argument('--frames',type=float,nargs='+')
    args=parser.parse_args()
    work,out=args.work.resolve(),args.output.resolve()
    if args.interval: blocks.render_block(film_type,work,out,*args.interval)
    elif args.frames:
        film=film_type(work)
        tail_frames=getattr(film_type,'tail_frames',0)
        count=film.score.count+tail_frames
        duration=count/blocks.FPS if tail_frames else film.score.duration
        for sec in args.frames:
            if not 0<=sec<duration: parser.error('时间超出成片')
            path=out if len(args.frames)==1 and out.suffix=='.png' else out/f'{sec:07.3f}.png'
            path.parent.mkdir(parents=True,exist_ok=True)
            film.image(min(round(sec*blocks.FPS),count-1)).save(path)
    else: export(work,out,film_type)
