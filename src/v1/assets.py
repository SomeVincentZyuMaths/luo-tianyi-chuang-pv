from pathlib import Path
import json, math, random
import numpy as np
import cv2
from scipy.ndimage import gaussian_filter1d
from scipy.signal import find_peaks
from PIL import Image, ImageDraw, ImageFilter

ROOT=Path.cwd()
rng=np.random.default_rng(61719)
def save_rgb(a,path):
    Image.fromarray(np.uint8(np.clip(a,0,255))).save(path)

def portrait():
    im=cv2.imread('bili_cover.jpg'); H,W=im.shape[:2]
    rough=[(214,328),(215,275),(228,227),(228,183),(241,169),(263,167),(275,178),(282,167),(289,143),(301,121),(312,105),(333,103),(348,109),(357,94),(370,96),(377,105),(401,94),(420,97),(431,118),(425,138),(436,175),(443,202),(437,213),(446,247),(442,268),(457,277),(466,312),(469,356),(463,408),(450,465),(451,489),(443,507),(450,546),(446,568),(424,582),(349,585),(280,576),(263,557),(267,506),(251,500),(255,460),(268,379),(279,352),(257,349),(251,335),(232,331)]
    mask=np.zeros((H,W),np.uint8)
    pts=np.int32(np.array(rough)*np.array([W/1100,H/618.0]))
    cv2.fillPoly(mask,[pts],3)
    b,g,r=[v.astype('float32') for v in cv2.split(im)]
    inside=mask==3
    mask[inside & (b-r>11) & ((b-g)>0)]=1
    mask[inside & ((r-b>26) | ((g-b)>10)&(r>113))]=2
    cv2.grabCut(im,mask,None,np.zeros((1,65),np.float64),np.zeros((1,65),np.float64),4,cv2.GC_INIT_WITH_MASK)
    a=np.uint8((mask==1)|(mask==3))*255
    # Keep a single silhouette, including the lifted hand.
    n,labels,stats,_=cv2.connectedComponentsWithStats(a)
    a=np.uint8(labels==(1+np.argmax(stats[1:,4])))*255
    a=cv2.GaussianBlur(a,(3,3),.65)
    coords=np.where(a>128); x0=coords[1].min()-4;x1=coords[1].max()+5;y0=coords[0].min()-4;y1=coords[0].max()+5
    rgba=cv2.cvtColor(im,cv2.COLOR_BGR2BGRA);rgba[:,:,3]=a
    cv2.imwrite('figure.png',rgba[y0:y1,x0:x1])
    print('figure',x0,y0,x1-x0,y1-y0)
    # An empty interior from the source PV. Map the two panes either side of the mullion.
    src=cv2.imread('empty-room.png')
    oh,ow=880,1170
    u,v=np.meshgrid(np.linspace(0,1,ow,dtype='float32'),np.linspace(0,1,oh,dtype='float32'))
    mx=(191.0+(394.8-191.0)*np.minimum(u*2,1)+np.maximum(u-.5,0)*2*(579-406.0)+np.where(u>.5,11.2,0))*1.6
    my=(74.+v*287.)*1.6
    room=cv2.remap(src,mx.astype('float32'),my.astype('float32'),cv2.INTER_CUBIC)
    cv2.imwrite('room.jpg',room,[cv2.IMWRITE_JPEG_QUALITY,98])

def landscape():
    width,height=2580,1500
    x,y=np.meshgrid(np.linspace(0,1,width,dtype='float32'),np.linspace(0,1,height,dtype='float32'))
    def field(nx,ny):
        a=rng.random((ny,nx),dtype='float32')*2-1
        return cv2.resize(a,(width,height),interpolation=cv2.INTER_CUBIC)
    n1=field(8,6);n2=field(21,12);n3=field(53,33);n4=field(103,64);n5=field(250,139)
    n=.49*n1+.26*n2+.145*n3+.072*n4+.033*n5
    path=.91-.75*x+.12*np.sin(x*6.7-.8)+.07*np.sin(x*13.+1.0)
    d=y-path;warp=d+(.105*n1+.068*n2+.021*n3+.010*n4)
    def g(v,s):return np.exp(-v*v/(2*s*s))
    neb=.27*g(warp,.22)+.48*g(warp-.05,.090)+.29*g(warp+.023,.055)
    long=np.clip(.74+.29*np.sin(x*5.2-1)+.24*n,0,1.32)
    rgb=np.array([12.,13.,35.],dtype='float32')+np.zeros((*x.shape,3),np.float32)
    rgb+=np.array([19,14,33],np.float32)*(1.-y[:,:,None])
    rgb+=np.array([33,30,76],np.float32)*(g(warp+.13,.17)*(.76+.56*n2))[:,:,None]
    rgb+=np.array([87,61,109],np.float32)*(neb*long*np.clip(.66+1.05*n,0,1.5))[:,:,None]
    silk=g(warp-.010,.012+.012*np.abs(n2))*.18+g(warp-.054,.018)*.21+g(warp+.027,.028)*.15
    rgb+=np.array([108,88,101],np.float32)*(silk*long*(.68+.55*n3))[:,:,None]
    rose=g(x-.67,.22)*g(warp,.14)*np.clip(.5+.90*n,0,1.2)
    rgb+=np.array([106,52,32],np.float32)*rose[:,:,None]
    cool=g(x-.24,.27)*g(warp+.08,.11)*np.clip(.68+.73*n,0,1.4)
    rgb+=np.array([10,35,42],np.float32)*cool[:,:,None]
    rgb+=np.array([14,10,22],np.float32)*((n3+n4)*neb)[:,:,None]
    rgb+=rng.normal(0,.95,(height,width)).astype(np.float32)[:,:,None]
    im=Image.fromarray(np.uint8(np.clip(rgb,0,255))).convert('RGB')
    overlay=Image.new('RGB',im.size); glow=Image.new('RGB',im.size)
    dr=ImageDraw.Draw(overlay); dg=ImageDraw.Draw(glow)
    for j in range(5900):
        xx=int(rng.random()*width);yy=int(rng.random()*height)
        light=rng.random()**3; rr=rng.random()
        mag=(.4+light*1.15) if rr>.0065 else (1.8+light*1.7)
        col=random.Random(j+933).choice([(226,223,246),(147,195,230),(250,206,169),(183,158,213)])
        fac=(.14+.76*light) if rr>.0065 else (.65+.35*light)
        c=tuple(round(h*fac) for h in col)
        if mag<.75: dr.point((xx,yy),fill=c)
        else: dr.ellipse((xx-mag,yy-mag,xx+mag,yy+mag),fill=c)
        if mag>1.8:
            a=int(mag*2.2)
            for k in range(1,a+1):
                cc=tuple(int(z*(1-k/(a+1))*.66) for z in col)
                dr.point((xx,yy+k),cc);dr.point((xx,yy-k),cc)
                if k<a*.71: dr.point((xx+k,yy),cc);dr.point((xx-k,yy),cc)
            dg.ellipse((xx-3.5,yy-3.5,xx+3.5,yy+3.5),tuple(round(k*.57) for k in col))
    rgb=np.asarray(im,dtype='float32')+np.asarray(overlay,dtype='float32')*.82+np.asarray(glow.filter(ImageFilter.GaussianBlur(4)),dtype='float32')
    save_rgb(rgb,'sky.png')
    # Backlit ridgelines, distant planes dissolve into the violet haze.
    width,height=2400,800
    ridge=Image.new('RGBA',(width,height))
    xx=np.linspace(0,1,width)
    for k, (hh,amp,color) in enumerate([(0.29,.085,(159,129,151,152)),(.38,.080,(131,103,138,204)),(.49,.086,(96,77,117,238)),(.59,.069,(65,54,91,253)),(.76,.063,(39,35,64,255))]):
        f=np.zeros_like(xx)
        for step,wt in [(8,1),(19,.35),(47,.14),(123,.045),(312,.015)]:
            s=rng.uniform(-1,1,step);f+=wt*np.interp(xx,np.linspace(0,1,step),s)
        yy=(hh+amp*f)*height
        points=list(zip(range(width),yy.astype(int)))+[(width,height),(0,height)]
        rd=ImageDraw.Draw(ridge);rd.polygon(points,fill=color)
        if k in (0,1,2):
            edge=(min(color[0]+29,255),min(color[1]+22,255),min(color[2]+17,255),color[3])
            rd.line(points[:-2],fill=edge,width=1)
    ridge.save('ranges.png')

def timing():
    d=np.load('stem-energy.npz')
    def norm(a,p=.94):
        lo,hi=np.quantile(a,[.04,p]);return np.clip((a-lo)/max(1.e-5,hi-lo),0,1).astype('float32')
    env={k:norm(gaussian_filter1d(d[k],1.8),.97) for k in ('drums','bass','voice')}
    # Analyze the periodic drum transients with a tempo/phase search.
    a=d['drums']; onset=np.maximum(0,a-gaussian_filter1d(a,3.5)); t=np.arange(len(a))*.01
    step=t[(t>22)&(t<135)]; v=onset[(t>22)&(t<135)]; v=np.clip(v,0,np.quantile(v,.99))
    tempos=np.linspace(93,97,401); co=np.array([np.sum(v*np.exp(-2j*np.pi*step*b/60)) for b in tempos])
    k=int(np.argmax(np.abs(co)));period=60/tempos[k];phase=(-np.angle(co[k])/(2*np.pi)*period)%period
    np.savez('motion.npz',**env,period=period,phase=phase)
    print('bpm',tempos[k],'phase',phase)
    raw=json.loads(Path('aligned.json').read_text(encoding='utf8')); seq=[]
    def stamp(t):
        cs=int(np.floor(t*100+.5));return f'{cs//6000:02d}:{(cs//100)%60:02d}.{cs%100:02d}'
    for line in raw:
        words=line['words']; it=iter(words); out=''
        for c in line['text']:
            if '\u3400'<=c<='\u9fff':
                w=next(it);assert w['c']==c; out+=f"<{stamp(w['s'])}>{c}"
            else:out+=c
        out+=f"<{stamp(words[-1]['e'])}>"
        seq.append(f"[{stamp(min(line['start'],words[0]['s']))}]"+out)
    src='[ti:窗]\n[ar:张卡斯、洛天依]\n[al:一一]\n[by:逐字时间由网易云逐行歌词与分离人声自动对齐]\n'+'\n'.join(seq)+'\n'
    Path('synced.lrc').write_bytes(src.replace('\n','\r\n').encode('utf-8'))
if __name__=='__main__':
    portrait();landscape();timing()

