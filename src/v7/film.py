"""V7: a brass sight ring, a volume beyond the casement and two measured vocal contours."""
from importlib.util import module_from_spec,spec_from_file_location
import hashlib
from pathlib import Path
import sys

import moderngl as gl
import numpy as np

HERE=Path(__file__).resolve().parent
spec=spec_from_file_location('window_v65',HERE.parent/'v6.5'/'film.py')
v65=module_from_spec(spec)
spec.loader.exec_module(v65)
sys.path.insert(0,str(HERE))
from field import StarField
from dial import face
from v5.camera import Camera,pack
from v4.film import AUDIO,FPS
from v6.subtitles import smooth

SIGHT=21
DEEP=22
START,END=42.53,55.18
FLY_IN,FLY_OUT=115.82,120.78


class Cut(v65.MoonCut):
    def __init__(self,window):
        super().__init__(window)
        self.sight=Camera([[
            (START,(-.66,-.650,-1.455),(-.643,-.730,-.190),43.,(.004,.008)),
            (43.32,(-.675,-.632,-1.317),(-.65,-.679,-.146),42.8,(.002,.006)),
            (44.68,(-.677,-.494,-1.095),(-.612,-.380,.12),43.6,(-.006,.006)),
            (46.55,(-.633,-.302,-.990),(-.579,.070,.55),47.2,(-.012,.010)),
            (49.80,(-.479,-.102,-.853),(-.643,.355,1.40),49.,(-.008,.015)),
            (52.37,(-.314,.005,-.688),(-.675,.426,1.68),47.,(.0,.010)),
            (END,(-.226,.106,-.496),(-.796,.584,1.86),48.,(.012,.009))
        ]])
        self.deep=Camera([[
            (FLY_IN,(-.25,.46,3.64),(-1.67,2.39,10.43),56.,(.010,.016)),
            (117.08,(-.77,1.03,6.02),(-2.28,2.97,13.88),54.,(.013,.007)),
            (118.47,(-1.33,1.88,9.13),(-3.28,3.85,17.90),52.2,(.008,.001)),
            (119.53,(-1.91,2.64,12.86),(-4.47,5.12,22.61),52.5,(-.003,.006)),
            (FLY_OUT,(-3.08,3.54,18.87),(-6.05,6.68,30.01),51.,(-.008,.012))
        ]])
        self.starts=sorted(set(self.starts)|{START,END,FLY_IN,FLY_OUT})

    def sample(self,t):
        if START<=t<END:
            pose=self.sight.sample(t)
            pose.segment=SIGHT
            return pose
        if FLY_IN<=t<FLY_OUT:
            pose=self.deep.sample(t)
            pose.segment=DEEP
            return pose
        return super().sample(t)


class Lettering(v65.Lettering):
    def cue_site(self,pose,cue):
        if pose.segment==SIGHT:
            progress=smooth((self.time-START)/5.2)
            x=570.+85.*progress
            y=493.+45.*progress
            depth=(.27-pose.eye[2])/pose.vp[3,2]
            return v65.v64.v63.previous.focal_plane(pose,(x,y),depth,.123)
        if pose.segment==DEEP:
            progress=smooth((self.time-FLY_IN)/(FLY_OUT-FLY_IN))
            return v65.v64.v63.previous.focal_plane(pose,(688.+82.*progress,565.-46.*progress),5.2,.144)
        return super().cue_site(pose,cue)

    def layer(self,vao,site,scale,alpha,role,t,skin,shift=(0.,0.,0.)):
        if role==1:
            alpha*=.27+.46*getattr(self,'harmony_power',0.)
            if self.segment==SIGHT: alpha*=.42
        super().layer(vao,site,scale,alpha,role,t,skin,shift)


class Film(v65.Film):
    title='窗 · V7 星轨与和声'
    comment=v65.Film.comment+' V7. Measured lead and backing pitches, HTDemucs / UVR / Basic Pitch. Original brass sight ring and volumetric star field.'
    edit=staticmethod(Cut)
    lettering_class=Lettering
    extra_picture_checks=v65.Film.extra_picture_checks+(39.60,42.50,42.55,43.67,46.80,62.2,118.35,138.50)

    def shader(self,name):
        source=super().shader(name)
        if name=='material.frag':
            return source.replace('void main()','void inheritedWindow()',1)+'\n'+(HERE/'material.glsl').read_text('utf-8')
        if name=='desk.frag':
            source=source.replace('void main()','uniform vec4 deskMusic;\nvoid main()',1)
            return source.replace('color=vec4(lit,1.);',
                'if(kind==3) lit+=vec3(.097,.075,.048)*deskMusic.w*pow(1.-abs(dot(n,v)),1.3);\n    color=vec4(lit,1.);')
        if name=='lamps.frag':
            return source.replace('void main()', 'uniform vec2 lampMusic;\nvoid main()',1).replace(
                'power*max(0.,glow)','power*(.94+.18*lampMusic.x+.26*lampMusic.y)*max(0.,glow)')
        if name=='horizon.frag':
            source=source.replace('#version 330','#version 330\nuniform sampler2D cloudImage;\nuniform float defocus,brassShot;',1)
            source=source.replace('vec3 photo=texture(fieldPlate,sampleUV).rgb;',
                'vec3 photo=texture(fieldPlate,sampleUV,defocus*1.48).rgb;')
            return source.replace('c=lunarSky(c,ray);','''
                vec4 cloudResult=texture(cloudImage,gl_FragCoord.xy/size);
                float skySide=smoothstep(-.02,.67,ray.z);
                vec3 farColor=c*mix(vec3(1.),vec3(.74,.77,.83)-.13*brassShot,skySide);
                c=lunarSky(farColor*cloudResult.a+cloudResult.rgb,ray);''')
        return source

    def __init__(self,work,width=1920,height=1080):
        super().__init__(work,width,height)
        with np.load(HERE/'data'/'music.npz') as score:
            if str(score['audio_sha256'])!=hashlib.sha256(AUDIO.read_bytes()).hexdigest() or int(score['fps'])!=FPS:
                raise ValueError('V7 音乐数据与当前音源或帧率不匹配')
            self.accents=np.column_stack([score[k] for k in ('bass','kick','metal','pluck')])
            voices=np.column_stack([score[k] for k in ('lead','lead_power','backing','backing_power')])
        if len(voices)!=self.score.count or self.accents.shape!=(len(voices),4):
            raise ValueError('V7 音乐数据长度与正片不匹配')
        self.singers=np.zeros_like(voices)
        # A note's star holds position while its light dies away between syllables.
        for column in (0,2):
            last=0.
            level=0.
            for i,(note,power) in enumerate(voices[:,column:column+2]):
                if power>0:
                    last+=.30*(np.clip((note-65.)/12.,-1.6,1.6)-last)
                level+= (.34 if power>level else .19)*(power-level)
                self.singers[i,column:column+2]=(last,level)
            # Connect brief consonants within one note only in the drawn trail.
            gaps=np.flatnonzero(np.diff(np.r_[False,voices[:,column+1]==0,False])).reshape(-1,2)
            for a,b in gaps:
                if a==0 or b==len(voices) or b-a>5 or abs(voices[a-1,column]-voices[b,column])>2.4:
                    continue
                for k in (column,column+1):
                    voices[a:b,k]=np.linspace(voices[a-1,k],voices[b,k],b-a+2)[1:-1]
                voices[a:b,column+1]*=.80
        h=(len(voices)+1023)//1024
        payload=np.pad(voices,((0,h*1024-len(voices)),(0,0)))
        self.notes=self.ctx.texture((1024,h),4,payload.astype('f4').tobytes(),dtype='f4')
        self.lines=p=self.ctx.program(vertex_shader=(HERE/'voice.vert').read_text('utf-8'),
                                       fragment_shader=(HERE/'voice.frag').read_text('utf-8'))
        quad=self.ctx.buffer(np.array([[-1,-1],[1,-1],[-1,1],[-1,1],[1,-1],[1,1]],'f4').tobytes())
        self.line_vao=self.ctx.vertex_array(p,[(quad,'2f','corner')])
        p['scoreImage'],p['size']=21,(width,height)
        self.field=StarField(self.ctx,width,height,work)
        self.sky['cloudImage']=20
        ink=face()
        self.ink=self.ctx.texture(ink.size,1,ink.tobytes(),alignment=1)
        self.ink.build_mipmaps()
        self.ink.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
        self.ink.anisotropy=min(8.,self.ctx.max_anisotropy)
        self.ink.repeat_x=self.ink.repeat_y=False
        self.body['sightInk']=23

    def set_sky(self,t):
        super().set_sky(t)
        i=min(round(t*FPS),self.score.count-1)
        self.music=tuple(map(float,self.accents[i]))
        self.voice_stars=tuple(map(float,self.singers[i]))
        self.text.harmony_power=self.voice_stars[3]
        self.ink.use(23)
        self.desk['deskMusic']=self.body['musicLight']=self.music
        self.lamps['lampMusic']=(self.music[0],self.music[3])
        self.body['brassShot']=float(START<=t<END)

    def moon_radius(self,pose):
        return v65.HERO_RADIUS if pose.segment==v65.LUNAR else v65.WIDE_RADIUS

    def draw_window_sky(self,t,pose):
        close=pose.segment==v65.LUNAR
        radius=self.moon_radius(pose)
        rack=(1.-smooth((t-43.12)/2.20))*float(pose.segment==SIGHT)
        self.field.prepare(pose,self.music)
        self.ms.use()
        self.ms.depth_mask=False
        self.ctx.enable(gl.DEPTH_TEST)
        self.sky['lunarShot'],self.sky['lunarRadius']=float(close),radius
        self.sky['defocus'],self.sky['brassShot']=rack*1.9,float(pose.segment==SIGHT)
        v65.v64.Film.draw_window_sky(self,t,pose)
        self.field.lights(pose,self.music,self.voice_stars,rack*2.8)
        self.luna.draw(pose,radius)

    def window_meter(self,frame,pose):
        super().window_meter(frame,pose)
        p=self.lines
        p['vp'].write(pack(pose.vp))
        p['frame'],p['offset']=frame,tuple(pose.offset)
        self.notes.use(21)
        for site,opacity in self.text.meter_sites(pose):
            p['anchor'],p['axisR'],p['axisU'],p['axisF']=map(tuple,(site.anchor,site.right,site.up,site.forward))
            p['origin'],p['unit'],p['span']=(site.x,site.y),site.em,site.span*1.09
            p['warm'],p['opacity']=float(site.skin),opacity
            self.line_vao.render(instances=144)


if __name__=='__main__':
    from publish import main
    main(Film)
