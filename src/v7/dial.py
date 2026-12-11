"""Engraved hour figures and cardinal letters on the front lip of the sight."""
from math import cos, pi, sin
from pathlib import Path

from PIL import Image,ImageDraw,ImageFont


def face():
    side=1536
    ink=Image.new('L',(side,side),0)
    family=Path('C:/Windows/Fonts/georgia.ttf')
    font=ImageFont.truetype(str(family),37)
    small=ImageFont.truetype(str(family),27)
    for i in range(24):
        angle=2*pi*i/24.
        cardinal={0:'N',6:'E',12:'S',18:'W'}.get(i)
        glyph=Image.new('L',(100,72),0)
        pen=ImageDraw.Draw(glyph)
        pen.text((50,35),cardinal or str(i),font=font if cardinal else small,
                 anchor='mm',fill=238 if cardinal else 203)
        rotated=glyph.rotate(-angle*180/pi,resample=Image.Resampling.BICUBIC,expand=True)
        radius=.1812*side/.46
        x=round(side*.5+sin(angle)*radius-rotated.width*.5)
        y=round(side*.5-cos(angle)*radius-rotated.height*.5)
        ink.paste(rotated,(x,y))
    return ink
