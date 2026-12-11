"""Rebuild, verify and reveal the complete V6 music video."""
from pathlib import Path
import sys

SOURCE=Path(__file__).resolve().parent
sys.path.insert(0,str(SOURCE.parent))
from v5.build import build


if __name__=='__main__':
    movie=SOURCE.parents[1]/'output'/'V6'/'张卡斯、洛天依 - 窗（V6 星幕）.mp4'
    build(SOURCE,movie,__doc__)
