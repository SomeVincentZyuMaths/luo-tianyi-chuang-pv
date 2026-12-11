"""Build, verify and publish the V3 master, or render a single design frame."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile


SOURCE = Path(__file__).resolve().parent
PROJECT = SOURCE.parents[1]
TEMP_ROOT = Path('D:/temp/codex') / PROJECT.name
MASTER = PROJECT / 'output' / SOURCE.name.upper() / '张卡斯、洛天依 - 窗（V3 二创MV）.mp4'
VERIFY = SOURCE.parent / 'v2.1' / 'verify.py'


def build():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument('--verify',action='store_true',help='复核已发布的正片')
    action.add_argument('--frame',type=float,metavar='SECONDS',help='在指定原曲时间导出 PNG')
    parser.add_argument('--output',type=Path,help='单帧 PNG 的保存位置')
    args = parser.parse_args()
    if (args.frame is not None) != (args.output is not None):
        parser.error('--frame and --output must be used together')
    if args.output and args.output.suffix.lower() != '.png':
        parser.error('Choose a .png file for the design frame')
    TEMP_ROOT.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='v3-build-',dir=TEMP_ROOT) as folder:
        work = Path(folder)
        env = dict(os.environ,TEMP=str(work),TMP=str(work),PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1')
        env.setdefault('UV_CACHE_DIR','D:/cache/uv')
        def run(*parts):
            subprocess.run([str(p) for p in parts],cwd=work,env=env,check=True)
        run('uv','venv','--no-project','--python','3.13',work/'python')
        py = work/'python'/'Scripts'/'python.exe'
        packages = ['numpy==2.5.5','glcontext==3.1.0','moderngl==5.13.0','pillow==13.0.0']
        run('uv','pip','install','--python',py,*packages)
        if args.frame is not None:
            dest = args.output.resolve()
            dest.parent.mkdir(parents=True,exist_ok=True)
            run(py,'-B',SOURCE/'render.py',dest,'--frame',args.frame)
            print(dest,flush=True)
            return
        file = MASTER if args.verify else work/'master.mp4'
        if args.verify:
            run(py,'-B','-u',SOURCE/'render.py',file,'--check-picture')
        else:
            run(py,'-B','-u',SOURCE/'render.py',file)
        run(py,'-B','-u',VERIFY,'--work',work,'--full',file)
        if not args.verify:
            MASTER.parent.mkdir(parents=True,exist_ok=True)
            # The work area and master are on the same D: volume.
            os.replace(file,MASTER)
            run(py,'-B',SOURCE.parent/'reveal_video.py',MASTER)
        print(MASTER,flush=True)


if __name__ == '__main__':
    build()
