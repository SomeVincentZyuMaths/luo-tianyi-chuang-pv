"""渲染、验片并在文件资源管理器中选中《窗》V6.3。"""
from pathlib import Path
import sys

SOURCE = Path(__file__).resolve().parent
sys.path.insert(0, str(SOURCE.parent))
from v5.build import build

MOVIE = SOURCE.parents[1] / 'output' / 'V6.3' / '张卡斯、洛天依 - 窗（V6.3 循光）.mp4'
PREVIEW = MOVIE.with_name('窗（V6.3 循光）- 20秒运镜看样.mp4')

if __name__ == '__main__':
    build(SOURCE, MOVIE, __doc__, preview=PREVIEW)
