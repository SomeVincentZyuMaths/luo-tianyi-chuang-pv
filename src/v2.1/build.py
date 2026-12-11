"""Produce the V2.1 music video and the 01:07–01:37 excerpt from the project inputs."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

SOURCE=Path(__file__).resolve().parent
PROJECT=SOURCE.parent.parent
WORK_ROOT=Path('D:/temp/codex')/PROJECT.name
OUTPUT=PROJECT/'output'/SOURCE.name.upper()
FILES={'preview':'窗（V2.1 撞窗与开窗 30秒样片）.mp4','full':'张卡斯、洛天依 - 窗（V2.1 二创MV）.mp4'}


def publish(source,destination):
    """Only replace the destination after verification and a complete transfer."""
    destination.parent.mkdir(parents=True,exist_ok=True)
    if source.drive==destination.drive:
        os.replace(source,destination)
        return
    with tempfile.NamedTemporaryFile(dir=destination.parent,prefix='v21-',suffix='.part',delete=False) as item:
        part=Path(item.name)
    try:
        shutil.copyfile(source,part)
        os.replace(part,destination)
    finally:
        part.unlink(missing_ok=True)


def build(work,modes,verify_only):
    env=os.environ.copy()
    env.update(TEMP=str(work),TMP=str(work),PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1')
    env.setdefault('UV_CACHE_DIR','D:/cache/uv');env.setdefault('npm_config_cache','D:/cache/npm')
    def run(*args):
        subprocess.run([str(x) for x in args],cwd=work,env=env,check=True)
    run('uv','venv','--no-project','--python','3.13',work/'py')
    py=work/'py'/'Scripts'/'python.exe'
    requirements=['numpy==2.5.5']
    if not verify_only:requirements+=['glcontext==3.1.0','moderngl==5.13.0','pillow==13.0.0']
    run('uv','pip','install','--python',py,*requirements)
    if not verify_only:
        npm=shutil.which('npm.cmd') or shutil.which('npm')
        if not npm:raise RuntimeError('npm was not found in PATH')
        run(npm,'install','--prefix',work/'deps','--registry=https://registry.npmjs.org','--no-audit',
            '--no-fund','--ignore-scripts','--no-package-lock','three@0.180.0')
        run('node',SOURCE/'scene.mjs',work)
    checks=[]
    for mode in modes:
        if verify_only:
            file=OUTPUT/FILES[mode]
        else:
            file=work/(mode+'.mp4')
            run(py,'-B','-u',SOURCE/'render.py',work,mode,file)
        checks.extend(['--'+mode,file])
    run(py,'-B','-u',SOURCE/'verify.py','--work',work,*checks)
    if not verify_only:
        for mode in modes:
            destination=OUTPUT/FILES[mode]
            publish(work/(mode+'.mp4'),destination)
            print(destination,flush=True)
        video=OUTPUT/FILES['full' if 'full' in modes else 'preview']
        run(py,'-B',SOURCE.parent/'reveal_video.py',video)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    choice=parser.add_mutually_exclusive_group()
    choice.add_argument('--preview',action='store_true',help='只处理连续 30 秒样片')
    choice.add_argument('--full',action='store_true',help='只处理正片')
    parser.add_argument('--verify',action='store_true',help='复核已导出的文件')
    args=parser.parse_args()
    modes=['preview'] if args.preview else ['full'] if args.full else ['preview','full']
    WORK_ROOT.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=WORK_ROOT,prefix='v21-build-') as directory:
        work=Path(directory).resolve()
        if work.parent!=WORK_ROOT.resolve() or not work.name.startswith('v21-build-'):
            raise RuntimeError(f'Unexpected working directory {work}')
        build(work,modes,args.verify)

if __name__=='__main__':main()
