"""Rebuild, verify and publish the complete V5 music video."""
import argparse
from contextlib import nullcontext
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


SOURCE = Path(__file__).resolve().parent
PROJECT = SOURCE.parents[1]
TEMP_ROOT = Path('D:/temp/codex') / PROJECT.name
MOVIE = PROJECT / 'output' / 'V5' / '张卡斯、洛天依 - 窗（V5 穿窗）.mp4'


def build(source, movie, description, *, scene=None, preview=None, tail_frames=0):
    version = source.name.upper()
    parser = argparse.ArgumentParser(description=description)
    action = parser.add_mutually_exclusive_group()
    action.add_argument('--verify',action='store_true',help=f'复核已发布的 {version} 正片')
    action.add_argument('--frame',type=float,metavar='SECONDS',help='导出指定歌曲时刻的 PNG')
    parser.add_argument('--output',type=Path,help='与 --frame 一起使用，指定 PNG 路径')
    parser.add_argument('--work',type=Path,help='复用一个工作目录，保留依赖以便连续调色或试镜')
    args = parser.parse_args()
    if (args.frame is None)!=(args.output is None) or (args.output and args.output.suffix.lower()!='.png'):
        parser.error('--frame requires --output with a PNG path')
    if args.verify and not movie.is_file():
        parser.error(f'找不到成片 {movie}')
    TEMP_ROOT.mkdir(parents=True,exist_ok=True)
    scratch = nullcontext(args.work.resolve()) if args.work else tempfile.TemporaryDirectory(dir=TEMP_ROOT,prefix=f'{source.name}-build-')
    with scratch as folder:
        work = Path(folder)
        work.mkdir(parents=True,exist_ok=True)
        env = dict(os.environ,TEMP=str(work),TMP=str(work),PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1',
                   UV_CACHE_DIR='D:/cache/uv',npm_config_cache='D:/cache/npm',
                   NODE_COMPILE_CACHE=str(work/'node-compile-cache'))
        def run(*parts):
            subprocess.run([str(part) for part in parts],cwd=work,env=env,check=True)
        py = work/'py'/'Scripts'/'python.exe'
        if not py.is_file():
            run('uv','venv','--no-project','--python','3.13',work/'py')
        dependencies = ['numpy==2.5.5']
        if not args.verify:
            dependencies.extend(['glcontext==3.1.0','moderngl==5.13.0','pillow==13.0.0'])
        run('uv','pip','install','--python',py,*dependencies)
        verify = (py,'-B','-u',source.parent/'v2.1'/'verify.py','--work',work,'--tail-frames',str(tail_frames),'--full')
        if args.verify:
            run(*verify,movie)
            if preview:
                run(py,'-B',source/'preview.py',movie,preview,'--verify')
            return
        npm = shutil.which('npm.cmd') or shutil.which('npm')
        if not npm:
            raise RuntimeError('npm is required to build the Three.js scene')
        run(npm,'install','--prefix',work/'deps','--prefer-offline','--registry=https://registry.npmjs.org',
            '--no-audit','--no-fund','--ignore-scripts','--no-package-lock','three@0.180.0')
        run('node',scene or source/'scene.mjs',work)
        render = (py,'-B','-u',source/'film.py',work)
        if args.frame is not None:
            run(*render,args.output.resolve(),'--frames',args.frame)
            return
        staged = work/f'{source.name}-render.mp4'
        run(*render,staged)
        run(*verify,staged)
        if preview:
            sample = work/f'{source.name}-sample.mp4'
            run(py,'-B',source/'preview.py',staged,sample)
        movie.parent.mkdir(parents=True,exist_ok=True)
        if preview:
            preview.parent.mkdir(parents=True,exist_ok=True)
            os.replace(sample,preview)
        os.replace(staged,movie)
        run(py,'-B',source.parent/'reveal_video.py',movie)
        print(movie,flush=True)


def main():
    build(SOURCE,MOVIE,__doc__)


if __name__ == '__main__':
    main()
