"""先听「都被照亮」，再对照开头叠唱、间奏、后半段与穿窗片尾。"""
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
# The first cut runs continuously from 00:47 to 00:54.
CLIPS = ((2820, 420), (510, 210), (4710, 120), (7356, 210), (8796, 240))

if __name__ == '__main__':
    preview = runpy.run_path(str(HERE.parent/'v6.4'/'preview.py'))
    preview['main'](CLIPS, '窗 · V7.6 窗前总谱 · 20秒看样')
