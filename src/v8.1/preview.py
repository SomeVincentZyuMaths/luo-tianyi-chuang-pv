"""听鼓组进入、第一次 C6、间奏回唱与鼓花，最后看完整转身。"""
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'v7.4'))
from timeline import FPS, SONG_FRAMES, TAIL_FRAMES

CLIPS = ((18 * FPS, 6 * FPS), (51 * FPS, 5 * FPS), (88 * FPS + 30, 6 * FPS),
         (113 * FPS, 5 * FPS), (SONG_FRAMES + TAIL_FRAMES - 8 * FPS, 8 * FPS))

if __name__ == '__main__':
    preview = runpy.run_path(str(HERE.parent / 'v6.4/preview.py'))
    preview['main'](CLIPS, '窗 · V8.1 观星室 · 30 秒看样')
