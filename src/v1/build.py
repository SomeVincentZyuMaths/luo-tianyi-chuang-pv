"""Rebuild the first edition of 窗 from the media in this project (Windows)."""
import argparse
import errno
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


SOURCE = Path(__file__).resolve().parent
PROJECT = SOURCE.parent.parent
DATA = SOURCE / "data"
WORK_ROOT = Path(r"D:\temp\codex") / PROJECT.name
ORIGINAL = PROJECT / "video" / "张卡斯 - 窗（洛天依）[B站原版].mp4"
COVER = PROJECT / "image" / "窗 - B站视频封面.jpg"
AUDIO = PROJECT / "music" / "张卡斯、洛天依 - 窗.mp3"


def publish(result, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    try:
        os.replace(result, destination)
        return
    except OSError as exc:
        if exc.errno != errno.EXDEV and getattr(exc, "winerror", None) != 17:
            raise
    # On a different volume, finish copying before replacing the destination.
    with tempfile.NamedTemporaryFile(dir=destination.parent, delete=False) as part:
        partial = Path(part.name)
    try:
        shutil.copyfile(result, partial)
        os.replace(partial, destination)
    finally:
        partial.unlink(missing_ok=True)


def build(work, destination, preview):
    env = os.environ.copy()
    env.update(TEMP=str(work), TMP=str(work), PYTHONPATH=str(SOURCE),
               PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")
    env.setdefault("UV_CACHE_DIR", r"D:\cache\uv")

    def run(*args):
        subprocess.run(args, cwd=work, env=env, check=True)

    venv = work / "python-env"
    run("uv", "venv", "--no-project", "--python", "3.13", venv)
    python = venv / "Scripts" / "python.exe"
    run("uv", "pip", "install", "--python", python, "-r", SOURCE / "requirements.txt")

    shutil.copyfile(COVER, work / "bili_cover.jpg")
    if not preview:
        shutil.copyfile(AUDIO, work / "netease.mp3")
    for name in ("aligned.json", "motion.npz"):
        shutil.copyfile(DATA / name, work / name)
    for extension in ("*.vert", "*.frag"):
        for shader in SOURCE.glob(extension):
            shutil.copyfile(shader, work / shader.name)

    run("ffmpeg", "-nostdin", "-loglevel", "error", "-ss", "52.30", "-i",
        ORIGINAL, "-frames:v", "1", "empty-room.png")
    run(python, "-c", "from assets import portrait, landscape\nportrait()\nlandscape()")
    run(python, SOURCE / "tidy.py")
    run(python, SOURCE / "moon.py")
    try:
        run(python, "-u", SOURCE / "film.py", "board" if preview else "render")
    except subprocess.CalledProcessError:
        log = work / "encoder.log"
        if log.is_file():
            print(log.read_text(encoding="utf-8", errors="replace")[-2000:], file=sys.stderr)
        raise
    publish(work / ("storyboard.jpg" if preview else "final.mp4"), destination)
    if not preview:
        run(python, "-B", SOURCE.parent / "reveal_video.py", destination)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", action="store_true", help="导出包含 24 个镜头取样的 JPG")
    parser.add_argument("--output", type=Path, help="输出文件路径，默认位于项目的 output/V1 文件夹")
    args = parser.parse_args()
    name = "窗（V1 分镜预览）.jpg" if args.preview else "张卡斯、洛天依 - 窗（V1 重渲染）.mp4"
    destination = (args.output or PROJECT / "output" / SOURCE.name.upper() / name).resolve()
    WORK_ROOT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="v1-render-", dir=WORK_ROOT) as directory:
        build(Path(directory), destination, args.preview)
    print(destination)


if __name__ == "__main__":
    main()

