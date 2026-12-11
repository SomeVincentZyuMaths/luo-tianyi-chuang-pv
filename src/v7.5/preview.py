"""四段谱面近听，最后十秒连续经过末句、穿窗和室内回望。"""
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
timing = runpy.run_path(str(HERE.parent/'v7.4'/'timeline.py'))
END = timing['SONG_FRAMES']+timing['TAIL_FRAMES']
CLIPS = ((792,168),(2268,132),(4854,126),(6906,174),(END-600,600))

if __name__ == '__main__':
    preview = runpy.run_path(str(HERE.parent/'v6.4'/'preview.py'))
    preview['main'](CLIPS,'窗 · V7.5 窗前总谱 · 20秒看样')
