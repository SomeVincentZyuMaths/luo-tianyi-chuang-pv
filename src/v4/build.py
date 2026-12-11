"""Rebuild and publish the 12-second V4 study, or inspect a frame at original-song time."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


SOURCE = Path(__file__).resolve().parent
PROJECT = SOURCE.parents[1]
TEMP_ROOT = Path('D:/temp/codex')/PROJECT.name
PREVIEW = PROJECT/'output'/'V4'/'窗（V4 暖窗、撞窗与开窗 12秒试片）.mp4'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument('--verify',action='store_true',help='复核已经导出的 12 秒试片')
    action.add_argument('--frame',type=float,metavar='SECONDS',help='按原曲时间导出静帧')
    parser.add_argument('--output',type=Path,help='静帧 PNG 的保存位置')
    args = parser.parse_args()
    if (args.frame is None)!=(args.output is None) or (args.output and args.output.suffix.lower()!='.png'):
        parser.error('--frame needs --output with a .png path')
    TEMP_ROOT.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=TEMP_ROOT,prefix='v4-build-') as folder:
        work = Path(folder)
        env = dict(os.environ,TEMP=str(work),TMP=str(work),PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1',
                   UV_CACHE_DIR='D:/cache/uv',npm_config_cache='D:/cache/npm')
        def run(*parts):
            subprocess.run([str(p) for p in parts],cwd=work,env=env,check=True)
        run('uv','venv','--no-project','--python','3.13',work/'py')
        py = work/'py'/'Scripts'/'python.exe'
        run('uv','pip','install','--python',py,'numpy==2.5.5','glcontext==3.1.0',
            'moderngl==5.13.0','pillow==13.0.0')
        npm = shutil.which('npm.cmd') or shutil.which('npm')
        if not npm:
            raise RuntimeError('npm is required to build the Three.js room')
        run(npm,'install','--prefix',work/'deps','--prefer-offline','--registry=https://registry.npmjs.org',
            '--no-audit','--no-fund','--ignore-scripts','--no-package-lock','three@0.180.0')
        run('node',SOURCE/'scene.mjs',work)
        render = (py,'-B','-u',SOURCE/'film.py',work)
        if args.frame is not None:
            output = args.output.resolve()
            output.parent.mkdir(parents=True,exist_ok=True)
            run(*render,output,'--frame',args.frame)
        elif args.verify:
            run(*render,PREVIEW,'--verify')
        else:
            file = work/'preview.mp4'
            run(*render,file)
            PREVIEW.parent.mkdir(parents=True,exist_ok=True)
            os.replace(file,PREVIEW)
            run(py,'-B',SOURCE.parent/'reveal_video.py',PREVIEW)
            print(PREVIEW,flush=True)


if __name__=='__main__':
    main()
