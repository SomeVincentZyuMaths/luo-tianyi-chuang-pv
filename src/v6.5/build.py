"""重建、验片并打开《窗》V6.5 的正片位置。"""
from pathlib import Path
import sys

SOURCE=Path(__file__).resolve().parent
sys.path.insert(0,str(SOURCE.parent))
from v5.build import build

MOVIE=SOURCE.parents[1]/'output'/'V6.5'/'张卡斯、洛天依 - 窗（V6.5 一片月光）.mp4'
SAMPLE=MOVIE.with_name('窗（V6.5 一片月光）- 20秒看样.mp4')
if __name__=='__main__':
    build(SOURCE,MOVIE,__doc__,preview=SAMPLE)
