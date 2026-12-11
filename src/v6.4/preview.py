"""从通过校验的 V6.4 正片取五段，共 1,200 帧。"""
import argparse
import importlib.util
from pathlib import Path
import subprocess
import numpy as np

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('cut_checks',HERE.parent/'v6.3'/'preview.py')
checks=importlib.util.module_from_spec(spec)
spec.loader.exec_module(checks)
from render import encoder

CLIPS=((735,264),(4220,366),(4674,288),(5586,162),(7038,120))
TITLE='窗 · V6.4 破窗见星 · 20秒看样'

def create(movie,out,clips=CLIPS,title=TITLE):
    inputs=[]
    filters=[]
    for i,(start,length) in enumerate(clips):
        inputs+=['-threads','2','-ss',f'{start/60:.9f}','-i',str(movie)]
        filters+=[f'[{i}:v]trim=end_frame={length},setpts=PTS-STARTPTS[v{i}]',
                  f'[{i}:a]aresample=48000,atrim=end_sample={length*800},asetpts=PTS-STARTPTS,'
                  f'afade=t=in:d=0.008,afade=t=out:st={length/60-.008:.6f}:d=0.008[a{i}]']
    pairs=''.join(f'[v{i}][a{i}]' for i in range(len(clips)))
    filters.append(pairs+f'concat=n={len(clips)}:v=1:a=1[v][a]')
    codec=encoder()
    if 'libx264' in codec: codec+=['-threads:v','2']
    cuts=np.cumsum([n for _,n in clips[:-1]])/60
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y',*inputs,'-filter_complex_threads','2',
        '-filter_complex',';'.join(filters),'-map','[v]','-map','[a]',*codec,'-g','120',
        '-force_key_frames',','.join(f'{t:.6f}' for t in cuts),'-r','60','-profile:v','high','-pix_fmt','yuv420p',
        '-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
        '-video_track_timescale','60000','-c:a','aac','-b:a','320k','-ar','48000','-ac','2',
        '-movflags','+faststart','-metadata','title='+title,str(out)],check=True)

def main(clips=CLIPS,title=TITLE):
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('movie',type=Path)
    cli.add_argument('preview',type=Path)
    cli.add_argument('--verify',action='store_true')
    args=cli.parse_args()
    if not args.verify:create(args.movie,args.preview,clips,title)
    checks.CLIPS=clips
    checks.verify(args.movie,args.preview)

if __name__=='__main__':
    main()
