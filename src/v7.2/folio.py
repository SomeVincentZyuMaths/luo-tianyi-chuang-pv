"""The foreground score, sung text and its printed source credit."""
from bisect import bisect_right
from pathlib import Path
import math

import moderngl as gl
import numpy as np

from score_type import TypeAtlas
from v6.subtitles import ECHO, SPLITS, smooth


HERE = Path(__file__).resolve().parent
LEFT, RIGHT, CURSOR, SPEED = 315., 1754., 940., 203.
CYAN=(.70,.94,1.)
AMBER=(1.,.72,.43)
MINT=(.57,.96,.80)
ROSE=(1.,.69,.74)
LILAC=(.80,.76,1.)
WHITE=(.97,.985,1.)
QUIET=(.70,.77,.85)
SITE='www.midishow.com/midi/262236.html'
FOOT='主旋律扒谱　木又寸  ·  MidiShow 262236'
ORIGINAL='词曲、编曲、调校、混音　张卡斯　／　演唱　洛天依'
CREDIT='主旋律扒谱　木又寸'
HANDLE='哔哩哔哩 UID 456255451'
TRACKS=(('底鼓',697,AMBER),('军鼓',737,ROSE),('镲',777,CYAN),('贝斯',829,MINT),
        ('钢琴',884,AMBER),('吉他',925,ROSE),('其余伴奏',966,LILAC))
BRIDGE=(74.85,92.83)


def arch(x):
    u=(x-CURSOR)/840.
    return -16.*u*u+3.*u


def pitch_y(note):
    return 650.-(note-48.)*6.


def visible_alpha(x):
    return smooth((x-LEFT)/25.)*smooth((RIGHT-x)/25.)


QUAD_VERTEX='''#version 330
in vec2 corner; out vec2 uv;
void main(){uv=corner;gl_Position=vec4(2.*corner-1.,0.,1.);}'''
STROKE_VERTEX='''#version 330
in vec2 corner; in vec4 ends,ink; in vec2 brush;
out vec2 local; flat out float extent; flat out vec4 pigment; flat out vec2 tool;
void main(){
    vec2 axis=ends.zw-ends.xy; float len=length(axis);
    vec2 d=len>.001?axis/len:vec2(1.,0.), n=vec2(-d.y,d.x);
    float pad=brush.x+max(2.,brush.x*3.*brush.y);
    local=vec2(mix(-pad,len+pad,corner.x),mix(-pad,pad,corner.y));
    vec2 xy=ends.xy+d*local.x+n*local.y;
    gl_Position=vec4(xy/vec2(960.,-540.)+vec2(-1.,1.),0.,1.);
    extent=len; pigment=ink; tool=brush;
}'''
STROKE_FRAG='''#version 330
in vec2 local; flat in float extent; flat in vec4 pigment; flat in vec2 tool;
out vec4 color;
void main(){
    float d=length(vec2(max(max(-local.x,local.x-extent),0.),local.y));
    float edge=d-tool.x, core=1.-smoothstep(-.65,.65,edge);
    float glow=tool.y*.36*exp(-max(edge,0.)/max(1.,tool.x*.71));
    color=vec4(pigment.rgb,pigment.a*min(1.,core+glow));
}'''


class Folio:
    atlas_class=TypeAtlas
    paper_shader=HERE/'folio.frag'
    note_y=staticmethod(pitch_y)

    @staticmethod
    def note_opacity(x):
        return visible_alpha(x) if LEFT+12<x<RIGHT-12 else 0.

    def paper_source(self):
        return self.paper_shader.read_text('utf8')

    def __init__(self, film, arrangement, voice, rows):
        ctx=self.ctx=film.ctx
        self.width,self.height=film.width,film.height
        self.count=len(arrangement['bass'])
        self.notes,self.words=arrangement['notes'],arrangement['syllables']
        self.beat=float(arrangement['beat'])
        self.hits=[arrangement[key] for key in ('kick','snare','hats')]
        self.harmony=voice
        self.groups=[]
        for row,parts in zip(rows,SPLITS):
            first=0
            for group in parts.split('|'):
                words=row['words'][first:first+len(group)]
                self.groups.append((words[0]['s'],words[-1]['e'],group,words))
                first+=len(group)
        self.starts=[group[0] for group in self.groups]
        self.bg=ctx.texture((self.width,self.height),4,dtype='f1')
        self.bg.filter=(gl.LINEAR,gl.LINEAR)
        self.back=ctx.framebuffer([self.bg])
        self.quad=quad=ctx.buffer(np.float32([(0,0),(1,0),(0,1),(0,1),(1,0),(1,1)]).tobytes())
        self.paper=ctx.program(vertex_shader=QUAD_VERTEX,fragment_shader=self.paper_source())
        self.surface=ctx.vertex_array(self.paper,[(quad,'2f','corner')])
        self.paper['scenery'],self.paper['levels'],self.paper['colourBands']=0,6,7
        self.paper['frames'],self.paper['beat']=self.count,self.beat
        self.paper['cursor'],self.paper['speed']=CURSOR,SPEED
        instruments=[arrangement[name] for name in ('piano','guitar','residual')]
        rows_needed=(self.count+1023)//1024
        padding=rows_needed*1024-self.count
        level=np.column_stack((arrangement['bass'],instruments[0][:,0],instruments[1][:,0]))
        level=np.pad(level,((0,padding),(0,0)))
        self.level=ctx.texture((1024,rows_needed),4,level.astype('f4').tobytes(),dtype='f4')
        bands=np.stack([part[:,1:] for part in instruments],axis=-1)
        bands=np.pad(bands,((0,padding),(0,0),(0,0)))
        bands=np.ascontiguousarray(bands.reshape(rows_needed,1024,16,3).transpose(0,2,1,3),dtype='f2')
        self.bands=ctx.texture((1024,rows_needed*16),3,bands.tobytes(),dtype='f2',alignment=1)
        timbre=np.stack([arrangement[k][:,1:] for k in ('lead_timbre','harmony_timbre')],axis=-1)
        timbre=np.pad(timbre,((0,padding),(0,0),(0,0)))
        timbre=np.ascontiguousarray(timbre.reshape(rows_needed,1024,16,2).transpose(0,2,1,3),dtype='f2')
        self.timbre=ctx.texture((1024,rows_needed*16),2,timbre.tobytes(),dtype='f2',alignment=1)
        self.paper['vocalBands']=8
        self.strokes=ctx.program(vertex_shader=STROKE_VERTEX,fragment_shader=STROKE_FRAG)
        self.line_buffer=ctx.buffer(reserve=2048*10*4,dynamic=True)
        self.vao=ctx.vertex_array(self.strokes,[(quad,'2f','corner'),
                                  (self.line_buffer,'4f 4f 2f /i','ends','ink','brush')])
        chars=set(''.join(SPLITS).replace('|',''))
        echoes=set(''.join(ECHO.get(g,g[-2:]) for _,_,g,_ in self.groups))
        labels=[t[0] for t in TRACKS]+['主旋律','和声','器乐','窗　／　张卡斯 × 洛天依',FOOT,
                                        ORIGINAL,HANDLE,'粉丝二创 MV','主唱音色','和声音色']
        self.text=self.atlas_class(ctx,dict(hero=chars,echo=echoes|{'窗'},note=chars,label=labels,
                                            credit=[CREDIT,'窗','张卡斯　×　洛天依','器乐间奏'],
                                            mono=[SITE,'95 BPM','C3','C4','C5']),quad)
        self.lines=[]

    def stroke(self,x1,y1,x2,y2,radius,color,alpha,glow=.40):
        if alpha>.008:
            self.lines.append((x1,y1,x2,y2,*color,min(1.,alpha*self.fade),radius,glow))

    def curved(self,x1,x2,y,width,color,alpha,glow=.5):
        points=max(1,math.ceil((x2-x1)/96))
        for i in range(points):
            a=x1+(x2-x1)*i/points
            b=x1+(x2-x1)*(i+1)/points
            self.stroke(a,y+arch(a),b,y+arch(b),width,color,alpha,glow)

    def add(self,role,text,x,y,color,alpha=1.,**style):
        if alpha>.008:
            self.text.add(role,text,x,y,(*color,alpha*self.fade),**style)

    def melody(self,t,bridge,lead=1.,harmony=1.):
        x=lambda time:CURSOR+(time-t)*SPEED
        left=t+(LEFT-CURSOR)/SPEED
        right=t+(RIGHT-CURSOR)/SPEED
        a=self.notes[:,1].searchsorted(left)
        b=self.notes[:,0].searchsorted(right,side='right')
        for index in range(a,b):
            start,stop,pitch=map(float,self.notes[index])
            raw=x(start)
            lo=max(LEFT,raw)
            hi=min(RIGHT,x(stop)-3.7)
            if lo>=hi:
                continue
            y=self.note_y(pitch)
            entered=start<=t
            live=entered and t<stop
            alpha=(.80 if entered else .50)*(1.-bridge)*lead
            self.curved(lo,hi,y,3.4,CYAN,alpha,.67)
            if live:
                self.curved(lo,min(hi,CURSOR),y,4.3,WHITE,.96*lead,1.)
                self.stroke(CURSOR,y,CURSOR,y,7.,WHITE,.98*lead,1.)
            word=str(self.words[index])
            if word:
                self.add('note',word,raw+8,y+arch(raw)-22.,WHITE if live else CYAN,
                         (.99 if live else .78 if entered else .51)*self.note_opacity(raw)*(1.-bridge)*lead,
                         scale=.86,glow=.31)
        # The measured harmony follows its own pitches, including bends and rests.
        first=max(0,math.ceil(left*60/4)*4)
        for i in range(first,min(len(self.harmony)-4,math.ceil(right*60)),4):
            p,amp=self.harmony[i]
            q,other=self.harmony[i+4]
            if min(amp,other)<=0 or abs(p-q)>5 or self.harmony[i+2,1]<=0:
                continue
            u,v=x(i/60),x((i+4)/60)
            if not (LEFT<=u and v<=RIGHT):
                continue
            yy,zz=self.note_y(float(p))+7.,self.note_y(float(q))+7.
            alpha=(.32+.60*min(float(amp),float(other)))*(.68+.32*(u<CURSOR))
            self.stroke(u,yy+arch(u),v,zz+arch(v),2.15,AMBER,alpha*(1.-bridge)*harmony,.72)

    def drum_row(self,lane,bridge):
        return TRACKS[lane][1]+(0.,19.,38.)[lane]*bridge, 1., 1.

    def drums(self,t,bridge,solo):
        left=t+(LEFT-CURSOR)/SPEED
        right=t+(RIGHT-CURSOR)/SPEED
        for lane,events in enumerate(self.hits):
            a,b=np.searchsorted(events[:,0],(left,right))
            color=TRACKS[lane][2]
            base,scale,opacity=self.drum_row(lane,bridge)
            if opacity<=.008:
                continue
            for time,power in events[a:b]:
                x=CURSOR+(float(time)-t)*SPEED
                y=base+arch(x)
                hit=max(0.,1.-abs((x-CURSOR)/23.))
                alpha=(.46+.49*float(power)+.16*hit)*(.77+.23*(x<CURSOR))*visible_alpha(x)*(1.-solo)*opacity
                r=(3.2+float(power)*5.3+hit*2.8+bridge*1.6)*scale
                if lane==0:
                    self.stroke(x,y,x,y,r,color,alpha,.83)
                    if hit>.14:
                        self.stroke(x,y,x,y,r*.50,WHITE,hit,.6)
                elif lane==1:
                    self.stroke(x-r,y,x,y-r,1.7,color,alpha,.52)
                    self.stroke(x,y-r,x+r,y,1.7,color,alpha,.52)
                    self.stroke(x+r,y,x,y+r,1.7,color,alpha,.52)
                    self.stroke(x,y+r,x-r,y,1.7,color,alpha,.52)
                else:
                    self.stroke(x-.52*r,y+.68*r,x+.52*r,y-.68*r,1.65,color,alpha,.65)

    def lyric(self,t):
        i=bisect_right(self.starts,t+.10)-1
        if i<0:
            return
        start,stop,group,words=self.groups[i]
        next_start=self.starts[i+1] if i+1<len(self.starts) else stop+1.1
        end=min(stop+.49,next_start-.075)
        a=smooth((t-start+.10)/.13)*smooth((end-t)/.20)
        if a<=0:
            return
        progress=smooth((t-start+.10)/max(.3,end-start+.10))
        drift=(progress-.5)*19.
        pair=ECHO.get(group,group[-2:])
        for side,char in enumerate((pair[0],pair[-1])):
            x=(349. if side==0 else 1571.)+(1. if side else -1.)*drift*.65
            self.add('echo',char,x,254.+(1 if side else -1)*drift*.38,
                     (.61,.80,.95) if side==0 else (.77,.74,.98),a*.61,glow=1.25)
        spacing=130. if len(group)<=5 else 114.
        for j,w in enumerate(words):
            x=960.+(j-(len(words)-1)/2)*spacing+drift
            y=254.-3.*((x-960.)/208.)**2+drift*.24
            q=(t-w['s'])/max(.05,w['e']-w['s'])
            self.add('hero',w['c'],x,y,WHITE,a,progress=min(1.22,max(-.16,.12+.78*q)),glow=1.24)

    def titles(self,t,bridge):
        if t<2.12:
            a=smooth((2.13-t)/.23)
            self.add('credit','窗',960.,225.,WHITE,a,scale=1.72,glow=1.)
            self.add('label',ORIGINAL,960.,345.,CYAN,a,scale=1.03)
        elif 77.4<t<87.0:
            a=smooth((t-77.4)/.40)*smooth((87.-t)/.40)
            self.add('credit',CREDIT,960.,219.,WHITE,a,glow=.90)
            self.add('mono',SITE,960.,300.,CYAN,a,scale=1.07,glow=.55)
            self.add('label',HANDLE,960.,348.,QUIET,a,scale=.87)
        elif 74.9<t<93.0:
            a=bridge*(smooth((77.45-t)/.40) if t<78 else smooth((t-86.95)/.40))
            self.add('credit','器乐间奏',960.,244.,WHITE,a,glow=.82)
        if t>146.20:
            a=smooth((t-146.2)/.48)
            self.add('credit','张卡斯　×　洛天依',960.,209.,WHITE,a,scale=.82)
            self.add('label','粉丝二创 MV',960.,294.,CYAN,a)

    def spectrum(self,film,t,bridge):
        if 2.12<t<146.25 and bridge<1.:
            spectrum=film.score.bands[min(round(t*60),self.count-1)]
            for j,energy in enumerate(spectrum):
                x=960.+(j-15.5)*15.
                base=381.-8.*((j-15.5)/15.5)**2
                extent=3.+23.*min(1.,float(energy))**.72
                self.stroke(x,base-extent,x,base,4.1,CYAN,.78*(1.-bridge),.56)

    def draw(self,film,t):
        ctx=self.ctx
        self.fade=smooth(t/.44)*smooth((film.score.duration-t)/.86)
        bridge=smooth((t-BRIDGE[0])/.85)*smooth((BRIDGE[1]-t)/.88)
        solo=max(1.-smooth((t-17.9)/2.2),smooth((t-137.)/1.8)*smooth((146.6-t)/1.25))
        ctx.copy_framebuffer(self.back,film.final)
        film.final.use()
        ctx.disable(gl.DEPTH_TEST|gl.BLEND)
        self.bg.use(0)
        self.level.use(6)
        self.bands.use(7)
        self.timbre.use(8)
        self.paper['clock'],self.paper['fade'],self.paper['interlude']=t,self.fade,bridge
        self.paper['solo']=solo
        self.surface.render()
        ctx.enable(gl.BLEND)
        ctx.blend_func=(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA)
        self.melody(t,bridge)
        self.drums(t,bridge,solo)
        self.spectrum(film,t,bridge)
        labelx=150.
        leftink=155.
        for idx,(label,y,col) in enumerate(TRACKS):
            actual=y+arch(LEFT)+(0.,19.,38.,80.,0.,0.,0.)[idx]*bridge
            a=(1.-solo)*(1.-bridge if idx>=4 else 1.)
            self.stroke(leftink-25.,actual,leftink-14.,actual,2.,col,.87*a)
            self.add('label',label,labelx,actual,col,.94*a,scale=.89,align='left')
        for label,y,col in [('主唱音色',749.,CYAN),('和声音色',865.,AMBER)]:
            self.add('label',label,labelx,y+arch(LEFT),col,solo*.96,scale=1.,align='left')
        if bridge<1.:
            for name,y,col in [('主旋律',477.,CYAN),('和声',527.,AMBER)]:
                self.stroke(leftink-25.,y,leftink-14.,y,2.35,col,1.-bridge)
                self.add('label',name,labelx,y,col,.97*(1.-bridge),scale=1.08,align='left')
            for k,n in [('C3',48),('C4',60),('C5',72)]:
                self.add('mono',k,1793.,pitch_y(n)+arch(RIGHT),QUIET,.64*(1.-bridge),scale=.56)
        if bridge>0.:
            for label,y,col in [('钢琴',496.,AMBER),('吉他',555.,ROSE),('其余伴奏',614.,LILAC)]:
                self.add('label',label,labelx,y+arch(LEFT),col,.98*bridge,scale=1.,align='left')
        self.stroke(CURSOR-5,423.,CURSOR,428.,1.6,WHITE,.75)
        self.stroke(CURSOR,428.,CURSOR+5,423.,1.6,WHITE,.75)
        if self.lines:
            values=np.asarray(self.lines,'f4')
            self.line_buffer.write(values.tobytes())
            self.vao.render(instances=len(values))
            self.lines.clear()
        self.lyric(t)
        self.titles(t,bridge)
        self.add('label','窗　／　张卡斯 × 洛天依',132.,89.,WHITE,.84,scale=.92,align='left')
        self.add('mono','95 BPM',1737.,89.,WHITE,.84,scale=.86)
        self.add('label',FOOT,132.,1011.,QUIET,.90,scale=.82,align='left')
        self.text.draw()
        ctx.disable(gl.BLEND)
