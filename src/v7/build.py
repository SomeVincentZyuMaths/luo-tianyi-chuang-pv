"""重建《窗》V7 正片和看样，通过校验后在文件资源管理器中选中正片。"""
from pathlib import Path
import sys

SOURCE=Path(__file__).resolve().parent
sys.path.insert(0,str(SOURCE.parent))
from v5.build import build

MOVIE=SOURCE.parents[1]/'output'/'V7'/'张卡斯、洛天依 - 窗（V7 星轨与和声）.mp4'
SAMPLE=MOVIE.with_name('窗（V7 星轨与和声）- 20秒看样.mp4')
if __name__=='__main__':
    build(SOURCE,MOVIE,__doc__,preview=SAMPLE)
