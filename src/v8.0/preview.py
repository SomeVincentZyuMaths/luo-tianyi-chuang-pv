"""Five passages: band entrance, exposed C6, instrumental, drum fill, choir."""
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
CLIPS = ((18*60, 6*60), (50*60, 7*60), (80*60, 5*60), (112*60, 6*60), (134*60, 6*60))

if __name__ == '__main__':
    preview = runpy.run_path(str(HERE.parent / 'v6.4/preview.py'))
    preview['main'](CLIPS, '窗 · V8.0 声部微光 · 30 秒看样')
