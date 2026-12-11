"""Screen-space LXGW WenKai typography on the original vocal timing."""
import bisect
from pathlib import Path

import moderngl as gl
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


def ease(x):
    x=max(0.,min(1.,x))
    return x*x*(3.-2.*x)


FONT = Path('C:/Windows/Fonts/LXGWWenKaiMono-Medium.ttf')
SPLITS = [4,2,4,2,2,2,0,4,1,0,0,5,4,2,4,2,0,0,3,0,0,3,4,2,4,2,4,3]
CREDITS = ('张卡斯　洛天依','音乐制作　张卡斯','演唱　洛天依')
VERT = """#version 330
in vec2 xy,st;
in vec4 prop;
out vec2 uv;out vec4 attr;
void main(){gl_Position=vec4(xy.x/960.-1.,1.-xy.y/540.,0,1);uv=st;attr=prop;}
"""
FRAG = """#version 330
uniform sampler2D atlas;
in vec2 uv;in vec4 attr;
out vec4 outColor;
void main(){
    vec2 glyph=texture(atlas,uv).rg;
    float mask=glyph.r, rim=glyph.g*.87;
    float sung=1.-smoothstep(attr.x-.055,attr.x+.055,attr.w);
    vec3 paper=vec3(.938,.927,.880),gold=vec3(1.,.788,.491);
    vec3 ink=attr.z<.5?mix(paper,gold,sung):mix(paper,vec3(.87,.91,.854),min(1.,attr.z-1.));
    float opacity=mask+rim*(1.-mask);
    vec3 prem=ink*mask+vec3(.088,.069,.133)*rim*(1.-mask);
    outColor=vec4(prem/max(opacity,.001),opacity*attr.y);
}
"""


class Lettering:
    def __init__(self,ctx,rows):
        self.ctx=ctx;self.rows=rows
        self.onsets=[row['words'][0]['s'] for row in rows]
        self.font=ImageFont.truetype(str(FONT),160)
        chars=set('窗'+''.join(CREDITS)+''.join(row['text'] for row in rows))
        canvas=Image.new('L',(2048,2048));draw=ImageDraw.Draw(canvas)
        x=y=7;shelf=0;self.glyph={}
        for ch in sorted(chars):
            if ch.isspace():continue
            l,top,r,b=self.font.getbbox(ch,anchor='ls')
            w,h=r-l+16,b-top+16
            if x+w>=2048:x=7;y+=shelf+3;shelf=0
            if y+h>=2048:raise RuntimeError('Glyph atlas overflow')
            draw.text((x-l+8,y-top+8),ch,font=self.font,fill=255,anchor='ls')
            self.glyph[ch]=(x,y,w,h,l-8,top-8)
            x+=w+3;shelf=max(shelf,h)
        shadow=canvas.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(2))
        tex=ctx.texture(canvas.size,2,np.stack([np.asarray(canvas),np.asarray(shadow)],axis=2).tobytes())
        tex.build_mipmaps();tex.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR);tex.repeat_x=tex.repeat_y=False
        self.tex=tex; self.prog=ctx.program(vertex_shader=VERT,fragment_shader=FRAG)
        self.prog['atlas']=3
        self.vbo=ctx.buffer(reserve=180*6*8*4,dynamic=True)
        self.vao=ctx.vertex_array(self.prog,[(self.vbo,'2f 2f 4f','xy','st','prop')])
        self.vertices=[]

    def active(self,t):
        i=bisect.bisect_right(self.onsets,t+.105)-1
        if i<0:return None
        words=self.rows[i]['words']
        next_on=self.onsets[i+1] if i+1<len(self.rows) else 149.
        end=min(words[-1]['e']+.36,next_on-.12)
        if t>end:return None
        fade=ease((t-self.onsets[i]+.105)/.18)*ease((end-t)/max(.065,min(.24,end-words[-1]['e']+.08)))
        return i,fade

    def side(self,t):
        if t<2.05 or 52.48<t<54.98:return -1.
        item=self.active(t)
        if item is None:return 0.
        return 1. if 16<=item[0]<=21 else -1.

    def line(self,chars,timings,t,x,y,size,alpha,right=False,role=0,gap=.055):
        step=size*(1.+gap)
        if right:x-=sum(size*.57 if c.isspace() else step for c in chars)-size*gap
        for ch,word in zip(chars,timings):
            if ch.isspace():x+=size*.57;continue
            gx,gy,w,h,l,top=self.glyph[ch];s=size/160
            x0,y0=x+l*s,y+top*s;x1,y1=x0+w*s,y0+h*s
            p=0. if word is None else (t-word['s'])/max(.032,word['e']-word['s'])
            p=max(-.10,min(1.10,p))
            data=(p,alpha,role)
            u=gx/2048;v=gy/2048;u1=(gx+w)/2048;v1=(gy+h)/2048
            tl=(x0,y0,u,v,*data,0.);tr=(x1,y0,u1,v,*data,1.)
            bl=(x0,y1,u,v1,*data,0.);br=(x1,y1,u1,v1,*data,1.)
            self.vertices.extend((tl,bl,tr,tr,bl,br));x+=step

    def draw(self,t):
        self.vertices.clear()
        if t<2.02:
            alpha=ease(t/.35)*ease((2.02-t)/.26)
            self.line('窗',[None],t,142,575,175,alpha,role=1)
            self.line(CREDITS[0],[None]*len(CREDITS[0]),t,155,642,33,alpha,role=2,gap=.11)
        item=self.active(t)
        if item:
            i,alpha=item
            words=self.rows[i]['words']
            text=''.join(w['c'] for w in words)
            right=16<=i<=21
            x=1786 if right else 139
            split=SPLITS[i]
            if split:
                self.line(text[:split],words[:split],t,x,536,55,alpha,right,gap=.12)
                self.line(text[split:],words[split:],t,x,639,82,alpha,right,gap=.074)
            else:
                self.line(text,words,t,x,620,76,alpha,right,gap=.08)
        if 52.48<t<54.98:
            alpha=ease((t-52.48)/.28)*ease((54.98-t)/.30)
            for j,string in enumerate(CREDITS[1:]):
                self.line(string,[None]*len(string),t,145,552+j*67,40,alpha,role=1,gap=.08)
        if not self.vertices:return
        self.vbo.write(np.asarray(self.vertices,'f4').tobytes())
        self.tex.use(3);self.vao.render(vertices=len(self.vertices))
