"""重建并核验 V7.2 正片和看样，在文件资源管理器中选中正片。"""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from v5.build import build

MOVIE=HERE.parents[1]/'output'/'V7.2'/'张卡斯、洛天依 - 窗（V7.2 窗前总谱）.mp4'
SAMPLE=MOVIE.with_name('窗（V7.2 窗前总谱）- 20秒看样.mp4')


def write_release_notes(output_dir=MOVIE.parent, edition=None):
    root_readme=(HERE.parents[1]/'README.md').read_text('utf8')
    intro,versions=root_readme.split('## 项目与成片',1)
    text=intro.rstrip()+'\n'
    if edition:
        listening_note=versions.split(f'### {edition}\n\n',1)[1].split('\n\n',1)[0]
        text+=f'\n## {edition}\n\n{listening_note}\n'
    output_dir.mkdir(parents=True,exist_ok=True)
    work=Path('D:/temp/codex')/HERE.parents[1].name
    work.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=work,prefix='release-notes-') as stage:
        path=Path(stage)/'README.md'
        path.write_text(text,encoding='utf8')
        path.replace(output_dir/'README.md')


if __name__=='__main__':
    build(HERE,MOVIE,__doc__,scene=HERE.parent/'v7'/'scene.mjs',preview=SAMPLE)
    if '--verify' not in sys.argv and '--frame' not in sys.argv:
        write_release_notes()
