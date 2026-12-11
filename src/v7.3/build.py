"""导出并核验 V7.3 正片和看样，在 Windows 资源管理器中选中正片。"""
from pathlib import Path
import runpy
import sys

HERE=Path(__file__).resolve().parent
shared=runpy.run_path(str(HERE.parent/'v7.2'/'build.py'))
MOVIE=HERE.parents[1]/'output'/'V7.3'/'张卡斯、洛天依 - 窗（V7.3 窗前总谱）.mp4'
SAMPLE=MOVIE.with_name('窗（V7.3 窗前总谱）- 20秒看样.mp4')

if __name__=='__main__':
    shared['build'](HERE,MOVIE,__doc__,scene=HERE.parent/'v7'/'scene.mjs',preview=SAMPLE)
    if '--verify' not in sys.argv and '--frame' not in sys.argv:
        shared['write_release_notes'](MOVIE.parent)
