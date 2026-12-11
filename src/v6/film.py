"""Draw the stellar panorama and physical typography through two refracting panes."""
import argparse
from pathlib import Path
import sys

import moderngl as gl
import numpy as np
from PIL import Image

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from v6.shots import camera, pack
from v6.subtitles import OpticalType, smooth
from v4.film import Film as WindowStudy, FPS
from v5.film import Film as TravellingFilm, SKY_VERTEX


class Film(TravellingFilm):
    title='窗 · V6 星幕'
    meter_origin=(-.83,-.73)
    meter_bar=(.011,.0047,.004,.047)
    comment=('张卡斯 词曲、编曲、调校、混音 / 洛天依 演唱 / V6 原创窗景与曲面排字。 '
             'Milky Way colour adaptation from Deep Star Maps 2020. Visualization by Ernie Wright, '
             'NASA/Goddard Space Flight Center Scientific Visualization Studio. '
             'Gaia DR2, ESA/Gaia/DPAC. Bright Star Catalog, Yale University. '
             'Milky Way panorama, ESO / S. Brunier. https://svs.gsfc.nasa.gov/4851/ ')

    def make_lettering(self,ctx,rows,duration):
        return OpticalType(ctx,rows,duration)

    def load_star_map(self, ctx, work):
        with Image.open(HERE/'assets'/'galactic-night.webp') as plate:
            return ctx.texture(plate.size,3,plate.convert('RGB').tobytes(),alignment=1)

    def shader(self,name):
        if name=='material.frag':
            room=WindowStudy.shader(self,name).replace('void main()', 'void shadeRoom()',1)
            v5=(HERE.parent/'v5'/'surfaces.glsl').read_text('utf-8').replace('void main()', 'void shadeSet()',1)
            return room+'\n'+v5+'\n'+(HERE/'materials.glsl').read_text('utf-8')
        file=HERE/name
        if file.is_file():
            return file.read_text('utf-8').replace('#include "celestial.glsl"',(HERE/'celestial.glsl').read_text('utf-8'))
        return super().shader(name)

    def __init__(self,work,width=1920,height=1080):
        WindowStudy.__init__(self,work,width,height)
        ctx=self.ctx
        self.camera=camera()
        self.text.attach_camera(self.camera)
        self.door_time=self.text.rows[17]['words'][1]['s']
        self.baked_angle=0.
        self.room_fb=ctx.framebuffer(depth_attachment=self.room_depth)
        self.star_map=self.load_star_map(ctx,work)
        self.star_map.repeat_y=False
        self.star_map.build_mipmaps()
        self.star_map.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
        self.star_map.anisotropy=min(4.,ctx.max_anisotropy)
        tri=ctx.buffer(np.array([[-1,-1],[3,-1],[-1,3]],'f4').tobytes())
        self.sky=ctx.program(vertex_shader=SKY_VERTEX,fragment_shader=self.shader('horizon.frag'))
        self.sky_vao=ctx.vertex_array(self.sky,[(tri,'2f','p')])
        self.sky['sky'],self.sky['paper'],self.sky['size']=6,2,(width,height)
        self.pane['transmitted'],self.pane['size']=0,(width,height)
        for name,unit in (('sky',6),('paper',2)):
            if name in self.pane: self.pane[name]=unit
        self.meter=ctx.program(vertex_shader=self.shader('meter.vert'),fragment_shader=self.shader('meter.frag'))
        self.meter['origin'],self.meter['barSize']=self.meter_origin,self.meter_bar
        quad=ctx.buffer(np.array([[0,0],[1,0],[0,1],[0,1],[1,0],[1,1]],'f4').tobytes())
        self.bands=ctx.buffer(reserve=32*4,dynamic=True)
        self.meter_vao=ctx.vertex_array(self.meter,[(quad,'2f','corner'),(self.bands,'1f /i','amplitude')])

    def cast_room_shadows(self,angle,motion):
        self.shadow['doorAngle']=angle
        if abs(angle-self.baked_angle)>.00001:
            self.bake_shadow(self.room_fb,self.key_vp,('fixed','cloth'),(0.,0.,0.,0.))
            self.baked_angle=angle
        self.bake_shadow(self.sash_fb,self.sill_vp,('sash',),motion)

    def window_meter(self,frame,pose):
        if pose.segment!=9 and not 95.55<frame/FPS<103.21:
            self.bands.write(self.score.bands[frame].tobytes())
            self.meter['vp'].write(pack(pose.vp))
            self.meter['offset'],self.meter['direction']=tuple(pose.offset),1. if pose.eye[2]<0 else -1.
            self.meter_vao.render(instances=32)

    def draw(self,frame):
        ctx=self.ctx
        t=frame/FPS
        pose=self.camera.sample(t)
        vp=pack(pose.vp)
        eye,offset=tuple(pose.eye),tuple(pose.offset)
        motion,strike=self.movement(frame)
        angle=.98*smooth((t-self.door_time)/1.42)
        self.cast_room_shadows(angle,motion)
        self.ms.use();self.ms.depth_mask=True
        self.ms.clear(.06,.06,.11,1.,depth=1.)
        self.room_depth.use(4);self.sash_depth.use(5);self.paper.use(2);self.star_map.use(6)
        for prog in (self.body,self.pane):
            prog['vp'].write(vp)
            prog['eye'],prog['offset'],prog['motion'],prog['doorAngle']=eye,offset,motion,angle
        first,count=self.ranges['sash']
        self.body_vao.render(first=0,vertices=first+count)
        self.ms.depth_mask=False
        self.sky['inverseVP'].write(pack(np.linalg.inv(pose.vp)))
        self.sky['eye'],self.sky['offset'],self.sky['clock']=eye,offset,t
        self.sky_vao.render()
        ctx.enable(gl.BLEND | gl.PROGRAM_POINT_SIZE)
        self.text.draw(t,pose)
        self.window_meter(frame,pose)
        self.dust['vp'].write(vp)
        self.dust['offset'],self.dust['clock']=offset,t
        self.dust_vao.render(mode=gl.POINTS)
        # Resolve the opaque set AND the type before refracting them. The original depth
        # buffer in MSAA still occludes the inscription at the stile, cloth and sash.
        ctx.disable(gl.BLEND | gl.PROGRAM_POINT_SIZE)
        ctx.copy_framebuffer(self.resolved,self.ms)
        self.ms.use()
        self.scene_tex.use(0);self.paper.use(2);self.star_map.use(6)
        self.pane['strike']=strike
        first,count=self.ranges['glazing']
        self.pane_vao.render(first=first,vertices=count)
        self.ms.depth_mask=True
        ctx.disable(gl.DEPTH_TEST)
        ctx.copy_framebuffer(self.resolved,self.ms)
        self.glow_fb.use();self.scene_tex.use(0)
        self.bloom_vao.render()
        self.final.use();self.glow_tex.use(1)
        self.finish['clock'],self.finish['exposure']=t,smooth(t/.45)*smooth((self.score.duration-t)/.86)
        self.finish_vao.render()


def main(film_type=Film):
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('work',type=Path);cli.add_argument('output',type=Path)
    cli.add_argument('--frames',nargs='+',type=float)
    args=cli.parse_args()
    film=film_type(args.work)
    if args.frames:
        for t in args.frames:
            if not 0<=t<film.score.duration:cli.error('Frame outside the song')
            out=args.output if len(args.frames)==1 and args.output.suffix.lower()=='.png' else args.output/f'{t:07.3f}.png'
            out.parent.mkdir(parents=True,exist_ok=True)
            film.image(min(round(t*FPS),film.score.count-1)).save(out)
    else:
        film.encode(args.output)
        from render import check_palette
        check_palette(film,args.output)


if __name__=='__main__':
    main()
