"""八张独立排版的 V8.2 投稿封面。使用 gallery.py 输出的原尺寸剧照。"""
from functools import lru_cache
from math import cos, sin, pi, tau
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageColor

from gallery import OUTPUT, PREVIEW, ROOT, archive_covers

FONTS = Path('C:/Windows/Fonts')
SERIF = FONTS / 'NotoSerifSC-VF.ttf'
SANS = FONTS / 'NotoSansSC-VF.ttf'
KAI = FONTS / 'LXGWWenKaiMono-Medium.ttf'
ITALIC = FONTS / 'georgiai.ttf'
SMILE = ROOT / 'src/v6.1/assets/smiley-sans/SmileySans-Oblique.otf'
PAPER, GOLD, ICE = '#fff4d9', '#edc386', '#d5faff'
SIZE = 1920, 1080
Y, X = np.ogrid[:SIZE[1], :SIZE[0]]


@lru_cache(maxsize=48)
def font(face, size, weight=450):
    result = ImageFont.truetype(str(face), size)
    if face in (SERIF, SANS):
        result.set_variation_by_axes([weight])
    return result


def still(name, contrast=1.2, light=1.1, folder='scenes'):
    with Image.open(PREVIEW / folder / f'{name}.jpg') as source:
        picture = ImageEnhance.Contrast(source).enhance(contrast)
        return ImageEnhance.Brightness(picture).enhance(light)


def mask(values):
    return Image.fromarray((255 * np.broadcast_to(values, SIZE[::-1])).clip(0, 255).astype('uint8'))


def wash(page, rgb, strength):
    page.paste(Image.new('RGB', SIZE, rgb), (0, 0), mask(strength))


def title(page, center, size, face, weight, top, bottom, glow=None):
    glyph = Image.new('L', SIZE)
    pen = ImageDraw.Draw(glyph)
    family = font(face, size, weight)
    l, t, r, b = pen.textbbox((0, 0), '窗', font=family)
    x, y = center
    pen.text((x - (l+r)/2, y - (t+b)/2), '窗', font=family, fill=255)
    if glow:
        page.paste(glow, (0, 0, *SIZE), glyph.filter(ImageFilter.GaussianBlur(27)).point(lambda v: v*.58))
    start, stop = [np.array(ImageColor.getrgb(c)) for c in (top, bottom)]
    ratio = ((Y - y) / size + .5).clip(0., 1.)
    gradient = Image.fromarray((start + (stop - start)*ratio[:, :, None]).astype('uint8'))
    page.paste(gradient.resize(SIZE), (0, 0), glyph)
    return glyph


def artists(page, x, y, color=PAPER, face=SERIF, weight=470, size=59):
    pen = ImageDraw.Draw(page)
    for side, name in ((-1, '张卡斯'), (1, '洛天依')):
        pen.text((x + side * size * 2.47, y), name, font=font(face, size, weight),
                 anchor='mm', fill=color)
    pen.text((x, y+2), 'feat.', font=font(ITALIC, round(size*.62)), anchor='mm', fill=color)


def spark(pen, x, y, radius, ink=PAPER):
    points = [(0,-1), (.08,-.11), (.68,0), (.08,.11), (0,1), (-.08,.11), (-.68,0), (-.08,-.11)]
    pen.polygon([(x+dx*radius, y+dy*radius) for dx, dy in points], fill=ink)


def lamplight():
    page = still('lantern', 1.13, 1.01)
    # Let the Milky Way wrap around the warm exterior without crossing the opening.
    stars = np.asarray(still('nebula', 1.45, 1.16).transpose(Image.Transpose.FLIP_LEFT_RIGHT))
    edge = np.maximum(abs(X-1328)/543, abs(Y-541)/414)
    field = (.17 + .62*((edge-.88)*3).clip(0, 1)) * ((edge-.83)*7).clip(0, 1)
    field *= np.where(X < 804, .78, .63)
    page = Image.fromarray((np.asarray(page) + stars*field[..., None]).clip(0, 255).astype('uint8'))
    wash(page, '#100d32', .55 * np.exp(-((X-451)/445)**2-((Y-530)/432)**2))
    wash(page, '#111334', .94*((Y-909)/140).clip(0, 1)**2)
    title(page, (462, 459), 518, SERIF, 545, '#fffff9', '#ffdaa0', '#ecaf77')
    pen = ImageDraw.Draw(page, 'RGBA')
    for i in range(2):
        y = 757 + i*12
        pen.line((189, y, 421, y), fill=GOLD, width=2-i)
        pen.line((502, y, 735, y), fill=GOLD, width=2-i)
    spark(pen, 462, 763, 35, GOLD)
    spark(pen, 238, 270, 23)
    spark(pen, 717, 616, 15)
    artists(page, 462, 863, size=65)
    return page


def meridian():
    page = still('observatory', 1.31, 1.15)
    wash(page, '#070f20', .91 * (1 - X/1150).clip(0, 1)**.65)
    wash(page, '#070b18', .69 * np.exp(-((X-460)/466)**2-((Y-940)/117)**2))
    pen = ImageDraw.Draw(page, 'RGBA')
    cx, cy = 461, 455
    for radius in (346, 361, 367):
        pen.ellipse((cx-radius, cy-radius, cx+radius, cy+radius), outline=(246,203,146,143), width=2)
    for i in range(144):
        angle = tau*i/144
        dx, dy = cos(angle), sin(angle)
        end = 322 if i % 12 == 0 else 335 if i % 3 == 0 else 350
        pen.line((cx+dx*358, cy+dy*358, cx+dx*end, cy+dy*end), fill=GOLD, width=3 if i%12 == 0 else 1)
    for side in (-1, 1):
        spark(pen, cx + side*358, cy, 38, GOLD)
        spark(pen, cx, cy + side*358, 34, GOLD)
    title(page, (cx, cy), 465, SERIF, 630, '#fff5ce', '#d69a58', '#ae7730')
    artists(page, cx, 919, size=64)
    return page


def moonlight():
    page = still('moon', 1.25, 1.16)
    wash(page, '#0b1430', .58 * ((X-960)/780).clip(0, 1))
    title(page, (1382, 488), 535, KAI, 400, '#f4fcff', '#b2d7ff', '#7ab5eb')
    pen = ImageDraw.Draw(page, 'RGBA')
    for line, x, y in [('一片月光', 1770, 180), ('透亮的窗', 1699, 281)]:
        for n, char in enumerate(line):
            pen.text((x, y+n*77), char, font=font(SERIF, 51, 380), anchor='mm', fill=ICE)
    for i in range(7):
        x, y = 1166+i*72, 157
        # Orthographic projection of the lit hemisphere, seven successive phases.
        for j in range(-21, 22):
            w = (21**2-j*j)**.5
            k = cos((i+1)*pi/4)
            a, b = (k*w, w) if i < 4 else (-w, -k*w)
            pen.line((x+a, y+j, x+b, y+j), fill=(228,244,255,220))
    artists(page, 1382, 867, color=ICE, size=62, face=KAI)
    return page


def score():
    page = still('nebula', 1.13, .84)
    # Keep the real sung notes, playhead and percussion marks from one frame.
    printed = still('chorus', 1.16, 1.31, 'frames')
    band = np.minimum((Y-408)/54, (982-Y)/33)
    page.paste(printed, (0, 0), mask(np.minimum(band, X/82)))
    wash(page, '#08132c', .67*((421-Y)/270).clip(0, 1))
    title(page, (382, 214), 373, SMILE, 400, '#ffffff', '#87edff', '#59cbff')
    pen = ImageDraw.Draw(page, 'RGBA')
    pen.line((636, 106, 636, 339), fill=(157,220,252,194), width=3)
    pen.text((713, 165), '动态编曲谱', font=font(SMILE, 160), anchor='lm', fill='#fff5de')
    artists(page, 1004, 319, color=ICE, face=SMILE, size=72)
    pen.text((1815, 1017), '主旋律扒谱  木又寸   /   MidiShow  262236',
             font=font(SANS, 32), anchor='rm', fill='#c7bed5')
    return page


def glass():
    page = still('fracture', 1.48, 1.18)
    wash(page, '#161234', .46 * np.exp(-((X-999)/470)**2-((Y-470)/415)**2))
    glyph = title(page, (961, 460), 634, SMILE, 400, '#fcffff', '#adbaff', '#a8b8fc')
    # Stagger slices of the lettering in the same direction as the debris.
    source = np.asarray(page)
    shifted = source.copy()
    for offset, thickness, step in ((304, 28, 25), (462, 11, -29), (499, 6, -12), (710, 45, 16)):
        hit = (np.abs(Y + (X-960)*.37 - offset) < thickness/2) & (abs(X-960) < 380)
        shifted[hit] = np.roll(source, step, axis=1)[hit]
    edges = np.asarray(glyph.filter(ImageFilter.FIND_EDGES))
    shifted[:, :, 2] = np.maximum(shifted[:, :, 2], np.roll(edges, 11, axis=1))
    page = Image.fromarray(shifted)
    pen = ImageDraw.Draw(page)
    for x in (558, 1364):
        spark(pen, x, 888, 28, ICE)
    artists(page, 961, 884, face=SMILE, size=79)
    return page


def paper_chart():
    page = still('compass', 1.19, 1.09)
    wash(page, '#f7edcf', .99 * (1 - ((X-457)/780).clip(0, 1)**1.4))
    pen = ImageDraw.Draw(page, 'RGBA')
    ink = '#1d4348'
    for x in range(56, 1090, 120):
        pen.line((x, 0, x, 1080), fill=(100,99,55,36))
    for y in range(52, 1080, 120):
        pen.line((0, y, 1070, y), fill=(100,99,55,36))
    for r in (420, 426, 482):
        pen.arc((1361-r, 468-r, 1361+r, 468+r), 110, 254, fill=(253,235,174,150), width=2)
    for i in range(86):
        u = i / 85
        x, y = 825+562*u, 898 - 176*u - 96*sin(pi*u)
        if i % 3:
            pen.ellipse((x-3, y-3, x+3, y+3), fill='#a65941')
    title(page, (459, 448), 551, SERIF, 720, '#1a4b50', '#132e3c')
    pen.rounded_rectangle((746, 239, 826, 467), radius=7, outline='#a84938', width=4)
    for i, char in enumerate('远方'):
        pen.text((786, 302+i*92), char, font=font(KAI, 61), anchor='mm', fill='#a84938')
    pen.line((144, 781, 774, 781), fill=ink, width=3)
    artists(page, 458, 865, color=ink, size=66, face=SERIF, weight=580)
    return page


def station():
    page = still('clock', 1.38, 1.26)
    wash(page, '#101326', .25 * (1 - Y/1080))
    pen = ImageDraw.Draw(page, 'RGBA')
    for x in (184, 681):
        pen.line((x, 0, x, 212), fill='#a28a6c', width=8)
        pen.line((x+3, 0, x+3, 212), fill='#e7ce9d', width=2)
    pen.rounded_rectangle((95, 185, 770, 875), radius=21, fill=(10,31,40,224), outline=PAPER, width=5)
    pen.rounded_rectangle((109, 199, 756, 861), radius=14, outline=(243,218,163,201), width=2)
    for x in (136, 729):
        for y in (227, 833):
            pen.ellipse((x-8, y-8, x+8, y+8), fill=GOLD)
            pen.line((x-4,y+4,x+4,y-4), fill='#303039', width=3)
    title(page, (433, 443), 411, SANS, 685, '#fffbe6', '#ebd5ab')
    pen.line((164, 685, 699, 685), fill=PAPER, width=3)
    artists(page, 432, 763, face=SANS, weight=520, size=61)
    return page


def tide():
    page = still('shore', 1.42, 1.2)
    wash(page, '#0e1428', .37 * (1 - X/1380).clip(0, 1))
    glyph = title(page, (592, 404), 524, SERIF, 390, '#fffcf1', '#ffe0ab', '#e4b573')
    # Mirror the glyph below the horizon. Ripple displacements are in image pixels.
    rng = np.random.default_rng(12370)
    ripples = rng.normal(0, 1, SIZE[1])[:, None] * (Y-410)*.07 + 8*np.sin(Y/4)
    reflection = np.asarray(glyph)[(2130-Y*1.88).astype(int).clip(0,1079),
                                   (X+ripples).astype(int).clip(0,1919)]
    wash(page, '#f6c583', reflection/255 * .44 * ((1090-Y)/280).clip(0, 1))
    artists(page, 592, 735, size=63)
    return page


COVERS = {
    '01-一盏归灯': lamplight, '02-黄铜星轨': meridian,
    '03-一片月光': moonlight, '04-窗前编曲谱': score,
    '05-破窗而出': glass, '06-寄往远方': paper_chart,
    '07-月台夜班车': station, '08-海上回声': tide,
}


def contact_sheet(target):
    # Keep the comparison print outside the directory of upload-ready JPGs.
    columns, width, height = 2, 784, 441
    rows = (len(COVERS) + columns - 1) // columns
    sheet = Image.new('RGB', (1688, 149 + rows*523), '#101526')
    pen = ImageDraw.Draw(sheet)
    pen.text((46, 67), '窗   /   投稿封面', font=font(SERIF, 50, 580), fill=PAPER, anchor='lm')
    pen.text((1642, 69), '张卡斯  feat.  洛天依      ·      V8.2  观星室',
             font=font(SANS, 31), fill='#c0d3ec', anchor='rm')
    for i, name in enumerate(COVERS):
        x, y = 46 + (i % columns)*812, 134 + (i // columns)*523
        with Image.open(target / f'{name}.jpg') as photo:
            sheet.paste(photo.resize((width, height), Image.Resampling.LANCZOS), (x, y))
        number, label = name.split('-', 1)
        pen.text((x, y+475), number, font=font(ITALIC, 34), fill=GOLD, anchor='lm')
        pen.text((x+65, y+475), label, font=font(SANS, 31, 510), fill=PAPER, anchor='lm')
    sheet.save(OUTPUT / '封面选片.jpg', quality=92, subsampling=0, optimize=True)


if __name__ == '__main__':
    target = OUTPUT / '投稿封面'
    target.mkdir(parents=True, exist_ok=True)
    for name, design in COVERS.items():
        design().save(target / f'{name}.jpg', quality=95, subsampling=0, optimize=True)
    contact_sheet(target)
    archive_covers()
