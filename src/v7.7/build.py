"""重建 V7.7 双声部窗前总谱，或使用 --frame 输出指定时间的静帧。"""
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
shared = runpy.run_path(str(HERE.parent/'v7.2'/'build.py'))
timing = runpy.run_path(str(HERE.parent/'v7.4'/'timeline.py'))
if __name__ == '__main__':
    shared['build'](HERE, HERE.parents[1]/'output/V7.7/张卡斯、洛天依 - 窗（V7.7 双声部窗前总谱）.mp4',
                    __doc__, scene=HERE.parent/'v7'/'scene.mjs', tail_frames=timing['TAIL_FRAMES'])
