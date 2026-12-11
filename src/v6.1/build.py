"""Rebuild, verify and reveal the V6.1 cut of 窗."""
from pathlib import Path
import sys

SOURCE = Path(__file__).resolve().parent
sys.path.insert(0, str(SOURCE.parent))
from v5.build import build


if __name__ == '__main__':
    movie = SOURCE.parents[1] / 'output' / 'V6.1' / '张卡斯、洛天依 - 窗（V6.1 星幕）.mp4'
    build(SOURCE, movie, __doc__, scene=SOURCE.parent/'v6'/'scene.mjs')
