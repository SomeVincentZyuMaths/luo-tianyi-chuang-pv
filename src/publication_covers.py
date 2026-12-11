"""Generate three 1920x1080 Bilibili cover candidates from the final film and its star plate."""
from io import BytesIO
from pathlib import Path
import subprocess
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance

ROOT = Path(__file__).resolve().parents[1]
VERSION = ROOT / 'output' / 'V7.6'
FILM = next(p for p in VERSION.glob('*.mp4') if '看样' not in p.name)
OUT = VERSION / '投稿封面'
SERIF = Path('C:/Windows/Fonts/simsun.ttc')
DISPLAY = ROOT / 'src/v6.1/assets/smiley-sans/SmileySans-Oblique.otf'
LATIN = Path('C:/Windows/Fonts/segoeuil.ttf')
CREAM = '#fff2d9'
ICE = '#cdfafa'


def still(t):
    png = subprocess.check_output(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', str(FILM),
                                   '-frames:v', '1', '-f', 'image2pipe', '-c:v', 'png', '-'])
    return Image.open(BytesIO(png)).convert('RGB')


def text(im, xy, label, font, size, color):
    ImageDraw.Draw(im).text(xy, label, font=ImageFont.truetype(str(font), size),
                            fill=color, anchor='lt')


def shade(im, opacity):
    ramp = Image.new('L', (1920, 1))
    ramp.putdata([int(opacity * (1 - x / 1919) ** 1.5) for x in range(1920)])
    im.paste((9, 12, 28), (0, 0), ramp.resize(im.size))


def save(im, name):
    im.save(OUT / (name + '.jpg'), quality=93, optimize=True, subsampling=0)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    # Preserve the moon and open casement from the unscored final camera position.
    panel = still(152).crop((905, 45, 1920, 1035))
    im = ImageOps.fit(panel, (1920, 1080), centering=(.5, .47))
    im = ImageEnhance.Brightness(im).enhance(1.3)
    shade(im, 215)
    text(im, (156, 922), '张卡斯  ×  洛天依', SERIF, 57, CREAM)
    text(im, (122, 305), '窗', SERIF, 500, CREAM)
    ImageDraw.Draw(im).line((156, 881, 615, 881), fill='#d4bba2', width=3)
    save(im, '01-月夜推窗')

    # Use real lead and harmony trajectories as the illustration on the score sleeve.
    im = Image.new('RGB', (1920, 1080), '#10182c')
    chart = still(51).crop((150, 397, 1900, 920))
    im.paste(ImageOps.fit(chart, (1920, 525)), (0, 555))
    text(im, (98, 48), 'VOCAL SCORE', LATIN, 46, '#78c2c9')
    text(im, (75, 134), '窗', DISPLAY, 334, ICE)
    text(im, (535, 167), '窗前总谱', DISPLAY, 137, CREAM)
    text(im, (551, 373), '张卡斯   /   洛天依', SERIF, 60, ICE)
    ImageDraw.Draw(im).rectangle((0, 549, 1920, 554), fill='#acd8d8')
    save(im, '02-窗前总谱')

    im = ImageOps.fit(Image.open(ROOT / 'src/v6.4/assets/m45.webp').convert('RGB'), (1920, 1080))
    shade(im, 165)
    d = ImageDraw.Draw(im)
    d.rectangle((124, 99, 800, 980), outline='#c8ac87', width=6)
    d.line((124, 810, 800, 810), fill='#c8ac87', width=4)
    text(im, (220, 255), '窗', SERIF, 455, CREAM)
    text(im, (211, 864), '张卡斯  ×  洛天依', SERIF, 54, CREAM)
    save(im, '03-昴星窗框')


if __name__ == '__main__':
    main()
