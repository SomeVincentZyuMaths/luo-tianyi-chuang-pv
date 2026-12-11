"""Restore V7.6 inputs from the private release. Requires Python 3.11+ and authenticated gh."""
import argparse
import shutil
import subprocess
import tempfile
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent.parent
REPO = "SomeVincentZyuMaths/luo-tianyi-chuang-pv"
GROUPS = ("music", "video", "lyric", "midi", "image", "render-inputs")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("groups", nargs="*", help="music video lyric midi image render-inputs (default: all)")
    parser.add_argument("--work-dir", type=Path, required=True, help="temporary download directory")
    args = parser.parse_args()
    groups = args.groups or GROUPS
    if set(groups) - set(GROUPS):
        parser.error("unknown group")
    args.work_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.work_dir) as scratch:
        for group in groups:
            archive = f"{group}.zip"
            subprocess.run(["gh", "release", "download", "v7.6", "-R", REPO,
                            "-p", archive, "-D", scratch], check=True)
            allowed = ROOT / ("src" if group == "render-inputs" else group)
            with ZipFile(Path(scratch) / archive) as data:
                for entry in data.infolist():
                    target = (ROOT / entry.filename).resolve()
                    if not target.is_relative_to(allowed) or target.suffix.lower() not in {
                        ".mp3", ".mp4", ".lrc", ".yrc", ".mid", ".jpg", ".webp", ".ttf", ".otf",
                        ".tif", ".json", ".npz",
                    }:
                        raise ValueError(f"Unexpected asset: {entry.filename}")
                    if target.exists():
                        continue
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as output:
                        partial = Path(output.name)
                    try:
                        with data.open(entry) as source, partial.open("wb") as output:
                            shutil.copyfileobj(source, output)
                        partial.replace(target)
                    finally:
                        partial.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
