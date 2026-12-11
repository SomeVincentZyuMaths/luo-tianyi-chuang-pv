import cv2, numpy as np
from pathlib import Path
img=cv2.imread('figure.png',cv2.IMREAD_UNCHANGED)
h,w=img.shape[:2]
bgr=img[:,:,:3].copy(); alpha=img[:,:,3].copy()
yg,xg=np.ogrid[:h,:w]; zone=(xg>.88*w)&(yg>.511*h)&(yg<.586*h)
mask=np.uint8(zone&(np.min(bgr,axis=2)>125)&(np.max(bgr,axis=2)-np.min(bgr,axis=2)<49))*255
mask=cv2.dilate(mask,np.ones((5,5),np.uint8))
bgr=cv2.inpaint(bgr,mask,5,cv2.INPAINT_TELEA)
m0,m1=int(.520*h),int(.585*h)
edges=[]
for row in [m0-1,m1+1]:
    nz=np.nonzero(alpha[row]>100)[0]; edges.append(nz[-1] if len(nz) else w-5)
for row in range(m0,m1+1):
    edge=round(np.interp(row,[m0,m1],edges)); alpha[row,edge+1:]=0
img[:,:,:3]=bgr;img[:,:,3]=alpha;cv2.imwrite('figure.png',img)
print('Trimmed overlapping cover typography from the character cutout.')

