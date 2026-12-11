import cv2, numpy as np
from PIL import Image
r=np.random.default_rng(83042)
N=1120
def noise(grid):
 a=r.normal(0,1,(grid,grid)).astype('float32')
 return cv2.resize(a,(N,N),interpolation=cv2.INTER_CUBIC)
base=132+15*noise(6)+10*noise(13)+7*noise(27)+4*noise(58)+3*noise(123)+r.normal(0,2,(N,N)).astype('float32')
Y,X=np.mgrid[:N,:N]
for j in range(640):
 x=int(r.integers(0,N));y=int(r.integers(0,N));rad=min(96,max(2,int(2+r.pareto(1.19)*3.7)))
 w=int(rad*1.6+4);x0=max(0,x-w);x1=min(N,x+w+1);y0=max(0,y-w);y1=min(N,y+w+1)
 dx=(X[y0:y1,x0:x1]-x)/rad;dy=(Y[y0:y1,x0:x1]-y)/rad
 d=np.sqrt(dx*dx+dy*dy); phi=np.arctan2(dy,dx)
 rim=np.exp(-((d-1)/.14)**2);bounce=np.exp(-((d-.74)/.18)**2)
 depth=13*np.exp(-(d/.76)**4)
 base[y0:y1,x0:x1]+=rim*(12-19*np.cos(phi+.67))+bounce*7*np.cos(phi+.63)-depth
Image.fromarray(np.uint8(np.clip(base,0,255))).save('moon.png')

