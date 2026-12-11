"""Fixed left-hand lettering in LXGW WenKai, synchronized to individual sung characters."""
import bisect
import math
from pathlib import Path

import moderngl as gl
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from model import rgb


FONT = Path('C:/Windows/Fonts/LXGWWenKaiMono-Medium.ttf')
SPLITS = (4, 2, 4, 2, 2, 2, 0, 4, 3, 0, 0, 5, 4, 2, 4, 2, 0, 0, 5, 0, 0, 3, 4, 2, 4, 2, 4, 3)
ARTISTS = '张卡斯 × 洛天依'
JOBS = '词曲、编曲、调校、混音'


def ease(x):
    x = max(0., min(1., x))
    return x * x * (3. - 2. * x)


def clock(t):
    t = int(t)
    return f'{t // 60:02d}:{t % 60:02d}'


TYPE_V = """#version 330
in vec2 pos, st;
in vec4 attributes;
out vec2 uv;
out vec4 props;
void main(){
    gl_Position=vec4(pos.x/960.-1.,1.-pos.y/540.,0.,1.);
    uv=st; props=attributes;
}"""
TYPE_F = """#version 330
in vec2 uv;
in vec4 props;
uniform sampler2D atlas;
out vec4 color;
void main(){
    float p=props.x, role=props.z;
    float sweep=1.-smoothstep(p-.043,p+.043,props.w);
    vec3 idle=vec3(.747,.695,.777), sung=vec3(.961,.831,.633);
    vec3 ink=mix(idle,sung,sweep);
    if(p>0. && p<1.) ink+=vec3(.044,.054,.071)*exp(-15.*abs(props.w-p));
    if(role>.5) ink=role<1.5?vec3(.974,.866,.683):
                      (role<2.5?vec3(.799,.743,.804):vec3(.659,.795,.761));
    color=vec4(ink,texture(atlas,uv).r*props.y);
}"""
MARK_V = """#version 330
in vec2 pos;
in vec4 tint;
out vec4 ink;
void main(){gl_Position=vec4(pos.x/960.-1.,1.-pos.y/540.,0.,1.);ink=tint;}"""
MARK_F = """#version 330
in vec4 ink;out vec4 color;
void main(){color=ink;}"""


class Lettering:
    def __init__(self, ctx, rows, duration):
        self.rows, self.duration = rows, duration
        self.starts = []
        self.ends = []
        if len(rows) != len(SPLITS):
            raise ValueError('The phrase breaks must match the vocal score')
        previous_end = 0.
        for row in rows:
            words = row['words']
            if ''.join(row['text'].split()) != ''.join(w['c'] for w in words):
                raise ValueError(f"Alignment does not match {row['text']}")
            self.starts.append(words[0]['s'] - min(.23, max(0., (words[0]['s'] - previous_end) / 2)))
            previous_end = words[-1]['e']
        for i, row in enumerate(rows):
            next_start = self.starts[i + 1] if i + 1 < len(rows) else duration
            self.ends.append(min(next_start, row['words'][-1]['e'] + .80) if
                             next_start-row['words'][-1]['e'] > 4 else next_start)
        symbols = '窗间奏词曲演唱' + ARTISTS + JOBS + '0123456789:/'
        chars = set(symbols + ''.join(r['text'] for r in rows))
        self.ctx = ctx
        self.atlas, self.glyph = self.make_atlas(ctx, chars)
        self.type = ctx.program(vertex_shader=TYPE_V, fragment_shader=TYPE_F)
        self.marks = ctx.program(vertex_shader=MARK_V, fragment_shader=MARK_F)
        self.type['atlas'] = 3
        self.type_vbo = ctx.buffer(reserve=196608, dynamic=True)
        self.mark_vbo = ctx.buffer(reserve=196608, dynamic=True)
        self.type_vao = ctx.vertex_array(self.type, [(self.type_vbo, '2f 2f 4f', 'pos', 'st', 'attributes')])
        self.mark_vao = ctx.vertex_array(self.marks, [(self.mark_vbo, '2f 4f', 'pos', 'tint')])
        self.letters, self.shapes = [], []

    @staticmethod
    def make_atlas(ctx, chars):
        if not FONT.is_file():
            raise FileNotFoundError(f'Install LXGW WenKai Mono Medium or set FONT in lettering.py: {FONT}')
        font = ImageFont.truetype(str(FONT), 176)
        canvas = Image.new('L', (3072, 2048))
        draw = ImageDraw.Draw(canvas)
        x, y, shelf = 6, 6, 0
        glyph = {}
        for ch in sorted(c for c in chars if not c.isspace()):
            left, top, right, bottom = font.getbbox(ch, anchor='ls')
            w, h = right-left+12, bottom-top+12
            if x+w >= canvas.width:
                x, y, shelf = 6, y+shelf+3, 0
            if y+h >= canvas.height:
                raise ValueError('The lettering atlas is full')
            draw.text((x-left+6, y-top+6), ch, anchor='ls', font=font, fill=255)
            glyph[ch] = (x, y, w, h, left-6, top-6, font.getlength(ch)/176)
            x += w+3
            shelf = max(shelf, h)
        atlas = ctx.texture(canvas.size, 1, canvas.tobytes())
        atlas.build_mipmaps()
        atlas.filter = (gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR)
        atlas.repeat_x = atlas.repeat_y = False
        return atlas, glyph

    def line(self, x, y, chars, size, alpha, role=1, tracking=.03, words=None, t=0.):
        if alpha <= .0001:
            return
        word_i = 0
        for ch in chars:
            if ch.isspace():
                x += .44*size
                continue
            gx, gy, w, h, left, top, advance = self.glyph[ch]
            s = size/176
            x0, y0 = x+left*s, y+top*s
            x1, y1 = x0+w*s, y0+h*s
            p = -.10
            if words is not None:
                word = words[word_i]
                word_i += 1
                p = max(-.10,min(1.10,(t-word['s']) / max(.001, word['e']-word['s'])))
                if 0 < p < 1:
                    amount = min(1., (t-word['s'])*24, (word['e']-t)*24)
                    end = x + size*(.14+.71*p)
                    self.segment(x+size*.12,y+size*.115,end,y+size*.115,1.8,'EBCB9D',alpha*amount*.88)
                    self.diamond(end,y+size*.115,2.9,'ADE0D1',alpha*amount*.90)
            props = (p, alpha, role)
            u0, v0, u1, v1 = gx/3072, gy/2048, (gx+w)/3072, (gy+h)/2048
            # Sweep across the ink's width, independent of its side bearings.
            tl = (x0,y0,u0,v0,*props,-.037)
            tr = (x1,y0,u1,v0,*props,1.037)
            bl = (x0,y1,u0,v1,*props,-.037)
            br = (x1,y1,u1,v1,*props,1.037)
            self.letters.extend((tl,bl,tr,tr,bl,br))
            x += size*(advance+tracking)
        if words is not None and x > 905:
            raise ValueError(f'Lyric overflow at {chars}: {x:.1f}')

    def quad(self, a, b, c, d, color, alpha):
        paint = (*rgb(color),alpha)
        self.shapes.extend((*pt,*paint) for pt in (a,b,c,a,c,d))

    def segment(self,x,y,xx,yy,width,color,alpha):
        dx,dy = xx-x,yy-y
        k = .5*width/max(1e-5, math.hypot(dx,dy))
        a,b = -dy*k,dx*k
        self.quad((x+a,y+b),(x-a,y-b),(xx-a,yy-b),(xx+a,yy+b),color,alpha)

    def diamond(self,x,y,r,color,alpha):
        self.quad((x-r,y),(x,y-r*1.24),(x+r,y),(x,y+r*1.24),color,alpha)

    def furniture(self,t,alpha):
        # A window-shaped maker's mark, then a compact artist credit.
        col = 'F2D3A4'
        for x,y,xx,yy in [(134,91,160,85),(160,85,160,111),(160,111,134,117),(134,117,134,91),
                          (148,88,148,114),(134,118,130,120),(130,120,160,114)]:
            self.segment(x,y,xx,yy,1.8,col,alpha*.96)
        self.line(181,114,'窗',37,alpha,role=1)
        self.segment(240,90,231,113,1.5,'B29AAE',alpha*.75)
        self.line(257,111,ARTISTS,26,alpha,role=2,tracking=.045)

    def footer(self,t,alpha):
        x0,x1,y = 135.,1579.,962.
        x = x0+(x1-x0)*min(t/self.duration,1.)
        self.segment(x0,y,x1,y,1.3,'A693AD',alpha*.49)
        self.segment(x0,y,x,y,2.,'E8C99E',alpha*.83)
        for seconds in (55.242,75.76,93.133,115.873):
            k=x0+(x1-x0)*seconds/self.duration
            self.segment(k,y-3.5,k,y+3.5,1.4,'BAA9B9',alpha*.82)
        self.diamond(x,y,3.8,'B1DFCF',alpha)
        self.line(1612,970,clock(t)+' / '+clock(self.duration),25,alpha,role=2,tracking=.01)

    def trace(self,bands,alpha,interlude):
        # A narrow, double-sided frequency strip. Its footprint is fixed.
        x,y = 147.,744.
        self.segment(x,y,x+251,y,1.,'B8A6BA',alpha*.36)
        for j,level in enumerate(bands):
            a = float(level)**1.6
            height = (19.+interlude*10.)*a + .8
            xx = x+j*8.
            self.segment(xx,y-height,xx,y+height*.33,3.3,'A9CEC6' if j<8 else 'D6BBAC',
                         alpha*(.43+.35*a))

    def draw(self,t,bands,master):
        self.letters.clear()
        self.shapes.clear()
        self.footer(t,.87*master)
        self.furniture(t,ease((t-1.73)/.45)*master)
        if t < self.starts[0]:
            opacity = ease(t/.32)*ease((self.starts[0]-t)/.23)*master
            self.line(134,569,'窗',202,opacity)
            self.line(151,653,ARTISTS,39,opacity,role=2,tracking=.10)
        i = bisect.bisect_right(self.starts,t)-1
        if i >= 0 and t < self.ends[i]:
            words = self.rows[i]['words']
            a = ease((t-self.starts[i])/max(.035,min(.16,words[0]['s']-self.starts[i])))
            b = ease((self.ends[i]-t)/max(.032,min(.20,self.ends[i]-words[-1]['e'])))
            alpha = a*b*master
            # Preserve the original internal space in “哦 好想”.
            text = self.rows[i]['text']
            split = SPLITS[i]
            if split:
                end = next(k+1 for k in range(len(text)) if len(''.join(text[:k+1].split())) == split)
                first,second = text[:end].strip(),text[end:].strip()
                self.line(138,502,first,99,alpha,role=0,tracking=.065,words=words[:split],t=t)
                self.line(181,641,second,104,alpha,role=0,tracking=.05,words=words[split:],t=t)
            else:
                self.line(139,575,text,108,alpha,role=0,tracking=.05,words=words,t=t)
        interlude = ease((t-self.ends[15])/.55)*ease((self.starts[16]-t)/.45)
        if interlude:
            self.line(137,522,'间奏',103,interlude*master,tracking=.09)
            self.line(150,615,JOBS,33,interlude*master,role=2)
            self.line(588,615,'张卡斯',35,interlude*master,role=1)
            self.line(150,669,'演唱',33,interlude*master,role=2)
            self.line(588,669,'洛天依',35,interlude*master,role=1)
        self.trace(bands,master*ease(t/.42),interlude)
        if self.shapes:
            self.mark_vbo.write(np.asarray(self.shapes,'f4').tobytes())
            self.mark_vao.render(vertices=len(self.shapes))
        if self.letters:
            self.type_vbo.write(np.asarray(self.letters,'f4').tobytes())
            self.atlas.use(3)
            self.type_vao.render(vertices=len(self.letters))
