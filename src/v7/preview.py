"""罗盘、寻星环、窗外穿行、间奏及双声部的二十秒有声看样。"""
from importlib.util import spec_from_file_location,module_from_spec
from pathlib import Path

source=Path(__file__).resolve().parents[1]/'v6.4'/'preview.py'
spec=spec_from_file_location('v7_preview',source)
sample=module_from_spec(spec)
spec.loader.exec_module(sample)
# The first cut is continuous across the desk and window. Five excerpts total 1200 frames.
CLIPS=((2280,540),(783,132),(4242,132),(4776,132),(6970,264))
if __name__=='__main__':
    sample.main(CLIPS,'窗 · V7 星轨与和声 · 20秒看样')
