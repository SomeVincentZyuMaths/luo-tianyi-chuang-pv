"""从 V8.2 成片取帧，或在同一时间轴上重新拍摄无文字场景。"""
import argparse
from pathlib import Path
import shutil
import subprocess
from types import SimpleNamespace
from unittest.mock import patch

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
PREVIEW = ROOT / 'docs' / 'preview'
OUTPUT = ROOT / 'output' / 'V8.2'
FPS = 60

# Seconds on the final cut. Pick the nearest presentation frame, not a keyframe.
FRAMES = {
    'starlight': 3.65, 'moon': 12.80, 'entry': 20.85, 'chart': 40.50,
    'sight': 43.20, 'chorus': 50.80, 'impact': 71.75, 'reverse': 74.90,
    'stereo': 84.25, 'sash': 93.80, 'platform': 110.00, 'pause': 114.70,
    'deep': 118.50, 'beacon': 123.70, 'home': 146.00, 'credits': 149.97,
}

SCENES = {
    'window': 3.65, 'moon': 13.57, 'observatory': 20.85, 'bag': 33.40,
    'compass': 40.50, 'sight': 43.20, 'fracture': 71.80, 'outside': 76.22,
    'concourse': 105.00, 'platform': 110.00, 'nebula': 118.50, 'beacon': 123.70,
    'landing': 148.50, 'map': 149.25, 'study': 149.97, 'farewell': 153.53,
}

# Still-only lenses. Time selects the same scenery, light and music as the
# movie. Eye and target are in metres, then vertical FOV and lens shift.
PHOTOS = {
    'gallery': (150, (-2.66, 0.06, -1.48), (2.2, -0.28, -1.38), 50, (0, 0)),
    'entrance': (150, (-0.68, -0.09, -0.58), (1.42, -0.37, -2.05), 63, (0, 0)),
    'writing-desk': (150, (0.26, 0.11, -0.58), (2.54, -0.04, -1.54), 52, (0, 0)),
    'open': (150, (-0.1, -0.4, -1.68), (0.68, 0.16, 0.3), 60, (0, 0)),
    'lantern': (15.8, (-1, 0.3, 6.9), (-0.24, 0.015, 0), 34, (0.32, 0)),
    'guitar': (150, (0.25, 0.015, -0.43), (0.12, -0.66, -2.21), 58, (0, 0.045)),
    'shore': (123.7, (4.33, 1.08, -5.22), (0.03, 2.8, 5.72), 43, (0.315, 0)),
    'clock': (108, (0.65, 0.79, -1.65), (-1.08, 1.54, 6.54), 43, (-0.1, 0)),
}


def save_photo(photo, category, name):
    directory = PREVIEW / category
    directory.mkdir(parents=True, exist_ok=True)
    photo.save(directory / f'{name}.jpg', quality=93, subsampling=0, optimize=True)


def capture_frames(movie):
    if not movie.is_file():
        raise FileNotFoundError(f'需要 V8.2 正片，或用 --movie 指定路径：{movie}')
    for name, seconds in FRAMES.items():
        frame = round(seconds * FPS)
        raw = subprocess.check_output([
            'ffmpeg', '-nostdin', '-v', 'error', '-ss', f'{frame / FPS:.9f}',
            '-i', str(movie), '-an', '-frames:v', '1', '-pix_fmt', 'rgb24',
            '-f', 'rawvideo', 'pipe:1'])
        if len(raw) != 1920 * 1080 * 3:
            raise ValueError(f'第 {frame} 帧缺失或尺寸不符，需用 1080p60 正片')
        save_photo(Image.frombytes('RGB', (1920, 1080), raw), 'frames', name)


def studio(work):
    # Load the film only when a GPU shoot is requested. Extracting frames
    # and archiving old covers also work on machines without OpenGL.
    from film import Film
    from v7.film import Film as WindowFilm
    from chart import cartography, compass_card
    from plates import clock_dial, platform_sign

    class PhotoFilm(Film):
        # Reuse the entire scene pass, stopping before score and end titles.
        draw = WindowFilm.draw

    film = PhotoFilm(work)
    # The props have their own printed ink. Repaint only these four textures
    # without glyphs. Preserve coastlines, tick marks, folds and screw heads.
    with patch.object(ImageDraw.ImageDraw, 'text', lambda *args, **kwargs: None):
        for texture, paint in ((film.chart, cartography), (film.card, compass_card),
                               (film.pictures[1], clock_dial), (film.pictures[2], platform_sign)):
            texture.write(paint().tobytes(), alignment=1)
            texture.build_mipmaps()
    # The sight's single-channel decal contains only hour and compass letters.
    film.ink.write(bytes(film.ink.width * film.ink.height), alignment=1)
    film.ink.build_mipmaps()
    return film


def photograph(work):
    film = studio(work)
    from v5.camera import Camera

    original = film.camera
    for name, seconds in SCENES.items():
        save_photo(film.image(round(seconds * FPS)), 'scenes', name)
    for name, (t, eye, target, angle, shift) in PHOTOS.items():
        # A stationary pair of keys shares the movie's projection and roll.
        lens = eye, target, angle, shift
        pose = Camera([[(t, *lens), (t + 1, *lens)]]).sample(t)
        pose.segment = original.sample(t).segment
        film.camera = SimpleNamespace(sample=lambda _, view=pose: view)
        save_photo(film.image(round(t * FPS)), 'scenes', name)


def archive_covers():
    folder = PREVIEW / 'covers'
    folder.mkdir(parents=True, exist_ok=True)
    for source in sorted((ROOT / 'output').glob('V*/投稿封面/*.jpg')):
        version = source.parents[1].name.lower().replace('.', '')
        shutil.copyfile(source, folder / f'{version}-{source.name}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--work', type=Path, help='build.py --work 生成的模型和环境目录')
    parser.add_argument('--movie', type=Path, default=OUTPUT / '张卡斯、洛天依 - 窗（V8.2 观星室）.mp4')
    parser.add_argument('--only', choices=('scenes', 'frames', 'archive'))
    args = parser.parse_args()
    if args.only in (None, 'scenes'):
        if not args.work or not (args.work / 'room.json').is_file():
            parser.error('请用 build.py --frame 初始化 --work 目录后再拍摄场景')
        photograph(args.work.resolve())
    if args.only in (None, 'frames'):
        capture_frames(args.movie)
    if args.only in (None, 'archive'):
        archive_covers()


if __name__ == '__main__':
    main()
