"""Original engraved celestial globe and vitreous-enamel station clock."""
import math
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont

FONTS=Path('C:/Windows/Fonts')


def celestial_globe():
    w,h=2048,1024
    rng=np.random.default_rng(7181)
    field=Image.fromarray(rng.integers(0,255,(12,24),dtype='u1')).resize((w,h),Image.Resampling.BICUBIC)
    im=Image.merge('RGB', [field.point(lambda value, a=a, b=b: a+value*b/255.)
                           for a,b in ((32,27),(61,32),(72,32))])
    d=ImageDraw.Draw(im,'RGBA')
    for i in range(24):
        x=w*i/24;d.line((x,0,x,h),fill=(176,169,115,80),width=2)
    for i in range(1,12):
        y=h*i/12;d.line((0,y,w,y),fill=(199,179,123,95),width=2)
    for i in range(3):
        pts=[(x,h*(.5+.120*math.sin(math.tau*x/w+.32))+(i-1)*4) for x in range(w)]
        d.line(pts,fill=(217,182,109,150),width=2)
    for _ in range(1600):
        x,y=rng.uniform([0,0],[w,h]);r=rng.choice([.8,1,1.3,1.6]);a=int(rng.integers(75,195))
        d.ellipse((x-r,y-r,x+r,y+r),fill=(225,215,175,a))
    for j in range(24):
        cx,cy=128+(j%8)*255,210+(j//8)*290
        xx,yy=cx-66,cy+rng.integers(-36,37)
        track=[]
        for _ in range(int(rng.integers(4,8))):
            xx+=rng.integers(18,43);yy+=rng.integers(-38,39);track.append((xx,yy))
        d.line(track,fill=(219,195,142,192),width=2)
        for x,y in track:
            r=float(rng.uniform(2.5,5))
            d.ellipse((x-r,y-r,x+r,y+r),fill=(243,219,164,255))
    return im


def clock_dial():
    size=1024;c=size/2
    im=Image.new('RGB',(size,size),'#e7d9b4');d=ImageDraw.Draw(im)
    roman=ImageFont.truetype(str(FONTS/'georgia.ttf'),94)
    small=ImageFont.truetype(str(FONTS/'georgia.ttf'),27)
    for r in [490,478,412,404,129]:
        d.ellipse((c-r,c-r,c+r,c+r),outline='#726b58',width=3)
    for i in range(60):
        a=math.tau*i/60;sn,cs=math.sin(a),-math.cos(a)
        r=433 if i%5==0 else 459
        d.line([(c+r*sn,c+r*cs),(c+475*sn,c+475*cs)],fill='#495155',width=6 if i%5==0 else 3)
    for i,s in enumerate(('XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI')):
        a=math.tau*i/12
        d.text((c+343*math.sin(a),c-343*math.cos(a)),s,font=roman,anchor='mm',fill='#424c4c')
    d.text((c,c+177),'REGULATEUR',font=small,anchor='mm',fill='#7b725c')
    return im


def platform_sign():
    im=Image.new('RGB',(1200,356),'#3d5758')
    d=ImageDraw.Draw(im)
    cn=ImageFont.truetype(str(FONTS/'NotoSerifSC-VF.ttf'),142)
    latin=ImageFont.truetype(str(FONTS/'georgia.ttf'),46)
    number=ImageFont.truetype(str(FONTS/'georgia.ttf'),208)
    ink='#e8dcc2'
    d.rounded_rectangle((13,13,1186,342),radius=17,outline='#b8ac8f',width=5)
    d.line((764,53,764,303),fill='#a79f8a',width=4)
    d.text((386,144),'月　台',font=cn,anchor='mm',fill=ink)
    d.text((386,261),'P L A T F O R M',font=latin,anchor='mm',fill='#c4bba6')
    d.text((970,157),'02',font=number,anchor='mm',fill=ink)
    for x in (37,1162):
        for y in (36,319):
            d.ellipse((x-6,y-6,x+6,y+6),fill='#8e9084')
            d.line((x-3,y+3,x+3,y-3),fill='#4d5557',width=2)
    return im
