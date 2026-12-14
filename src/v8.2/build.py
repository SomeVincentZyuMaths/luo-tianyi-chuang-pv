"""渲染《窗》V8.2 观星室，主唱与和声各自合并音高和音色。"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / 'v7.4'))
from timeline import TAIL_FRAMES
from v5.build import build

OUT = HERE.parents[1] / 'output' / 'V8.2'
MOVIE = OUT / '张卡斯、洛天依 - 窗（V8.2 观星室）.mp4'
SAMPLE = OUT / '窗（V8.2 观星室）- 30秒有声看样.mp4'

if __name__ == '__main__':
    build(HERE, MOVIE, __doc__, scene=HERE.parent / 'v8.1/scene.mjs',
          preview=SAMPLE, tail_frames=TAIL_FRAMES)
