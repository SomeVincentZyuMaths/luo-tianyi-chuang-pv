"""望月与暖窗、罗盘、撞击、扒谱署名和后段副歌，共 20 秒。"""
from importlib.util import module_from_spec,spec_from_file_location
from pathlib import Path

source=Path(__file__).resolve().parents[1]/'v6.4'/'preview.py'
spec=spec_from_file_location('wide_preview',source)
sample=module_from_spec(spec)
spec.loader.exec_module(sample)
CLIPS=((744,276),(2370,300),(4248,144),(4782,240),(7008,240))
if __name__=='__main__':
    sample.main(CLIPS,'窗 · V7.3 窗前总谱 · 20秒看样')
