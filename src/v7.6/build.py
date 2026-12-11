"""重建 V7.6 正片与 20 秒有声看样，验片后在资源管理器中选中正片。"""
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
shared = runpy.run_path(str(HERE.parent/'v7.2'/'build.py'))
timing = runpy.run_path(str(HERE.parent/'v7.4'/'timeline.py'))
MOVIE = HERE.parents[1]/'output'/'V7.6'/'张卡斯、洛天依 - 窗（V7.6 窗前总谱）.mp4'
SAMPLE = MOVIE.with_name('窗（V7.6 窗前总谱）- 20秒看样.mp4')


if __name__ == '__main__':
    shared['build'](HERE, MOVIE, __doc__, scene=HERE.parent/'v7'/'scene.mjs',
                    preview=SAMPLE, tail_frames=timing['TAIL_FRAMES'])
    if '--verify' not in sys.argv and '--frame' not in sys.argv:
        shared['write_release_notes'](MOVIE.parent, edition='V7.6 窗前总谱')
