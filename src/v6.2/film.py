"""Render the linen window, survey table and fractured glass interlude."""
import json
from pathlib import Path
import sys

import moderngl as gl
import numpy as np
from PIL import ImageFont

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent)]
from chart import cartography, compass_card
from shots import shot_list
from v4.film import FPS, light_matrix
from v5.film import SKY_VERTEX
from v6.film import Film as WindowFilm, main
from v6.shots import pack
from v6.subtitles import EM, OpticalType, smooth


def focal_plane(pose,pixel,depth,em):
    right=pose.vp[0,:3]
    up=pose.vp[1,:3]
    focal=np.linalg.norm(up)
    return (pose.world_at(pixel,depth),right/np.linalg.norm(right),up/focal,
            pose.vp[3,:3],depth*em/focal)


class Lettering(OpticalType):
    def window_site(self,pose,row,group):
        if pose.segment==3:
            target=pose.project((-.18,.065,.12))
            pixel=.81*np.array([779.,607.])+.19*target
            return focal_plane(pose,pixel,.55,.135)
        return super().window_site(pose,row,group)

    def layer(self,vao,site,scale,alpha,role,t,skin,shift=(0.,0.,0.)):
        if self.segment==3 and role==1:
            alpha*=.32
            scale*=.77
        super().layer(vao,site,scale,alpha,role,t,skin,shift)

    def draw(self,t,pose):
        self.segment=pose.segment
        if pose.segment!=6:
            super().draw(t,pose)
            return
        heading,byline,start,end=self.labels[1]
        if not start<=t<end:return
        p=self.program;p['vp'].write(pack(pose.vp));p['offset']=tuple(pose.offset)
        self.atlas.use(3)
        site=focal_plane(pose,(975.,508.),.92,.100)
        a=smooth((t-start)/.40)*smooth((end-t)/.34)
        self.layer(heading,site,1.20,a,2,t,False)
        self.layer(byline,site,.53,.91*a,2,t,False,(0.,-site[4]*.98,0.))


class Film(WindowFilm):
    title='窗 · V6.2 帘影与星屑'
    comment=WindowFilm.comment+' V6.2 原创折页海图、行囊、罗盘与碎玻璃布景。主字幕为得意黑。'
    meter_bar=(.025,.016,.011,.122)
    meter_origin=(-1.0525,-.695)

    def make_lettering(self,ctx,rows,duration):
        face=HERE.parent/'v6.1'/'assets'/'smiley-sans'/'SmileySans-Oblique.otf'
        return Lettering(ctx,rows,duration,lyric_font=ImageFont.truetype(str(face),EM),
                         echo_bend=.20,lyric_slant=0.,stile_exceptions=(6,7,8))

    def shader(self,name):
        if name=='material.frag':
            previous=super().shader(name).replace('void main()', 'void previousSurface()',1)
            return previous+'\n'+(HERE/'room-light.glsl').read_text('utf-8')
        local=HERE/name
        if local.is_file():
            source=local.read_text('utf-8')
            if '#include "celestial.glsl"' in source:
                source=source.replace('#include "celestial.glsl"',(HERE.parent/'v6'/'celestial.glsl').read_text('utf-8'))
            return source
        return super().shader(name)

    def __init__(self,work,width=1920,height=1080):
        super().__init__(work,width,height)
        self.camera=shot_list()
        self.text.attach_camera(self.camera)
        # Keep transients while letting adjacent FFT bins share a little energy.
        levels=self.score.bands
        padded=np.pad(levels,((0,0),(1,1)),mode='edge')
        self.score.bands=.84*levels+.08*(padded[:,:-2]+padded[:,2:])
        self.insert_ranges=json.loads((work/'inserts.json').read_text('utf-8'))
        ctx=self.ctx
        mesh=ctx.buffer((work/'inserts.bin').read_bytes())
        layout=(mesh,'3f 3f 3f 2f 1f 3f 1f 1f','pos','normal','tint','uv','material','pivot','seed','edge')
        vertex=self.shader('insert.vert')
        self.desk=ctx.program(vertex_shader=vertex,fragment_shader=self.shader('desk.frag'))
        self.glass=ctx.program(vertex_shader=vertex,fragment_shader=self.shader('fragments.frag'))
        self.optical_depth=ctx.program(vertex_shader=vertex,fragment_shader='#version 330\nvoid main(){}')
        self.desk_vao,self.glass_vao,self.depth_vao=[ctx.vertex_array(p,[layout],skip_errors=True)
            for p in (self.desk,self.glass,self.optical_depth)]
        def print_texture(im):
            tex=ctx.texture(im.size,3,im.tobytes(),alignment=1)
            tex.build_mipmaps();tex.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
            tex.repeat_x=tex.repeat_y=False;tex.anisotropy=min(8.,ctx.max_anisotropy)
            return tex
        self.chart,self.card=print_texture(cartography()),print_texture(compass_card())
        self.body['surveyInk']=7
        self.chart.use(7)
        self.desk['chart'],self.desk['dial'],self.desk['depthMap'],self.desk['paper'],self.desk['behind']=7,8,9,2,0
        self.glass['sky'],self.glass['paper'],self.glass['behind']=6,2,0
        self.desk['size']=self.glass['size']=(width,height)
        lamp=light_matrix((-1.43,2.45,.23),(0.,0.,-.04),66.)
        self.desk['keyVP'].write(lamp)
        self.table_depth=ctx.depth_texture((2048,2048))
        self.table_depth.compare_func='<=';self.table_depth.repeat_x=self.table_depth.repeat_y=False
        self.table_depth.filter=(gl.LINEAR,gl.LINEAR)
        shadow_fb=ctx.framebuffer(depth_attachment=self.table_depth)
        shadow_fb.use();shadow_fb.clear(depth=1.)
        ctx.enable(gl.DEPTH_TEST);ctx.disable(gl.BLEND)
        self.optical_depth['vp'].write(lamp);self.optical_depth['offset']=(0.,0.);self.optical_depth['time']=0.
        self.draw_set(self.depth_vao,'desk')
        shadow_fb.release()
        self.focus_depth=ctx.depth_texture((width//2,height//2))
        self.focus_depth.compare_func='';self.focus_depth.repeat_x=self.focus_depth.repeat_y=False
        self.focus_depth.filter=(gl.NEAREST,gl.NEAREST)
        self.focus_fb=ctx.framebuffer(depth_attachment=self.focus_depth)
        self.focus=ctx.program(vertex_shader=SKY_VERTEX,fragment_shader=self.shader('focus.frag'))
        triangle=ctx.buffer(np.array([[-1,-1],[3,-1],[-1,3]],'f4').tobytes())
        self.focus_vao=ctx.vertex_array(self.focus,[(triangle,'2f','p')])
        self.focus['frameImage'],self.focus['geometryDepth'],self.focus['size']=0,10,(width,height)

    def draw_set(self,vao,name):
        first,count=self.insert_ranges[name]
        vao.render(first=first,vertices=count)

    def resolve_for_transmission(self):
        self.ctx.copy_framebuffer(self.resolved,self.ms)
        self.ms.use();self.scene_tex.use(0)

    def insert_meter(self,frame,pose,desk):
        direction=-1. if desk else 1.
        pixel=(779.,749.) if desk else (968.,839.)
        center,right,up,forward,scale=focal_plane(pose,pixel,.51,.66)
        start,y=self.meter_origin; spacing,width,_,_=self.meter_bar
        middle=start+15.5*spacing+width*.5
        transform=np.eye(4)
        transform[:3,:3]=np.stack((-direction*right,up,forward),axis=1)*scale
        local_center=np.array([-direction*middle,y+.027*middle*middle,direction*.17])
        transform[:3,3]=center-transform[:3,:3]@local_center
        self.bands.write(self.score.bands[frame].tobytes())
        self.meter['vp'].write(pack(pose.vp@transform))
        self.meter['offset'],self.meter['direction']=tuple(pose.offset),direction
        self.meter_vao.render(instances=32)

    def pull_focus(self,t,pose,desk):
        self.focus_fb.use();self.focus_fb.depth_mask=True;self.focus_fb.clear(depth=1.)
        self.optical_depth['vp'].write(pack(pose.vp))
        self.optical_depth['offset'],self.optical_depth['time']=tuple(pose.offset),t
        for group in (('desk','lenses') if desk else ('far','near')):
            self.draw_set(self.depth_vao,group)
        if desk:
            bag=np.array([-.61,.22,-.39]);map_center=np.array([-.12,.045,.082]);dial=np.array([.415,.084,-.118])
            leave=smooth((t-32.65)/2.1);arrive=smooth((t-37.54)/3.6)
            target=(bag*(1.-leave)+map_center*leave)*(1.-arrive)+dial*arrive
            distance=float(np.dot(target-pose.eye,pose.vp[3,:3]))
        else:
            distance=1.95+1.87*smooth((t-77.55)/4.15)
        self.resolve_for_transmission()
        self.ms.depth_mask=False;self.ctx.disable(gl.DEPTH_TEST)
        self.focus_depth.use(10)
        self.focus['focalDistance'],self.focus['table']=distance,float(desk)
        self.focus_vao.render()
        self.ctx.enable(gl.DEPTH_TEST)

    def draw(self,frame):
        t=frame/FPS
        if not (32.41<=t<42.53 or 75.86<=t<84.52):
            super().draw(frame)
            return
        pose=self.camera.sample(t)
        desk=pose.segment==3
        vp=pack(pose.vp); eye=tuple(pose.eye);offset=tuple(pose.offset)
        ctx=self.ctx
        self.ms.use();self.ms.depth_mask=True
        self.ms.clear(.11,.095,.15,1.,depth=1.)
        ctx.enable(gl.DEPTH_TEST);ctx.disable(gl.BLEND)
        self.star_map.use(6);self.paper.use(2)
        prog=self.desk if desk else self.glass
        prog['vp'].write(vp);prog['eye'],prog['offset'],prog['time']=eye,offset,t
        if desk:
            self.chart.use(7);self.card.use(8);self.table_depth.use(9)
            self.draw_set(self.desk_vao,'desk')
            self.resolve_for_transmission()
            self.draw_set(self.desk_vao,'lenses')
        else:
            self.ms.depth_mask=False
            self.sky['inverseVP'].write(pack(np.linalg.inv(pose.vp)))
            self.sky['eye'],self.sky['offset'],self.sky['clock']=eye,offset,t
            self.sky_vao.render()
            self.ms.depth_mask=True
            for group in ('far','near'):
                self.resolve_for_transmission()
                self.draw_set(self.glass_vao,group)
        self.pull_focus(t,pose,desk)
        self.ms.depth_mask=False
        ctx.enable(gl.BLEND)
        self.text.draw(t,pose)
        self.insert_meter(frame,pose,desk)
        ctx.disable(gl.BLEND|gl.DEPTH_TEST)
        self.ms.depth_mask=True
        ctx.copy_framebuffer(self.resolved,self.ms)
        self.glow_fb.use();self.scene_tex.use(0);self.bloom_vao.render()
        self.final.use();self.glow_tex.use(1)
        self.finish['clock'],self.finish['exposure']=t,1.
        self.finish_vao.render()


if __name__=='__main__':
    main(Film)
