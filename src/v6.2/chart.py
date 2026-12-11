"""Draw the fictional coastal survey and a brass pocket compass dial on rag paper."""
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont


FONTS = Path('C:/Windows/Fonts')


def cartography():
    w,h=2048,1152
    rng=np.random.default_rng(12483)
    x,y=np.meshgrid(np.linspace(-1,1,w,dtype='f4'),np.linspace(-.57,.57,h,dtype='f4'))
    def noise(cols,rows):
        source=Image.fromarray(rng.integers(0,255,(rows,cols),dtype='u1'))
        return np.asarray(source.resize((w,h),Image.Resampling.BICUBIC),dtype='f4')/255.-.5
    relief=noise(8,5)*.29+noise(17,10)*.22+noise(38,23)*.095+noise(79,44)*.052+noise(142,80)*.018
    east=x+.081*noise(14,8)+.027*np.sin(y*39+x*9)+.011*noise(82,48)
    north=y+.087*noise(16,9)+.020*np.sin(x*29-y*11)+.015*noise(69,43)
    height=np.full((h,w),-1.5,'f4')
    for cx,cy,rx,ry,slope in [(-.77,-.20,.59,.32,-.65),(-.46,.08,.33,.17,-.52),
            (.38,.34,.59,.23,-.32),(.78,.03,.19,.42,.44),(-.08,-.34,.16,.051,-.25),
            (.23,-.12,.12,.045,-.46),(.34,-.18,.07,.035,-.52)]:
        u=east-cx;v=north-cy
        a=(u*math.cos(slope)+v*math.sin(slope))/rx
        b=(-u*math.sin(slope)+v*math.cos(slope))/ry
        height=np.maximum(height,1-np.sqrt(a*a+b*b))
    height+=relief
    for cx,cy,rx,ry in [(-.48,-.043,.21,.028),(.47,.22,.22,.030),(.77,-.04,.085,.036)]:
        u=east-cx;v=north-cy
        channel=np.exp(-(u/rx)**2-((v+.42*u+.017*np.sin(u*33))/ry)**2)
        height-=.47*channel
    land=np.clip(height*160+.5,0,1)[...,None]
    vintage=noise(10,8)*.035+noise(86,48)*.019
    water=np.array([183,202,185],dtype='f4')
    soil=np.array([231,214,174],dtype='f4')
    pigment=water*(1-land)+soil*land
    pigment+=vintage[...,None]*128
    contours=np.abs((height+.039)/.080-np.round((height+.039)/.080))
    dye=(np.clip((.135-contours)/.105,0,1)*np.clip((.45+height)*3,0,1))
    dye*=np.clip((height+.06)*2+.45,.19,.83)
    pigment-=dye[...,None]*[49.,49.,34.]
    coastline=np.clip(1-abs(height)*100,0,1)
    pigment-=coastline[...,None]*[77.,77.,64.]
    chart=Image.fromarray(np.uint8(np.clip(pigment,0,255)))
    paper=Image.new('RGB',(w,h),(228,211,177))
    bounds=(84,79,w-84,h-142)
    paper.paste(chart.crop(bounds),bounds[:2])
    d=ImageDraw.Draw(paper,'RGBA')
    d.rectangle(bounds,outline=(84,99,82,210),width=3)
    d.rectangle((75,70,w-75,h-133),outline=(98,103,82,178),width=2)
    fine=ImageFont.truetype(str(FONTS/'georgia.ttf'),19)
    italic=ImageFont.truetype(str(FONTS/'georgiai.ttf'),25)
    serif=ImageFont.truetype(str(FONTS/'georgia.ttf'),29)
    hant=ImageFont.truetype(str(FONTS/'NotoSerifSC-VF.ttf'),26)
    for i in range(1,16):
        u=84+(w-168)*i/16
        d.line((u,79,u,h-142),fill=(88,112,97,48),width=1)
        d.line((u,72,u,88),fill=(83,96,82,180),width=2)
        if i%3==0:d.text((u,55),f'{117+i//3}°',font=fine,anchor='mm',fill=(84,86,71,230))
    for j in range(1,8):
        v=79+(h-221)*j/8
        d.line((84,v,w-84,v),fill=(88,112,97,48),width=1)
        d.line((76,v,95,v),fill=(83,96,82,190),width=2)
    def mark(x,y,r,outline,fill=None,width=2):
        d.ellipse((x-r,y-r,x+r,y+r),fill=fill,outline=outline,width=width)
    for _ in range(1650):
        px=int(rng.integers(93,w-94));py=int(rng.integers(87,h-151))
        if height[py,px]<.19:continue
        downhill=np.array([height[py,px+4]-height[py,px-4],height[py+4,px]-height[py-4,px]])
        downhill/=max(1e-5,np.linalg.norm(downhill))
        dx,dy=downhill*float(rng.uniform(4,13))
        d.line((px,py,px+dx,py+dy),fill=(92,94,64,110),width=1)
    soundings=ImageFont.truetype(str(FONTS/'georgiai.ttf'),13)
    for row in range(11):
        for col in range(21):
            px=int(126+col*85+(row%2)*28+rng.integers(-22,22));py=int(126+79*row+rng.integers(-19,19))
            if -.54<height[py,px]<-.045:
                d.text((px,py),str(int(9-height[py,px]*102)),font=soundings,fill=(66,96,90,159))
    knots=np.array([[425,639],[733,753],[978,630],[1220,514],[1443,573],[1626,450]],dtype='f4')
    samples=[]
    for i in range(len(knots)-1):
        a,b=knots[i:i+2]
        for t in np.linspace(0,1,72):
            c=a+(b-a)*t
            samples.append(tuple(c+[0,19*math.sin(t*math.pi)]))
    for i in range(0,len(samples)-3,6):d.line(samples[i:i+3],fill=(139,81,65,220),width=4)
    for i in (0,2,3,5):
        px,py=knots[i];mark(px,py,7,(102,75,59,235),(235,221,183,255))
        mark(px,py,2,None,(139,79,64,255))
    for px,py,label in [(501,400,'北  岸'),(1231,699,'月  汀'),(967,177,'远  湾')]:
        d.text((px,py),label,font=hant,anchor='mm',fill=(63,80,69,224))
    for px,py,label in [(717,668,'Soundings'),(1066,438,'Mer du soir'),(1509,796,'Côte des brumes')]:
        d.text((px,py),label,font=italic,anchor='mm',fill=(68,92,84,200))
    cx,cy=288,278
    for r in (56,62):mark(cx,cy,r,(78,91,76,200))
    for i in range(16):
        a=i*math.pi/8; r=79 if i%4==0 else 55 if i%2==0 else 29
        vx,vy=math.sin(a),-math.cos(a); px,py=-vy,vx
        d.polygon([(cx+vx*r,cy+vy*r),(cx+px*6,cy+py*6),(cx,cy)],
                  fill=(73,92,75,215))
        d.polygon([(cx+vx*r,cy+vy*r),(cx-px*6,cy-py*6),(cx,cy)],
                  fill=(214,203,166,255),outline=(85,98,78,160))
    d.text((cx,cy-94),'N',font=fine,anchor='mm',fill=(73,85,73,255))
    d.text((90,h-91),'ESTUAIRE   /   PLANCHE IV',font=serif,fill=(79,85,70,255))
    d.text((w-91,h-78),'SONDES EN BRASSES     •     1 : 50 000',font=fine,anchor='rm',fill=(86,90,71,255))
    for i in range(6):
        x0=w//2-78+i*26
        d.rectangle((x0,h-70,x0+26,h-64),outline=(82,88,72,240),
                    fill=(82,88,72,230) if i%2==0 else None)
    return paper


def compass_card():
    size=768;c=size/2.;r=c*.93
    im=Image.new('RGB',(size,size),'#d8d0ac');d=ImageDraw.Draw(im)
    f=ImageFont.truetype(str(FONTS/'georgia.ttf'),66)
    small=ImageFont.truetype(str(FONTS/'georgia.ttf'),21)
    for radius in (.98,.83,.59,.19):
        d.ellipse((c-r*radius,c-r*radius,c+r*radius,c+r*radius),outline='#7d8067',width=3)
    for i in range(120):
        a=math.tau*i/120;dx,dy=math.sin(a),-math.cos(a)
        inner=.84 if i%10==0 else .867 if i%5==0 else .918
        d.line([(c+dx*r*inner,c+dy*r*inner),(c+dx*r*.974,c+dy*r*.974)],fill='#4b5c52',width=4 if i%5==0 else 2)
    for i in range(16):
        a=math.tau*i/16; dx,dy=math.sin(a),-math.cos(a)
        tip=.59 if i%4==0 else .39 if i%2==0 else .24
        d.polygon([(c+dx*tip*r,c+dy*tip*r),(c-dy*12,c+dx*12),(c,c)],fill='#658275')
        d.polygon([(c+dx*tip*r,c+dy*tip*r),(c+dy*12,c-dx*12),(c,c)],fill='#a69e7e')
    for i,s in enumerate('NESW'):
        a=math.tau*i/4
        d.text((c+r*.718*math.sin(a),c-r*.718*math.cos(a)),s,font=f,anchor='mm',fill='#964f43' if i==0 else '#48574d')
    d.text((c,c+r*.42),'No. 047',font=small,anchor='mm',fill='#696b59')
    return im
