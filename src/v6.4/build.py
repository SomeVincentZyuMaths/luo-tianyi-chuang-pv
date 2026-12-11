"""重建并校验《窗》V6.4 全曲，完成后打开正片位置。"""
from pathlib import Path
import sys

SOURCE = Path(__file__).resolve().parent
sys.path.insert(0, str(SOURCE.parent))
from v5.build import build

MOVIE = SOURCE.parents[1] / 'output' / 'V6.4' / '张卡斯、洛天依 - 窗（V6.4 破窗见星）.mp4'
PREVIEW = MOVIE.with_name('窗（V6.4 破窗见星）- 20秒看样.mp4')

if __name__ == '__main__':
    build(SOURCE, MOVIE, __doc__, preview=PREVIEW)
