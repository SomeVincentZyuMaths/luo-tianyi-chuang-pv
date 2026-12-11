"""Build a displaced sphere and its fine-scale normals from NASA's LRO maps."""
from pathlib import Path
import moderngl as gl
import numpy as np
from PIL import Image

from v5.camera import pack

HERE=Path(__file__).resolve().parent
DIRECTION=np.array([.445,.427,1.])
DIRECTION/=np.linalg.norm(DIRECTION)
HERO_RADIUS=.061
WIDE_RADIUS=.020
LUNAR_RADIUS_METRES=1737400.

def coordinates(u,v):
    lon=(2.*u-1.)*np.pi
    lat=(.5-v)*np.pi
    lon,lat=np.broadcast_arrays(lon,lat)
    co,si=np.cos(lon),np.sin(lon)
    c,s=np.cos(lat),np.sin(lat)
    outward=np.stack((si*c,s,co*c),axis=-1)
    east=np.stack((co,np.zeros_like(co),-si),axis=-1)
    north=np.stack((-si*s,c,-co*s),axis=-1)
    return outward,east,north

def topology(height):
    # The map is equirectangular and its pixel centres lie half a sample inside the footprint.
    h,w=height.shape
    cols,rows=256,144
    u,v=np.meshgrid(np.linspace(0.,1.,cols+1),np.linspace(0.,1.,rows+1))
    x=u*w-.5
    y=np.clip(v*h-.5,0.,h-1.)
    ix=np.floor(x).astype(int)
    iy=np.floor(y).astype(int)
    tx=x-ix
    ty=y-iy
    def longitude_at(j):
        return height[j,ix%w]*(1.-tx)+height[j,(ix+1)%w]*tx
    sampled=(1.-ty)*longitude_at(iy)+ty*longitude_at(np.minimum(h-1,iy+1))
    sampled[0]=height[0].mean()
    sampled[-1]=height[-1].mean()
    sphere,_,_=coordinates(u,v)
    points=sphere*(1.+sampled[:,:,None])
    a=(np.arange(rows)[:,None]*(cols+1)+np.arange(cols)[None,:]).ravel()
    b=a+1
    d=a+cols+1
    c=d+1
    indices=np.stack((a,d,b,b,d,c),axis=1).astype('u4')
    vertices=np.dstack((points,u,v)).astype('f4')
    return vertices,indices

def relief_normals(height):
    h,w=height.shape
    u=(np.arange(w,dtype='f4')[None,:]+.5)/w
    v=(np.arange(h,dtype='f4')[:,None]+.5)/h
    outward,east,north=coordinates(u,v)
    cos_lat=np.maximum(.02,np.cos((.5-v)*np.pi))
    slope_east=(np.roll(height,-1,axis=1)-np.roll(height,1,axis=1))/(4.*np.pi/w*cos_lat)
    slope_north=-np.gradient(height,axis=0)/(np.pi/h)
    normal=outward-east*slope_east[:,:,None]-north*slope_north[:,:,None]
    normal/=np.linalg.norm(normal,axis=2,keepdims=True)
    return np.rint((normal*.5+.5)*255.).astype('u1')

class Moon:
    def __init__(self,ctx):
        self.ctx=ctx
        with Image.open(HERE/'assets'/'ldem_4_uint.tif') as dem:
            # Each DN is half a metre. Centre the relief before applying it to the sphere.
            height=np.asarray(dem,dtype='f4')
        height=(height-20000.)*(.5/LUNAR_RADIUS_METRES)
        vertices,indices=topology(height)
        self.program=p=ctx.program(vertex_shader=(HERE/'lunar.vert').read_text('utf-8'),
                                   fragment_shader=(HERE/'lunar.frag').read_text('utf-8'))
        self.vao=ctx.vertex_array(p,[(ctx.buffer(vertices.tobytes()),'3f 2f','point','coord')],
                                  index_buffer=ctx.buffer(indices.tobytes()),index_element_size=4)
        with Image.open(HERE/'assets'/'lroc_color_2k.jpg') as source:
            self.albedo=ctx.texture(source.size,3,source.convert('RGB').tobytes(),alignment=1)
        normals=relief_normals(height)
        self.normal=ctx.texture((height.shape[1],height.shape[0]),3,normals.tobytes(),alignment=1)
        for tex in (self.albedo,self.normal):
            tex.repeat_x=True
            tex.repeat_y=False
            tex.build_mipmaps()
            tex.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
        east=np.cross(DIRECTION,[0.,1.,0.])
        east/=np.linalg.norm(east)
        north=np.cross(east,DIRECTION)
        tilt=np.deg2rad(-14.)
        axes=(east*np.cos(tilt)+north*np.sin(tilt),north*np.cos(tilt)-east*np.sin(tilt),-DIRECTION)
        p['basis'].write(pack(np.column_stack(axes)))
        p['direction']=tuple(DIRECTION)
        p['reflectance'],p['normals']=17,18

    def draw(self,pose,radius):
        # Skip the sphere on reverse shots and on window shots where its silhouette is outside the lens.
        clip=pose.vp[:,:3]@DIRECTION
        if clip[3]<=0.: return
        xy=clip[:2]/clip[3]+pose.offset
        margin=radius*np.linalg.norm(pose.vp[:2,:3],axis=1)/max(.05,clip[3])
        if np.any(np.abs(xy)>1.+1.4*margin): return
        p=self.program
        p['radius']=radius
        p['vp'].write(pack(pose.vp))
        p['eye'],p['offset']=tuple(pose.eye),tuple(pose.offset)
        self.albedo.use(17)
        self.normal.use(18)
        self.ctx.enable(gl.CULL_FACE)
        self.vao.render()
        self.ctx.disable(gl.CULL_FACE)
