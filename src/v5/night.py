"""Paint a seamless celestial panorama from pigment fields and individual star marks."""
import numpy as np
from PIL import Image, ImageDraw


def paint_sky():
    w,h=4096,896
    rng=np.random.default_rng(12041)
    az=(np.arange(w,dtype='f4')/w*2*np.pi-np.pi)[None,:]
    el=(np.arange(h,dtype='f4')/h*1.42-.32)[:,None]

    def wash(nx,ny):
        seed=rng.integers(0,256,(ny,nx),dtype='u1')
        # Wrap a guard column on either side before cubic interpolation.
        px=max(1,round(w/nx))
        data=np.pad(seed,((0,0),(1,1)),mode='wrap')
        im=Image.fromarray(data).resize((w+px*2,h),Image.Resampling.BICUBIC)
        return (np.asarray(im,dtype='f4')[:,px:px+w]-127.5)/255.

    broad=wash(22,9)*.65+wash(67,22)*.35
    broken=wash(100,37)*.50+wash(239,78)*.31+wash(550,159)*.19
    altitude=np.clip((el+.05)/.89,0,1)
    twilight=np.exp(-((el-.005)/.255)**2)*(.60+.27*np.cos(az+.32))
    rgb=np.zeros((h,w,3),dtype='f4')
    for i,(low,high,glow) in enumerate(zip([60,47,81],[28,24,56],[53,30,30])):
        rgb[:,:,i]=low+(high-low)*altitude+glow*twilight
    # A luminous diagonal, threaded by two broken plum-coloured dust lanes.
    spine=.227+.32*np.sin(az+.16)+.087*np.sin(2*az-.41)
    distance=el-spine-.132*broad-.036*broken
    band=np.exp(-(distance/.161)**2)
    halo=np.exp(-(distance/.34)**2)
    knots=np.clip(.55+1.40*broad+.63*broken,0,1.32)*(.64+.31*np.cos(az+.23))
    lane=np.exp(-((distance-.025-.083*broad-.020*broken)/.028)**2)
    second=np.exp(-((distance+.069+.035*broad)/.022)**2)
    powder=np.clip(.53+2.35*broken+.96*broad,0,1.45)
    for i,(soft,light,rose,shade) in enumerate(zip([18,12,24],[105,65,86],[46,23,19],[31,21,28])):
        rgb[:,:,i]+=halo*soft*(.8+broad)+band*knots*(light+powder*rose)
        rgb[:,:,i]-=(lane+.42*second)*shade*(.60+.52*powder)*knots
        rgb[:,:,i]+=broken*6+broad*7
    im=Image.fromarray(np.uint8(np.clip(rgb,0,255)))
    pen=ImageDraw.Draw(im,'RGBA')
    for i in range(11000):
        x=int(rng.integers(w)); y=int(rng.integers(115,h))
        if rng.random()>.41+.50*float(band[y,x]): continue
        tier=rng.random()
        tint=(255,224,184) if i%5==0 else ((191,217,223) if i%4==0 else (233,225,238))
        if tier>.974:
            a=int(rng.integers(115,197))
            pen.ellipse((x-3,y-3,x+3,y+3),fill=(*tint,16))
            pen.line((x-2,y,x+2,y), fill=(*tint,a//2))
            pen.line((x,y-3,x,y+3), fill=(*tint,a//2))
            pen.point((x,y),fill=(*tint,a+38))
        elif tier>.69:
            pen.line((x,y,x+1,y),fill=(*tint,int(rng.integers(64,145))))
        else:
            pen.point((x,y),fill=(*tint,int(rng.integers(33,107))))
    return im
