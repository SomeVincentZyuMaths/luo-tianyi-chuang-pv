"""Depth-tested type on bowed optical surfaces, timed from individual vocal onsets."""
from bisect import bisect_right
from dataclasses import dataclass
from pathlib import Path

import moderngl as gl
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from v6.shots import pack


HERE=Path(__file__).resolve().parent
EM=148
CELL=198
SPLITS=[
    '漫天星光|荡漾回响','远方|召唤我|去流浪','一片月光|透亮的窗','指向|未曾谋面|之乡',
    '永远到底|有多遥远','明天究竟|有多明艳','这世界太多','不愿困进|文字的碎片','哦好想|亲自看一眼',
    '扛起这行囊','靠近那扇窗','眼前的一切|都被照亮','漫天星光|荡漾回响','远方|催促我|去流浪',
    '越靠向窗|世界越宽广','直到|撞在|玻璃上','打开|那扇窗','合上|身后门','我早就无法|回到故乡',
    '一路的彷徨','一路撒的谎','汇聚成|前路的方向','漫天星光|荡漾回响','前方|路途依然|茫茫',
    '迈过遗忘|踏过以往','朝向|更远处|眺望','漫天星光|闪亮苍茫','指引我|回到远方',
]
ECHO={'召唤我':'召唤','催促我':'催促','永远到底':'永远','明天究竟':'明天','文字的碎片':'碎片',
      '亲自看一眼':'亲眼','靠近那扇窗':'靠近','眼前的一切':'眼前','越靠向窗':'向窗','玻璃上':'玻璃',
      '那扇窗':'扇窗','身后门':'身后','一路撒的谎':'一路','汇聚成':'汇聚','路途依然':'路途',
      '更远处':'更远','指引我':'指引'}
LABELS=[('窗','张卡斯  ×  洛天依',.10,2.12),('张卡斯','词曲  编曲  调校  混音',78.55,84.32),
        ('洛天依','演唱',85.16,91.05)]


def smooth(x):
    x=min(1.,max(0.,x))
    return x*x*(3.-2.*x)


@dataclass
class Cue:
    row: int
    group: int
    text: str
    first: float
    last: float
    main: object
    echo: object
    start: float=0.
    stop: float=0.
    site: object=None


class OpticalType:
    def __init__(self,ctx,rows,duration,*,lyric_font=None,echo_bend=1.,lyric_slant=.052,stile_exceptions=()):
        self.ctx,self.rows,self.duration=ctx,rows,duration
        self.program=ctx.program(vertex_shader=(HERE/'type.vert').read_text('utf-8'),
                                 fragment_shader=(HERE/'type.frag').read_text('utf-8'))
        self.program['atlas']=3
        self.program['echoBend'],self.program['lyricSlant']=echo_bend,lyric_slant
        if len(rows)!=len(SPLITS): raise ValueError('Missing a lyric line')
        chars=set(''.join(SPLITS))-{'|'}
        label_chars=set(''.join(a+b for a,b,_,_ in LABELS))
        echo_chars=set(''.join(ECHO.get(g,g[-2:]) for row in SPLITS for g in row.split('|')))
        self.atlas,self.tiles=self.make_atlas(chars,echo_chars,label_chars,lyric_font)
        main_role='lead' if lyric_font is not None else 'sans'
        self.cues=[]
        for i,(row,parts) in enumerate(zip(rows,SPLITS)):
            words=row['words']
            if parts.replace('|','')!=''.join(w['c'] for w in words):
                raise ValueError(f'V6 typography differs from the vocal in line {i+1}')
            k=0
            for j,group in enumerate(parts.split('|')):
                span=words[k:k+len(group)];k+=len(group)
                across_stile=i not in (15,17,18,22,23,25) and i not in stile_exceptions
                main=self.strip(group,span,main_role,split=across_stile,vertical=(i==16 and j==1))
                echoes=ECHO.get(group,group[-2:])
                echo=self.strip(echoes,None,'serif',split=True,spacing=1.46)
                self.cues.append(Cue(i,j,group,span[0]['s'],span[-1]['e'],main,echo))
        for i,cue in enumerate(self.cues):
            prev=self.cues[i-1].last if i else 2.0
            nxt=self.cues[i+1].first if i+1<len(self.cues) else duration
            cue.start=max(cue.first-.18,(prev+cue.first)*.5-.075)
            cue.stop=min(cue.last+.52,(nxt+cue.last)*.5+.075,duration-.06)
        self.starts=[c.start for c in self.cues]
        self.labels=[(self.strip(a,None,'sans'),self.strip(b,None,'sans'),start,end)
                     for a,b,start,end in LABELS]

    def make_atlas(self,chars,echo_chars,label_chars,lyric_font):
        face=HERE/'assets'/'zcool-qingke'/'ZCOOLQingKeHuangYou-Regular.ttf'
        fonts={'sans':ImageFont.truetype(str(face),EM),
               'serif':ImageFont.truetype('C:/Windows/Fonts/NotoSerifSC-VF.ttf',EM)}
        fonts['serif'].set_variation_by_axes([815])
        glyphs={'sans':label_chars,'serif':echo_chars}
        if lyric_font is None:
            glyphs['sans']=label_chars|chars
        else:
            fonts['lead']=lyric_font
            glyphs['lead']=chars
        entries=[(role,c) for role,letters in glyphs.items() for c in sorted(letters) if not c.isspace()]
        cols=20; count=(len(entries)+cols-1)//cols
        mask=Image.new('L',(cols*CELL,count*CELL))
        pen=ImageDraw.Draw(mask);tiles={}
        for i,(role,c) in enumerate(entries):
            x=i%cols*CELL;y=i//cols*CELL
            pen.text((x+CELL/2,y+CELL/2+EM*.353),c,anchor='ms',font=fonts[role],fill=255)
            tiles[role,c]=(x/mask.width,y/mask.height,CELL/mask.width,CELL/mask.height)
        channels=np.stack([np.asarray(mask.filter(ImageFilter.GaussianBlur(r))) for r in (1.1,5.5,10.5)],axis=2)
        atlas=self.ctx.texture(mask.size,3,channels.tobytes(),alignment=1)
        atlas.build_mipmaps();atlas.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
        atlas.repeat_x=atlas.repeat_y=False
        return atlas,tiles

    def strip(self,text,words,role,split=False,vertical=False,spacing=.96):
        vertices=[]
        centers=[]
        positions=np.cumsum([0.]+[.36 if c.isspace() else spacing for c in text])
        for j,c in enumerate(text):
            if c.isspace():continue
            if vertical:
                x,y=0.,(len(text)*.5-j-.5)*1.06
            elif split:
                mid=len(text)//2
                x=(j-mid+.5)*spacing+(-.28 if j<mid else .28);y=0.
            else:
                x=positions[j]+spacing*.5-positions[-1]*.5;y=0.
            centers.append((x,y))
            u,v,w,h=self.tiles[role,c]
            first,last=(words[j]['s'],words[j]['e']) if words else (-2.,-1.)
            # Tessellation bends the ink itself along the same cylinder as its baseline.
            for k in range(8):
                for ix,iy in ((k,0),(k,1),(k+1,0),(k+1,0),(k,1),(k+1,1)):
                    a=ix/8;b=iy
                    vertices.append((x+(a-.5)*CELL/EM,y+(.5-b)*CELL/EM,u+a*w,v+b*h,
                                     first,last,(a-.13)/.74))
        buf=self.ctx.buffer(np.asarray(vertices,'f4').tobytes())
        vao=self.ctx.vertex_array(self.program,[(buf,'2f 2f 3f','local','coord','timing')])
        xs,ys=zip(*centers)
        vao.extra=(min(xs),max(xs),min(ys))
        return vao

    def attach_camera(self,camera):
        self.camera=camera
        for cue in self.cues:
            if cue.row not in (17,18,22,23):continue
            pose=camera.sample((cue.first+cue.last)*.5)
            axis=pose.vp[0,:3];axis=axis/np.linalg.norm(axis)
            up=pose.vp[1,:3];up=up/np.linalg.norm(up)
            forward=pose.vp[3,:3]
            depth=6.4 if cue.row in (17,18) else 9.0
            anchor=pose.world_at((960.,525.),depth)
            size=depth/np.linalg.norm(pose.vp[1,:3])*.157
            cue.site=(anchor,axis,up,forward,size)

    def window_site(self,pose,row,group):
        direction=1 if pose.segment in (0,1,4,5,7,11) else -1
        z=(.38 if direction>0 else -.45)
        if row==25:z=-1.80
        y=.11 if direction>0 else .065
        # Compensate part of the parallax of the centre stile, retaining the depth cue.
        eye=pose.eye
        x=(.006-eye[0])*z/(-eye[2])*.79 if abs(eye[2])>.22 else 0.
        x=float(np.clip(x,-.26,.32))
        if row==15:x,y,z=(.315,.165,.57) if group==0 else (.35,.18,.63)
        if row==16 and group==1:x,y,z=.48,.16,.43
        if row==25:x,y=-.11,-.19
        distance=max(.58,abs(z-eye[2]))
        cot=np.linalg.norm(pose.vp[1,:3])
        size=np.clip(distance/cot*.150,.123,.246)
        if row==19:
            # The near edge of the already-open sash crosses the last character on this reverse angle.
            x-=.035
            size*=.93
        return (np.array((x,y,z)),np.array((-direction,0.,0.)),np.array((0.,1.,0.)),
                np.array((0.,0.,direction)),size)

    def layer(self,vao,site,scale,alpha,role,t,skin,shift=(0.,0.,0.)):
        anchor,right,up,forward,unit=site
        p=self.program
        p['anchor']=tuple(anchor+right*shift[0]+up*shift[1]+forward*shift[2])
        p['axisR'],p['axisU'],p['axisF']=tuple(right),tuple(up),tuple(forward)
        p['letterSize'],p['alpha'],p['role']=float(unit*scale),float(alpha),float(role)
        p['warm'],p['clock']=float(skin),t
        vao.render()

    def cue_site(self,pose,cue):
        return cue.site or self.window_site(pose,cue.row,cue.group)

    def draw(self,t,pose):
        p=self.program;p['vp'].write(pack(pose.vp));p['offset']=tuple(pose.offset)
        self.atlas.use(3)
        i=bisect_right(self.starts,t)-1
        for cue in self.cues[max(0,i-1):i+1]:
            if not cue.start<=t<cue.stop:continue
            enter=smooth((t-cue.start)/max(.075,min(.17,cue.first-cue.start+.025)))
            leave=smooth((cue.stop-t)/max(.10,min(.24,cue.stop-cue.last+.06)))
            alpha=enter*leave
            site=self.cue_site(pose,cue)
            skin=site[3][2]<0
            # A wider second text exposure sits behind the main inscription.
            can_echo=(cue.row not in (15,16,25) or (cue.row==15 and cue.group==0))
            if can_echo:
                side=-1 if (cue.row+cue.group)%2 else 1
                drift=side*(.10*(1-enter)-.13*(1-leave))*site[4]
                self.layer(cue.echo,site,3.58,alpha*.84,1,t,skin,(drift,site[4]*.44,site[4]*1.52))
            self.layer(cue.main,site,1.,alpha,0,t,skin,(0.,-.020+site[4]*.13*(1-enter),0.))
        for j,(heading,byline,start,end) in enumerate(self.labels):
            if not start<=t<end:continue
            a=smooth((t-start)/.34)*smooth((end-t)/.28)
            site=self.window_site(pose,-1,0)
            # Keep the title entirely inside one pane. Signed local x reads in either direction.
            sign=1 if j==1 else -1
            unit=site[4];shift=sign*(.58 if j==0 else .54)
            self.layer(heading,site,2.00 if j==0 else 1.08,a,2,t,site[3][2]<0,(shift,.03,0.))
            self.layer(byline,site,.48,a*.95,2,t,site[3][2]<0,(shift,-1.13*unit,0.))
