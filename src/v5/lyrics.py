"""Singable LXGW type on perspective planes. The final ink passes the lens at phrase boundaries."""
from bisect import bisect_right
from dataclasses import dataclass
from pathlib import Path

import numpy as np


HERE=Path(__file__).resolve().parent
CENTER=np.array((960.,540.))
# Reading centre, phrase break, two optical sizes, exit side, dark ink, centre-pass glyph.
LAYOUT=[
    (456,516,4,83,111,'L',0,None),(460,540,2,122,79,'L',0,None),
    (1440,480,4,78,100,'R',0,None),(1410,545,2,89,81,'R',0,None),
    (1440,500,2,120,80,'R',0,None),(1435,546,2,115,81,'R',0,None),
    (1130,459,0,96,96,'R',1,None),(1102,470,4,77,92,'R',1,None),
    (1060,473,3,88,91,'C',1,'眼'),(424,512,0,90,90,'L',0,None),
    (435,540,0,101,101,'L',0,None),(417,535,5,73,105,'L',0,None),
    (933,485,4,87,108,'C',0,'光'),(620,518,2,120,79,'L',0,None),
    (1140,597,4,80,95,'R',0,None),(935,533,2,82,113,'C',0,'撞'),
    (968,540,-1,98,98,'C',0,'窗'),(663,585,0,93,93,'L',0,None),
    (970,526,5,83,115,'C',0,'乡'),(1432,508,0,95,95,'R',0,None),
    (1422,545,0,93,93,'R',0,None),(1400,529,3,77,89,'R',0,None),
    (934,482,4,88,109,'C',0,'光'),(666,539,2,117,78,'L',0,None),
    (488,535,4,82,102,'L',0,None),(790,456,2,79,98,'C',1,'望'),
    (455,498,4,85,104,'L',0,None),(642,534,3,81,118,'C',0,'方'),
]


def smooth(x):
    x=min(1.,max(0.,x))
    return x*x*(3.-2.*x)


@dataclass
class Cue:
    vao: object
    anchor: np.ndarray
    pivot: np.ndarray
    home: np.ndarray
    track: int
    start: float
    first: float
    launch: float
    end: float
    side: str
    dark: float


class Lyrics:
    def __init__(self,ctx,original,camera):
        self.atlas,self.metrics=original.atlas,original.glyph
        self.camera=camera
        self.program=ctx.program(vertex_shader=(HERE/'type.vert').read_text('utf-8'),
                                 fragment_shader=(HERE/'type.frag').read_text('utf-8'))
        self.program['atlas']=3
        alpha=np.frombuffer(self.atlas.read(alignment=1),np.uint8).reshape(2048,3072)
        self.ink={}
        for c,(x,y,w,h,*_) in self.metrics.items():
            tile=alpha[y:y+h,x:x+w]
            yy,xx=np.indices(tile.shape)
            mass=tile.sum()
            self.ink[c]=np.array(((xx*tile).sum(),(yy*tile).sum()))/max(1,mass)
        self.cues=[]
        self.vocals=[]
        rows=original.rows
        if len(rows)!=len(LAYOUT):raise ValueError('V5 needs a layout for every sung line')
        for i,(row,design) in enumerate(zip(rows,LAYOUT)):
            x,y,split,a,b,side,dark,hero=design
            words=row['words']
            first,last=words[0]['s'],words[-1]['e']
            next_first=rows[i+1]['words'][0]['s'] if i+1<len(rows) else original.duration
            end=min(last+.61,next_first-.065)
            if i==len(rows)-1:end=min(original.duration-.14,last+.64)
            lead=min(.43,(last-words[-1]['s'])*.32)
            launch=last-lead
            start=first-min(.105,max(0.,(first-(rows[i-1]['words'][-1]['e'] if i else 0))*.25))
            chunks=self.compose(row['text'],split,a,b)
            if ''.join(c for c,_,_,_ in chunks)!=''.join(w['c'] for w in words):
                raise ValueError(f"Typesetting changed row {i}")
            cue=self.make(ctx,chunks,words,(x,y),side,dark,hero,start,first,launch,end)
            self.cues.append(cue)
            self.vocals.append(cue)
        for text,sub,x,y,side,dark,start,stop,size,subsize in [
            ('窗','张卡斯 × 洛天依',488,500,'L',0,.015,2.08,203,43),
            ('词曲、编曲、调校、混音','张卡斯',1420,492,'R',1,79.18,84.29,37,86),
            ('演唱','洛天依',410,500,'L',0,85.22,89.40,44,90)]:
            letters=self.horizontal(text,size,-.18*size)+self.horizontal(sub,subsize,subsize*1.01)
            self.cues.append(self.make(ctx,letters,None,(x,y),side,dark,None,start,start+.18,stop-.50,stop))
        self.cues.sort(key=lambda c:c.start)
        self.starts=[c.start for c in self.cues]

    def horizontal(self,text,size,baseline):
        track=size*.065
        advances=[size*(.45 if c.isspace() else self.metrics[c][-1])+track for c in text]
        x=-(sum(advances)-track)*.5
        out=[]
        for c,advance in zip(text,advances):
            if not c.isspace():out.append((c,x,baseline,size))
            x+=advance
        return out

    def compose(self,text,split,a,b):
        if split==-1:
            chars=''.join(text.split())
            return [(c,-a*.5,(j-(len(chars)-1)/2)*a*1.015+a*.32,a) for j,c in enumerate(chars)]
        if not split:return self.horizontal(text,a,a*.33)
        cut=next(j+1 for j in range(len(text)) if len(''.join(text[:j+1].split()))==split)
        return self.horizontal(text[:cut].strip(),a,-b*.22)+self.horizontal(text[cut:].strip(),b,b*.97)

    def make(self,ctx,letters,words,anchor,side,dark,hero,start,first,launch,end):
        vertices=[];centres=[]
        for j,(ch,x,y,size) in enumerate(letters):
            gx,gy,w,h,left,top,_=self.metrics[ch]
            scale=size/176.
            x0=x+left*scale;y0=y+top*scale
            centres.append(np.array((x0,y0))+self.ink[ch]*scale)
            span=(words[j]['s'],words[j]['e']) if words else (-2.,-1.)
            for dx,dy in ((0,0),(0,1),(1,0),(1,0),(0,1),(1,1)):
                vertices.append((x0+dx*w*scale,y0+dy*h*scale,(gx+dx*w)/3072,(gy+dy*h)/2048,
                                 *span,dx))
        data=np.asarray(vertices,'f4')
        box=(data[:,:2].min(axis=0)+data[:,:2].max(axis=0))*.5
        data[:,:2]-=box
        pivot=(centres[next(i for i,v in enumerate(letters) if v[0]==hero)]-box) if hero else np.zeros(2)
        vao=ctx.vertex_array(self.program,[(ctx.buffer(data.tobytes()),'2f 2f 2f 1f','pos','st','span','across')])
        anchor=np.asarray(anchor,dtype=float)
        pose=self.camera.sample(first+.13)
        home=pose.world_at(anchor,2.85)
        return Cue(vao,anchor,pivot,home,pose.segment,start,first,launch,end,side,dark)

    @staticmethod
    def place(cue,t,pose):
        entered=smooth((t-cue.start)/.32)
        held=smooth((t-cue.start)/max(.35,cue.launch-cue.start))
        flight=min(1.,max(0.,(t-cue.launch)/(cue.end-cue.launch)))
        z=1.+.125*(1-held)+.17*(1-entered)-1.45*flight**2.15
        drift=np.zeros(2)
        if pose.segment==cue.track:
            raw=pose.project(cue.home)-cue.anchor
            drift=np.tanh(raw/[210.,150.])*[54.,25.]
        base=cue.anchor+cue.pivot+drift
        direction=-1 if cue.side=='L' else 1
        if cue.side=='C':
            base=base+(CENTER-base)*held
            yaw=.024*(1-held)
        else:
            base+=np.array((direction*221.,-24.))*flight**1.7
            yaw=direction*(.023+.23*flight**1.7)
        opacity=(.36+.64*entered)*(1.-.56*smooth((flight-.61)/.38))
        return base,z,yaw,flight,opacity

    def draw(self,t,pose,master):
        i=bisect_right(self.starts,t)-1
        if i<0:return
        cue=self.cues[i]
        if t>=cue.end:return
        base,z,yaw,flight,alpha=self.place(cue,t,pose)
        p=self.program
        p['centerPx'],p['pivot']=tuple(base),tuple(cue.pivot)
        p['plane']=(float(z),float(yaw),float(flight),float(alpha*master))
        p['clock'],p['darkInk']=t,float(cue.dark)
        self.atlas.use(3)
        cue.vao.render()
