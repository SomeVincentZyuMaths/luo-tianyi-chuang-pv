"""Render the clean casement and the LRO relief moon in the V6.5 edit."""
import importlib.util
from pathlib import Path
import sys

import numpy as np

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('window_v64',HERE.parent/'v6.4'/'film.py')
v64=importlib.util.module_from_spec(spec)
spec.loader.exec_module(v64)
sys.path.insert(0,str(HERE))
from cut import Cut
from fracture import mesh
from v5.camera import Camera
from moon import Moon,DIRECTION,HERO_RADIUS,WIDE_RADIUS

LUNAR=20
REVEAL=12.23
REVERSE=14.75

class MoonCut(Cut):
    def __init__(self,window):
        super().__init__(window)
        self.lunar=Camera([[
            (REVEAL,(-.32,-.37,-2.42),(.08,.285,.18),42.,(.0,.015)),
            (13.57,(-.23,-.33,-2.12),(.11,.30,.17),39.5,(.006,.018)),
            (REVERSE,(-.17,-.30,-1.96),(.12,.30,.22),37.,(.012,.020)),
        ]])
        self.starts=sorted(set(self.starts)|{REVEAL,REVERSE})

    def sample(self,t):
        if REVEAL<=t<REVERSE:
            pose=self.lunar.sample(t)
            pose.segment=LUNAR
            return pose
        return super().sample(t)

class Lettering(v64.Lettering):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        for cue in self.cues:
            if cue.row==2:
                if cue.group==0: cue.stop=REVERSE
                else: cue.start=REVERSE
        self.starts=[cue.start for cue in self.cues]

    def strip(self,text,words,role,split=False,vertical=False,spacing=.96):
        if text=='一片月光': split=False
        return super().strip(text,words,role,split,vertical,spacing)

    def cue_site(self,pose,cue):
        if pose.segment==LUNAR:
            return (np.array((-.45,.104,.31)),np.array((-1.,0.,0.)),np.array((0.,1.,0.)),
                    np.array((0.,0.,1.)),.145)
        return super().cue_site(pose,cue)

    def layer(self,vao,site,scale,alpha,role,t,skin,shift=(0.,0.,0.)):
        if self.segment==LUNAR and role==1:
            alpha*=.36
            scale*=.84
        super().layer(vao,site,scale,alpha,role,t,skin,shift)

class Film(v64.Film):
    title='窗 · V6.5 一片月光'
    comment=(v64.Film.comment+' V6.5 原创平面玻璃、望月分镜与月球地形建模。 '
             'Lunar maps: NASA Goddard Space Flight Center Scientific Visualization Studio, Ernie Wright. '
             'LROC: NASA/GSFC/Arizona State University. LOLA: NASA/GSFC. https://svs.gsfc.nasa.gov/4720/ ')
    edit=staticmethod(MoonCut)
    lettering_class=Lettering
    extra_picture_checks=(13.58,14.32,14.766667,16.05,27.80,71.65,79.80)

    @staticmethod
    def fracture_geometry():
        return mesh(height_at=lambda point:.002)

    def shader(self,name):
        if name in ('glass.frag','splinters.frag'):
            return (HERE/name).read_text('utf-8').replace('#include "corner.glsl"',(HERE/'corner.glsl').read_text('utf-8'))
        source=super().shader(name)
        if name=='material.frag':
            return source.replace('void main()','void windowMaterial()',1)+'\n'+(HERE/'room-moon.glsl').read_text('utf-8')
        if name=='horizon.frag':
            return source.replace('#version 330','#version 330\n'+(HERE/'lunar-sky.glsl').read_text('utf-8'),1)
        return source

    def __init__(self,work,width=1920,height=1080):
        super().__init__(work,width,height)
        self.luna=Moon(self.ctx)
        self.sky['lunarDirection']=tuple(DIRECTION)
        self.body['moonlightAxis']=tuple(DIRECTION)

    def set_sky(self,t):
        super().set_sky(t)
        self.body['insideMoon']=float(REVEAL<=t<REVERSE)

    def draw_window_sky(self,t,pose):
        close=pose.segment==LUNAR
        radius=HERO_RADIUS if close else WIDE_RADIUS
        self.sky['lunarShot'],self.sky['lunarRadius']=float(close),radius
        super().draw_window_sky(t,pose)
        self.luna.draw(pose,radius)

if __name__=='__main__':
    from publish import main
    main(Film)
