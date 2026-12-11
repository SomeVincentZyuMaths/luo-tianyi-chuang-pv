"""月光、暖窗、穿窗、飞片和开窗的二十秒原声看样。"""
from importlib.util import spec_from_file_location,module_from_spec
from pathlib import Path

source=Path(__file__).resolve().parents[1]/'v6.4'/'preview.py'
spec=spec_from_file_location('checked_sample',source)
sample=module_from_spec(spec)
spec.loader.exec_module(sample)
CLIPS=((700,333),(1644,120),(4224,330),(4734,216),(5589,201))
if __name__=='__main__':
    sample.main(CLIPS,'窗 · V6.5 一片月光 · 20秒看样')
