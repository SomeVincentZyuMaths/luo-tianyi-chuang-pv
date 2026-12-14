"""渲染《窗》V8.0 完整版和 30 秒听感看样。"""
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / 'output' / 'V8.0'
MOVIE = OUT / '张卡斯、洛天依 - 窗（V8.0 声部微光）.mp4'
SAMPLE = OUT / '窗（V8.0 声部微光）- 30秒有声看样.mp4'

if __name__ == '__main__':
    shared = runpy.run_path(str(HERE.parent / 'v7.2/build.py'))
    timing = runpy.run_path(str(HERE.parent / 'v7.4/timeline.py'))
    shared['build'](HERE, MOVIE, __doc__, scene=HERE.parent / 'v7/scene.mjs',
                    preview=SAMPLE, tail_frames=timing['TAIL_FRAMES'])
