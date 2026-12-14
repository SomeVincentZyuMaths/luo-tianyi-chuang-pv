"""沿用 V8.1 的五个剪辑点，方便逐段比较人声谱面。"""
from pathlib import Path
import runpy

SOURCE = Path(__file__).resolve().parents[1]
CLIPS = runpy.run_path(str(SOURCE / 'v8.1/preview.py'))['CLIPS']

if __name__ == '__main__':
    preview = runpy.run_path(str(SOURCE / 'v6.4/preview.py'))
    preview['main'](CLIPS, '窗 · V8.2 观星室 · 30 秒看样')
