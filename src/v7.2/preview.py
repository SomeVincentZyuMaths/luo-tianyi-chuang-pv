"""歌声、黄铜寻星环、撞窗、扒谱署名和副歌，五段共 20 秒。"""
from importlib.util import module_from_spec,spec_from_file_location
from pathlib import Path

source=Path(__file__).resolve().parents[1]/'v6.4'/'preview.py'
spec=spec_from_file_location('score_preview',source)
sample=module_from_spec(spec)
spec.loader.exec_module(sample)
CLIPS=((270,198),(2376,312),(4236,168),(4800,270),(6954,252))
if __name__=='__main__':
    sample.main(CLIPS,'窗 · V7.2 窗前总谱 · 20秒看样')
