"""导出 V7.4 正片、片尾看样及扒谱署名，验片后在资源管理器中选中正片。"""
from pathlib import Path
import runpy
import sys

from timeline import TAIL_FRAMES

HERE=Path(__file__).resolve().parent
shared=runpy.run_path(str(HERE.parent/'v7.2'/'build.py'))
MOVIE=HERE.parents[1]/'output'/'V7.4'/'张卡斯、洛天依 - 窗（V7.4 窗前总谱）.mp4'
SAMPLE=MOVIE.with_name('窗（V7.4 窗前总谱）- 20秒看样.mp4')

if __name__=='__main__':
    shared['build'](HERE,MOVIE,__doc__,scene=HERE.parent/'v7'/'scene.mjs',preview=SAMPLE,tail_frames=TAIL_FRAMES)
    if '--verify' not in sys.argv and '--frame' not in sys.argv:
        shared['write_release_notes'](MOVIE.parent)
