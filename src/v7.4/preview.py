"""鼓组进出、间奏与完整五秒片尾，共二十秒。"""
from pathlib import Path
import runpy
from timeline import PREVIEW

if __name__=='__main__':
    previous=Path(__file__).resolve().parents[1]/'v6.4'/'preview.py'
    runpy.run_path(str(previous))['main'](PREVIEW,'窗 · V7.4 窗前总谱 · 20秒看样')
