"""V6.4 renderer. One right-hand light supplies the cut edge, the exterior plume and the instrumental."""
import importlib.util
from pathlib import Path
import sys

import moderngl as gl
import numpy as np
from PIL import Image,ImageFont

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('window_v63',HERE.parent/'v6.3'/'film.py')
v63=importlib.util.module_from_spec(spec)
spec.loader.exec_module(v63)
sys.path.insert(0,str(HERE))
from cut import Cut,HIT,MOON,IMPACT,REVERSE,FLIGHT
from fracture import mesh
from v5.camera import pack
from v6.subtitles import EM,smooth
from v4.film import FPS

STARS=(HERE.parent/'v6'/'celestial.glsl').read_text('utf-8')
CATALOG=STARS.replace('vec3 stars(', 'vec3 galacticBase(')+(HERE/'skyfield.glsl').read_text('utf-8')

# Physical camera-space offsets keep the kinetic words and meter linked during the crossing.
class Lettering(v63.Lettering):
    def cue_site(self,pose,cue):
        if pose.segment==IMPACT and cue.row==15:
            t=self.time
            move=smooth((t-71.31)/1.22)
            pixel=(1036.+195.*move,589.+49.*move)
            depth=max(1.58,.46-pose.eye[2])+.62*move
            return v63.previous.focal_plane(pose,pixel,depth,.140)
        if pose.segment==REVERSE and cue.row==15:
            return (np.array((.68,.17,-.35)),np.array((1.,0.,0.)),np.array((0.,1.,0.)),
                    np.array((0.,0.,-1.)),.219)
        return super().cue_site(pose,cue)

    def window_site(self,pose,row,group):
        if pose.segment==IMPACT and row!=15:
            segment=pose.segment
            pose.segment=5
            try: return super().window_site(pose,row,group)
            finally: pose.segment=segment
        return super().window_site(pose,row,group)

    def draw(self,t,pose):
        if pose.segment==FLIGHT:
            # Same interlude credit treatment as V6.3, with the new exterior camera.
            pose.segment=6
            try: super().draw(t,pose)
            finally: pose.segment=FLIGHT
        else: super().draw(t,pose)

    def quiet_site(self,pose,event):
        if pose.segment==FLIGHT:
            pose.segment=6
            try: return super().quiet_site(pose,event)
            finally: pose.segment=FLIGHT
        return super().quiet_site(pose,event)


class Film(v63.Film):
    title='窗 · V6.4 破窗见星'
    edit=staticmethod(Cut)
    fracture_geometry=staticmethod(mesh)
    lettering_class=Lettering
    comment=(v63.Film.comment+' V6.4 原创暖窗与连续破窗。附加星野经艺术调色。'
             ' Pleiades and Rho Ophiuchi: NASA/JPL-Caltech/UCLA. '
             'Andromeda in ultraviolet: NASA/JPL-Caltech. PIA13121, PIA13974, PIA15416.')

    def make_lettering(self,ctx,rows,duration):
        font=HERE.parent/'v6.1'/'assets'/'smiley-sans'/'SmileySans-Oblique.otf'
        return self.lettering_class(ctx,rows,duration,lyric_font=ImageFont.truetype(str(font),EM),
                         echo_bend=.20,lyric_slant=0.,stile_exceptions=(6,7,8,19,20,21))

    def shader(self,name):
        if name in ('glass.frag','splinters.frag','splinters.vert'):
            return (HERE/name).read_text('utf-8').replace('#include "catalog"',CATALOG).replace(
                '#include "optics"',(HERE/'optics.glsl').read_text('utf-8'))
        source=super().shader(name)
        if name=='material.frag':
            # Only rename the last V6.3 surface entry; its nested material functions are intact.
            source=source.replace('void main()', 'void paintedRoom()',1)+'\n'+(HERE/'lamp.glsl').read_text('utf-8')
        return source.replace(STARS,CATALOG)

    def __init__(self,work,width=1920,height=1080):
        super().__init__(work,width,height)
        self.camera=self.edit(self.camera)
        self.text.attach_camera(self.camera)
        ctx=self.ctx
        self.fields={}
        for name in ('m45','rho','m31'):
            with Image.open(HERE/'assets'/(name+'.webp')) as im:
                pic=ctx.texture(im.size,3,im.convert('RGB').tobytes(),alignment=1)
            pic.repeat_x=pic.repeat_y=False
            pic.build_mipmaps()
            pic.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
            pic.anisotropy=min(4.,ctx.max_anisotropy)
            self.fields[name]=pic
        self.splinters=p=ctx.program(vertex_shader=self.shader('splinters.vert'),fragment_shader=self.shader('splinters.frag'))
        data,self.attached,self.ejected,count,flying=self.fracture_geometry()
        layout=(ctx.buffer(data.tobytes()),'3f 3f 2f 1f 1f 3f 3f 3f 1f 1f',
                'pos','normal','paneUV','distanceToEdge','cutFace','pivot','velocity','spin','seed','mobile')
        self.chips=ctx.vertex_array(p,[layout])
        self.chip_depth=ctx.program(vertex_shader=self.shader('splinters.vert'),fragment_shader='#version 330\nvoid main(){}')
        self.chip_depth_vao=ctx.vertex_array(self.chip_depth,[layout],skip_errors=True)
        p['size'],p['transmitted']=(width,height),0
        if 'sky' in p: p['sky']=6
        p['hinge']=self.body['hinge'].value
        p['releaseSash']=self.movement(int(HIT*FPS))[0][:2]
        self.chip_depth['hinge']=p['hinge'].value
        self.chip_depth['releaseSash']=p['releaseSash'].value
        self.optics=[prog for prog in (self.sky,self.pane,self.glass,self.backdrop,p) if 'fieldPlate' in prog]
        for prog in self.optics: prog['fieldPlate']=16
        print(f'右扇 {count} 块共边玻璃，{flying} 块离框',flush=True)

    def set_sky(self,t):
        if t<42.53:
            name,center,lens='m45',(-.28,.24,1.),(1.16,.89,-.22,.89)
        elif t<55.18:
            name,center,lens='m45',(.16,.30,1.),(.91,.70,.10,.96)
        elif t<84.52:
            name,center,lens='rho',(-.12,.26,1.),(1.12,1.10,-.19,.97)
        elif t<115.82:
            name,center,lens='m31',(-.40,.53,1.),(.78,.58,.09,.95)
        elif t<136.05:
            name,center,lens='m31',(-.25,.48,1.),(.84,.63,-.12,1.)
        else:
            name,center,lens='m45',(-.32,.31,1.),(1.06,.81,-.13,.85)
        self.fields[name].use(16)
        for p in self.optics:
            p['fieldDirection'],p['fieldLens']=center,lens

    def draw_window_sky(self,t,pose):
        self.sky['inverseVP'].write(pack(np.linalg.inv(pose.vp)))
        self.sky['eye'],self.sky['offset'],self.sky['clock']=tuple(pose.eye),tuple(pose.offset),t
        self.sky_vao.render()

    def room_exposure(self,t):
        return smooth(t/.45)*smooth((self.score.duration-t)/.86)

    def draw(self,frame):
        t=frame/FPS
        pose=self.camera.sample(t)
        self.set_sky(t)
        self.body['moonCue']=1. if pose.segment==MOON else 0.
        if pose.segment in v63.LOCATIONS or pose.segment==3:
            super().draw(frame)
            return
        ctx=self.ctx
        vp=pack(pose.vp)
        eye,offset=tuple(pose.eye),tuple(pose.offset)
        motion,strike=self.movement(frame)
        angle=.98*smooth((t-self.door_time)/1.42)
        self.cast_room_shadows(angle,motion)
        self.ms.use()
        self.ms.depth_mask=True
        self.ms.clear(.06,.06,.11,1.,depth=1.)
        self.room_depth.use(4);self.sash_depth.use(5);self.paper.use(2);self.star_map.use(6)
        self.chart.use(7)
        for prog in (self.body,self.pane):
            prog['vp'].write(vp)
            prog['eye'],prog['offset'],prog['motion'],prog['doorAngle']=eye,offset,motion,angle
        first,count=self.ranges['sash']
        self.body_vao.render(first=0,vertices=first+count)
        self.ms.depth_mask=False
        self.draw_window_sky(t,pose)
        ctx.enable(gl.BLEND|gl.PROGRAM_POINT_SIZE)
        if pose.segment!=FLIGHT:
            self.text.draw(t,pose)
            self.window_meter(frame,pose)
        self.dust['vp'].write(vp)
        self.dust['offset'],self.dust['clock']=offset,t
        self.dust_vao.render(mode=gl.POINTS)
        ctx.disable(gl.BLEND|gl.PROGRAM_POINT_SIZE)
        self.resolve_for_transmission()
        self.pane['strike']=strike
        first,count=self.ranges['glazing']
        self.pane_vao.render(first=first,vertices=count)
        if t>=self.collision:
            self.ms.depth_mask=True
            p=self.splinters
            p['vp'].write(vp)
            p['eye'],p['offset'],p['elapsed'],p['sash']=eye,offset,t-self.collision,motion[:2]
            self.chips.render(vertices=self.attached)
            if t<84.52:
                self.resolve_for_transmission()
                self.chips.render(first=self.attached,vertices=self.ejected)
        if pose.segment==FLIGHT:
            self.focus_fb.use()
            self.focus_fb.depth_mask=True
            self.focus_fb.clear(depth=1.)
            d=self.chip_depth
            d['vp'].write(vp)
            d['offset'],d['elapsed'],d['sash']=offset,t-self.collision,motion[:2]
            self.chip_depth_vao.render(first=self.attached,vertices=self.ejected)
            self.resolve_for_transmission()
            self.ms.depth_mask=False
            ctx.disable(gl.DEPTH_TEST)
            self.focus_depth.use(10)
            self.focus['focalDistance'],self.focus['table']=1.26+.95*smooth((t-80.)/3.4),0.
            self.focus_vao.render()
            ctx.enable(gl.BLEND)
            self.text.draw(t,pose)
            self.window_meter(frame,pose)
            ctx.disable(gl.BLEND)
        self.ms.depth_mask=True
        ctx.disable(gl.DEPTH_TEST)
        ctx.copy_framebuffer(self.resolved,self.ms)
        self.glow_fb.use();self.scene_tex.use(0);self.bloom_vao.render()
        self.final.use();self.glow_tex.use(1)
        self.finish['clock'],self.finish['exposure']=t,self.room_exposure(t)
        self.finish_vao.render()

if __name__=='__main__':
    from publish import main
    main(Film)
