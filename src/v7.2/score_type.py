"""Pack the sung characters, Song-type echoes and score annotations into one optical atlas."""
from pathlib import Path

import moderngl as gl
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


HERE = Path(__file__).resolve().parent
SMILEY = HERE.parent/'v6.1/assets/smiley-sans/SmileySans-Oblique.otf'
FONTS = Path('C:/Windows/Fonts')
FACES = {
    'hero': (SMILEY, 138, 0), 'echo': (FONTS/'NotoSerifSC-VF.ttf', 196, 700),
    'note': (FONTS/'NotoSansSC-VF.ttf', 27, 550), 'label': (FONTS/'NotoSansSC-VF.ttf', 26, 560),
    'credit': (SMILEY, 70, 0), 'mono': (FONTS/'CascadiaMono.ttf', 29, 0),
}

VERTEX = '''#version 330
in vec2 corner;
in vec4 box,uvBox,ink;
in vec2 effect;
out vec2 uv; out float along;
flat out vec4 pigment; flat out vec2 opt;
void main() {
    vec2 pixel=box.xy+corner*box.zw;
    gl_Position=vec4(pixel/vec2(960.,-540.)+vec2(-1.,1.),0.,1.);
    uv=uvBox.xy+corner*uvBox.zw; along=corner.x; pigment=ink; opt=effect;
}'''
FRAGMENT = '''#version 330
uniform sampler2D atlas;
in vec2 uv; in float along; flat in vec4 pigment; flat in vec2 opt; out vec4 color;
void main() {
    vec3 mask=texture(atlas,uv).rgb;
    float singing=1.-smoothstep(opt.x-.035,opt.x+.035,along);
    float body=mask.r;
    float nearGlow=max(0.,mask.g-.50*body);
    float farGlow=max(0.,mask.b-.52*mask.g);
    vec3 core=mix(pigment.rgb*vec3(.73,.79,.85),pigment.rgb,singing);
    float glow=opt.y*(nearGlow*.78+farGlow*1.06);
    float a=body+glow;
    vec3 light=core*body+mix(core,vec3(.47,.80,1.),.32)*glow;
    color=vec4(light/max(.00001,a),clamp(a*pigment.a,0.,1.));
}'''


class TypeAtlas:
    faces = FACES

    def __init__(self, ctx, entries, quad):
        self.tiles = {}
        fonts = {}
        for key,(path,size,weight) in self.faces.items():
            font = ImageFont.truetype(str(path),size)
            if weight:
                font.set_variation_by_axes([weight])
            fonts[key] = font
        sprites = []
        for role, strings in entries.items():
            font = fonts[role]
            radius = {'hero':7.0,'echo':8.0,'credit':4.0}.get(role,1.5)
            pad = int(radius*3.5)+2
            for text in sorted(set(strings)):
                if not text.strip():
                    continue
                l,t,r,b = font.getbbox(text)
                mask = Image.new('L',(r-l+2*pad,b-t+2*pad))
                ImageDraw.Draw(mask).text((pad-l,pad-t),text,font=font,fill=255)
                sprites.append((role,text,mask,radius,pad))
        width, x, y, row = 2048, 1, 1, 0
        placements = []
        for role,text,mask,radius,pad in sprites:
            if x+mask.width+1>width:
                x,y,row = 1,y+row+2,0
            placements.append((role,text,mask,radius,pad,x,y))
            x += mask.width+2
            row = max(row,mask.height)
        height = y+row+1
        atlas = Image.new('RGB',(width,height))
        for role,text,mask,radius,pad,x,y in placements:
            atlas.paste(Image.merge('RGB',(mask,mask.filter(ImageFilter.GaussianBlur(radius*.42)),
                                           mask.filter(ImageFilter.GaussianBlur(radius)))),(x,y))
            w,h = mask.size
            self.tiles[role,text] = (w,h,pad,(x/width,y/height,w/width,h/height))
        self.texture = ctx.texture(atlas.size,3,atlas.tobytes(),alignment=1)
        self.texture.build_mipmaps()
        self.texture.filter = (gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
        self.texture.repeat_x = self.texture.repeat_y = False
        self.program = ctx.program(vertex_shader=VERTEX,fragment_shader=FRAGMENT)
        self.program['atlas'] = 9
        self.buffer = ctx.buffer(reserve=256*14*4, dynamic=True)
        self.vao = ctx.vertex_array(self.program,[(quad,'2f','corner'),
                                    (self.buffer,'4f 4f 4f 2f /i','box','uvBox','ink','effect')])
        self.items = []

    def add(self, role, text, x, y, color, scale=1., progress=1.2, glow=.25, align='center'):
        w,h,pad,uv = self.tiles[role,text]
        start = x-w*scale/2 if align=='center' else x-pad*scale
        self.items.append((start,y-h*scale/2,w*scale,h*scale,*uv,*color,progress,glow))

    def draw(self):
        if self.items:
            data = np.asarray(self.items,'f4')
            self.buffer.write(data.tobytes())
            self.texture.use(9)
            self.vao.render(instances=len(data))
            self.items.clear()
