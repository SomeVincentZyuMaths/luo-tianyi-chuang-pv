"""A bounded 3D dust cloud, and a finite star catalogue in the coordinates of the room."""
from pathlib import Path

import moderngl as gl
import numpy as np

from v5.camera import pack
from v5.film import SKY_VERTEX

HERE=Path(__file__).resolve().parent
LOW=(-48.,-19.,2.2)
HIGH=(48.,43.,80.)
SHAPE=(160,96,132)


def dust_volume():
    nx,ny,nz=SHAPE
    grids=[np.linspace(lo,hi,n,dtype='f4') for lo,hi,n in zip(LOW,HIGH,SHAPE)]
    z,y,x=np.meshgrid(grids[2],grids[1],grids[0],indexing='ij',sparse=True)
    rng=np.random.default_rng(18271)
    lattice=rng.random((64,64,64),dtype='f4')

    def noise(x,y,z):
        integer=[np.floor(a).astype('i4') for a in (x,y,z)]
        tx,ty,tz=[(a-i).astype('f4') for a,i in zip((x,y,z),integer)]
        tx,ty,tz=[v*v*(3.-2.*v) for v in (tx,ty,tz)]
        ix,iy,iz=integer
        def sheet(k):
            a=lattice[k%64,iy%64,ix%64]*(1.-tx)+lattice[k%64,iy%64,(ix+1)%64]*tx
            b=lattice[k%64,(iy+1)%64,ix%64]*(1.-tx)+lattice[k%64,(iy+1)%64,(ix+1)%64]*tx
            return a*(1.-ty)+b*ty
        return sheet(iz)*(1.-tz)+sheet(iz+1)*tz

    warp=(noise(x*.075,y*.095,z*.076)-.5)*6.4
    fractal=(.51*noise(.24*x+.17*warp,.34*y,.20*z)+.29*noise(.51*x,.64*y+.34*warp,.47*z)
             +.14*noise(.97*x,1.12*y,.89*z)+.06*noise(1.92*x,1.59*y,1.43*z))
    # Separate clouds on oblique, curved axes. Clear sight lines between them reveal the far plate.
    def filament(cx,cy,cz,sx,sy,sz,tilt,bow):
        dx=x-cx
        backbone=cy+tilt*dx+bow*np.sin(.14*dx)+.12*(z-cz)+.61*warp
        return np.exp(-(dx/sx)**2-((y-backbone)/sy)**2-((z-cz+.21*dx)/sz)**2)
    near=filament(-4.2,2.7,14.8,4.8,.91,2.7,-.36,.45)
    middle=filament(7.5,9.1,30.5,8.8,1.8,4.5,.46,1.7)
    back=filament(-10.5,16.8,48.7,14.4,2.85,6.8,.34,2.3)
    distant=filament(21.,10.8,64.0,13.,1.55,5.8,-.24,1.3)
    ridge=.66*near+middle+back+.79*distant
    fine=np.clip((fractal-.28)*2.30,0.,1.)
    lit=np.clip(ridge*fine**1.90*2.35,0.,1.)
    dust=np.clip(ridge*np.clip((.63-fractal)*2.38,0.,1.)**1.45*.91,0.,1.)
    warm=np.clip(.25+.68*filament(-8.,16.,48.,7.5,3.6,6.6,.19,.8)
                 +.32*(noise(x*.061+4.,y*.095,z*.12)-.43),0.,1.)
    # A directional optical-depth integral through neighbouring volume cells shapes their lit rims.
    shade=np.ones_like(lit)
    opacity=lit+.60*dust
    for i in range(1,7):
        sample=np.roll(opacity,(-i,-i,2*i),axis=(0,1,2))
        shade*=np.exp(-.18*sample)
    volume=np.stack((lit,dust,warm,shade),axis=-1)
    return np.rint(volume.clip(0,1)*255).astype('u1')


def detail_texture():
    rng=np.random.default_rng(928)
    side=64
    coords=np.indices((side,side,side),dtype='f4')/side
    total=np.zeros((side,side,side),'f4')
    for spacing,weight in ((4,.46),(8,.29),(16,.16),(32,.09)):
        grid=rng.random((spacing,spacing,spacing),dtype='f4')
        xyz=coords*spacing
        base=np.floor(xyz).astype(int)
        u=xyz-base
        u=u*u*(3.-2.*u)
        for dz in (0,1):
            for dy in (0,1):
                for dx in (0,1):
                    blend=weight
                    for k,plus in enumerate((dz,dy,dx)):
                        blend=blend*(u[k] if plus else 1.-u[k])
                    total+=blend*grid[(base[0]+dz)%spacing,(base[1]+dy)%spacing,(base[2]+dx)%spacing]
    return np.rint(total*255).astype('u1')


def catalogue():
    rng=np.random.default_rng(197512)
    # A common centre distribution binds stars and dust while retaining distinct distances.
    n=5100
    z=np.exp(rng.uniform(np.log(4.2),np.log(135.),n))
    x=z*rng.uniform(-1.50,1.50,n)
    y=z*rng.uniform(-.37,.99,n)
    positions=[np.stack((x,y,z),axis=1)]
    for center,spread,size in [((3.2,2.65,14.),(.84,.57,1.9),112),
                               ((-7.7,7.4,34.),(2.0,1.65,3.3),285),
                               ((16.,13.3,52.),(3.9,2.5,6.2),340),
                               ((-20.,20.5,78.),(5.5,3.0,8.4),315)]:
        positions.append(rng.normal(center,spread,(size,3)))
    p=np.concatenate(positions)
    seed=rng.random(len(p))
    radiance=.08+.89*rng.random(len(p))**3.9
    stars=np.column_stack((p,radiance,seed,rng.random(len(p))))
    close=rng.normal((-2.45,2.95,10.7),(.38,.18,.72),(49,3))
    group=np.column_stack((close,rng.uniform(.19,.88,49),rng.uniform(.18,.76,49),rng.random(49)))
    singers=[[-2.22,2.79,10.2,1.,.23,-1.],[-2.72,2.73,11.25,.96,.91,-2.]]
    return np.vstack((stars,group,singers)).astype('f4')


class StarField:
    def __init__(self,ctx,width,height,work):
        self.ctx=ctx
        cache=work/'v7-dust.rgba'
        if (not cache.is_file() or cache.stat().st_size!=int(np.prod(SHAPE))*4
                or cache.stat().st_mtime < Path(__file__).stat().st_mtime):
            dust_volume().tofile(cache)
        self.density=ctx.texture3d(SHAPE,4,cache.read_bytes(),alignment=1)
        self.density.repeat_x=self.density.repeat_y=self.density.repeat_z=False
        self.density.filter=(gl.LINEAR,gl.LINEAR)
        detail=detail_texture()
        self.detail=ctx.texture3d(detail.shape,1,detail.tobytes(),alignment=1)
        self.detail.filter=(gl.LINEAR,gl.LINEAR)
        self.map=ctx.texture((width//3,height//3),4,dtype='f2')
        self.map.repeat_x=self.map.repeat_y=False
        self.map.filter=(gl.LINEAR,gl.LINEAR)
        self.target=ctx.framebuffer([self.map])
        self.fog=p=ctx.program(vertex_shader=SKY_VERTEX,fragment_shader=(HERE/'dust.frag').read_text('utf-8'))
        tri=ctx.buffer(np.array([[-1,-1],[3,-1],[-1,3]],'f4').tobytes())
        self.slab=ctx.vertex_array(p,[(tri,'2f','p')])
        p['volume'],p['fineDust'],p['low'],p['high'],p['size']=19,22,LOW,HIGH,self.target.size
        self.stars=p=ctx.program(vertex_shader=(HERE/'stars.vert').read_text('utf-8'),
                                fragment_shader=(HERE/'stars.frag').read_text('utf-8'))
        corner=ctx.buffer(np.array([[-1,-1],[1,-1],[-1,1],[-1,1],[1,-1],[1,1]],'f4').tobytes())
        objects=catalogue()
        self.count=len(objects)
        self.points=ctx.vertex_array(p,[(corner,'2f','corner'),
                (ctx.buffer(objects.tobytes()),'3f 3f /i','position','properties')])
        p['size'],p['cloudImage']=(width,height),20

    def prepare(self,pose,music):
        self.ctx.disable(gl.BLEND|gl.DEPTH_TEST)
        self.target.use()
        self.density.use(19)
        self.detail.use(22)
        p=self.fog
        p['inverseVP'].write(pack(np.linalg.inv(pose.vp)))
        p['eye'],p['offset'],p['bass']=tuple(pose.eye),tuple(pose.offset),music[0]
        self.slab.render()
        self.map.use(20)

    def lights(self,pose,music,voices,defocus):
        p=self.stars
        p['vp'].write(pack(pose.vp))
        p['offset'],p['music'],p['voices'],p['defocus']=tuple(pose.offset),music,voices,defocus
        self.ctx.enable(gl.BLEND)
        self.ctx.blend_func=(gl.ONE,gl.ONE)
        self.points.render(instances=self.count)
        self.ctx.blend_func=(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA)
        self.ctx.disable(gl.BLEND)
