"""《窗》V8.2 观星室图纸。从 room.bin 正投影出线稿和片尾摄影机轨迹。"""
import argparse
from functools import lru_cache
import math
from pathlib import Path

import moderngl as gl
import numpy as np
from PIL import Image, ImageDraw, ImageFont

PREVIEW = Path(__file__).resolve().parents[2] / 'docs/preview'
INK, MID, PALE = '#17364a', '#476779', '#9dabae'
PAPER, COPPER, TEAL = '#fbfaf5', '#ad4b26', '#206b71'
LEFT, RIGHT = -3660, 3790
REAR, FRONT = -2770, -175
CEILING = 3407.5

# The scene writer interleaves position, normal, pigment, UV, material and part.
# Depth increases away from the eye. Door geometry is baked open in room.bin.
VERTEX = """
#version 330
in vec3 p, normal;
in float kind, part;
uniform int view;
uniform vec4 region;
out vec3 n;
flat out float material;

void main() {
    vec3 point = p;
    n = normal;
    if (part > 3.5) {
        mat2 closeDoor = mat2(cos(.98), -sin(.98), sin(.98), cos(.98));
        vec2 hinge = vec2(1.694, -2.865);
        point.xz = hinge + closeDoor * (point.xz - hinge);
        n.xz = closeDoor * n.xz;
    }
    vec3 q;
    if (view == 0) q = vec3(point.x, -point.z, -point.y);
    if (view == 1) q = vec3(-point.x, -point.y-1.47, point.z);
    if (view == 2) q = vec3(point.z, -point.y-1.47, point.x);
    if (view == 3) q = vec3(point.x, -point.y-1.47, -point.z);
    vec2 xy = (1000.*q.xy - region.xy) / region.zw;
    gl_Position = vec4(xy.x*2.-1., 1.-xy.y*2., q.z*.2, 1.);
    material = kind;
}
"""

FRAGMENT = """
#version 330
in vec3 n;
flat in float material;
uniform vec2 clip;
uniform int view;
out vec4 relief;
void main() {
    float d = (gl_FragCoord.z - .5)*10.;
    if (d < clip.x || d > clip.y) discard;
    int id = int(material + .5);
    if ((view == 1 || view == 3) && id >= 60) discard;
    vec3 face = normalize(n);
    if (view == 0 && d > 1.466) id = 70;
    relief = vec4(d, dot(face, vec3(.77,.47,.42)), float(id), 1.);
}
"""


class Orthographic:
    def __init__(self, work):
        self.ctx = gl.create_standalone_context(require=330)
        self.ctx.enable(gl.DEPTH_TEST)
        self.program = self.ctx.program(vertex_shader=VERTEX, fragment_shader=FRAGMENT)
        data = self.ctx.buffer((work / 'room.bin').read_bytes())
        self.geometry = self.ctx.vertex_array(self.program, [
            (data, '3f 3f 20x 1f 1f', 'p', 'normal', 'kind', 'part')])
        self.palette = np.tile([245, 244, 237], (71, 1)).astype('uint8')
        for ids, color in (
            ([2, 8, 11, 55, 60, 69], (228, 209, 182)),
            ([3, 4, 20, 21], (197, 211, 221)),
            ([5, 50, 51, 52, 53, 54, 56, 61, 63, 65], (222, 176, 116)),
            ([6, 7, 62, 66], (255, 250, 225)),
            ([10, 68], (213, 232, 235)), ([64], (105, 163, 167)),
            ([70], (247, 241, 228)),
        ):
            self.palette[ids] = color

    def render(self, view, region, scale, clip):
        width, height = [round(span * scale) for span in region[2:]]
        size = width*2, height*2
        frame = self.ctx.simple_framebuffer(size, components=4, dtype='f4')
        frame.use()
        frame.clear()
        self.program['view'], self.program['region'], self.program['clip'] = view, region, clip
        self.geometry.render()
        pixels = np.frombuffer(frame.read(components=4, dtype='f4'), 'f4')
        frame.release()
        depth, normal, kind, solid = np.moveaxis(pixels.reshape(size[1], size[0], 4)[::-1], -1, 0)
        # Mark discontinuities, not tessellation diagonals or UV seams.
        lines = np.zeros(depth.shape, dtype=bool)
        for axis in (0, 1):
            before = (slice(None, -1), slice(None)) if axis == 0 else (slice(None), slice(None, -1))
            after = (slice(1, None), slice(None)) if axis == 0 else (slice(None), slice(1, None))
            edge = (np.abs(depth[before]-depth[after]) > .026)
            edge |= np.abs(normal[before]-normal[after]) > .34
            edge |= (kind[before] != kind[after]) | (solid[before] != solid[after])
            lines[before] |= edge
            lines[after] |= edge
        colors = self.palette[kind.astype(int)]
        colors[solid == 0] = (251, 250, 245)
        cloth = kind == 3
        colors[cloth] = colors[cloth] * (.84+.19*abs(normal[cloth, None]))
        metal = np.isin(kind, (5, 50, 61, 65))
        colors[metal] = colors[metal] * (.88+.23*abs(normal[metal, None]))
        if view == 0:
            y, x = np.ogrid[:size[1], :size[0]]
            plank = np.floor((x/2/scale + region[0])/185)
            seam = np.diff(plank, axis=1, prepend=plank[:, :1]) > 0
            seam = seam | ((y/2/scale + 467*plank) % 1670 < 2.8)
            colors[(kind == 70) & seam] = (199, 190, 174)
        colors[lines] = (31, 58, 72)
        return Image.fromarray(colors).resize((width, height), Image.Resampling.LANCZOS)


@lru_cache(maxsize=24)
def typeface(size, weight=480):
    face = ImageFont.truetype('C:/Windows/Fonts/NotoSansSC-VF.ttf', size)
    face.set_variation_by_axes([weight])
    return face


def dash(pen, a, b, color=MID, width=2, step=24):
    length = math.dist(a, b)
    if length == 0:
        return
    def at(t):
        return tuple(x + (y-x)*t/length for x, y in zip(a, b))
    for start in range(0, round(length), step):
        pen.line((at(start), at(min(length, start + .59*step))), fill=color, width=width)


class Sheet:
    def __init__(self, code, name, subtitle, scale, orientation):
        self.page = Image.new('RGB', (3400, 1910), PAPER)
        self.pen = ImageDraw.Draw(self.page)
        self.scale = scale
        self.pen.rectangle((47, 47, 3353, 1863), outline=INK, width=3)
        self.pen.rectangle((47, 47, 313, 217), fill=INK)
        self.text(179, 127, code, 66, PAPER, 655, 'mm')
        self.text(380, 124, name, 67, INK, 680)
        self.text(2484, 136, subtitle, 34, TEAL, 560, 'rm')
        self.text(2630, 125, '窗   /   观星室', 47, INK, 650)
        self.text(3284, 129, 'V8.2', 39, COPPER, 650, 'rm')
        for h in (217, 1700):
            self.pen.line((47, h, 3353, h), fill=INK, width=3)
        self.pen.line((2560, 47, 2560, 1863), fill=INK, width=3)
        self.text(1040, 1780, orientation, 36, INK, 560)
        self.text(2484, 1780, '尺寸  mm     /     标高  m', 34, MID, 480, 'rm')
        self.text(2630, 1780, '场景美术设定', 34, MID, 510)
        self.text(3284, 1780, '模型换算', 33, MID, 480, 'rm')
        self.ruler(167, 1780)

    def text(self, x, y, content, size=34, color=INK, weight=480, anchor='lm'):
        self.pen.text((x, y), content, font=typeface(size, weight), fill=color, anchor=anchor)

    def ruler(self, x, y):
        step = 500*self.scale
        for i in range(4):
            self.pen.rectangle((x+i*step, y, x+(i+1)*step, y+17), outline=INK,
                               width=2, fill=INK if i%2 == 0 else PAPER)
        for i, label in enumerate(('0', '500', '1000', '', '2000')):
            self.text(x+step*i, y-28, label, 29, INK, 510, 'mm')

    def tag(self, x, y, value, color=COPPER):
        self.pen.ellipse((x-30, y-30, x+30, y+30), fill=color, outline=PAPER, width=3)
        self.text(x, y-2, f'{value:02}', 28, PAPER, 670, 'mm')

    def notes(self, picture, caption, entries):
        with Image.open(PREVIEW / 'scenes' / f'{picture}.jpg') as photo:
            self.page.paste(photo.resize((656, 369), Image.Resampling.LANCZOS), (2630, 287))
        self.text(2630, 706, caption, 32, MID)
        row = 878 // len(entries)
        for i, (label, detail) in enumerate(entries):
            y = 793 + i * row
            self.pen.line((2630, y, 3286, y), fill=PALE, width=2)
            self.tag(2662, y+57, i+1)
            self.text(2726, y+55, label, 38, INK, 630)
            self.text(2726, y+110, detail, 31, MID, 440)

    def point(self, x, y):
        return (self.x + (x-self.u)*self.scale, self.y + (y-self.v)*self.scale)

    def place(self, model, view, region, clip, origin, faded=False):
        self.x, self.y = origin
        self.u, self.v, w, h = region
        drawing = model.render(view, region, self.scale, clip)
        if faded:
            drawing = Image.blend(drawing, Image.new('RGB', drawing.size, PAPER), .43)
        self.page.paste(drawing, origin)
        self.right, self.bottom = self.point(self.u+w, self.v+h)
        self.pen.rectangle((self.x, self.y, self.right, self.bottom), outline=INK, width=4)

    def key(self, index, focus, label):
        a, b = self.point(*focus), self.point(*label)
        elbow = (b[0] + math.copysign(min(68, abs(a[0]-b[0])*.38), a[0]-b[0]), b[1])
        for color, width in ((PAPER, 7), (COPPER, 3)):
            self.pen.line((a, elbow, b), fill=color, width=width)
        x, y = a
        self.pen.ellipse((x-8, y-8, x+8, y+8), fill=COPPER, outline=PAPER, width=2)
        self.tag(*b, index)

    def dimension(self, ticks, at, edge, vertical=False):
        def pos(distance):
            return self.point(0, distance)[1] if vertical else self.point(distance, 0)[0]

        def point(h, v):
            return (v, h) if vertical else (h, v)

        direction = 1 if at > edge else -1
        for value in ticks:
            center = pos(value)
            self.pen.line((point(center, edge+direction*6), point(center, at+direction*16)),
                          fill=PALE, width=2)
            self.pen.line((point(center-11, at+11), point(center+11, at-11)), fill=INK, width=4)
        self.pen.line((point(pos(ticks[0])-14, at), point(pos(ticks[-1])+14, at)), fill=MID, width=2)
        for a, b in zip(ticks, ticks[1:]):
            label = f'{round(b-a)}'
            mid = (pos(a) + pos(b))/2
            if vertical:
                stamp = Image.new('L', (164, 52))
                ImageDraw.Draw(stamp).text((82, 26), label, font=typeface(34, 540), fill=255, anchor='mm')
                x = at + direction*34 - 26
                self.page.paste(INK, (round(x), round(mid-82), round(x)+52, round(mid-82)+164),
                                stamp.transpose(Image.Transpose.ROTATE_90))
            else:
                self.text(mid, at+direction*34-1, label, 34, INK, 540, 'mm')

    def cut(self, a, b, c, d):
        # Filled, hatched wall sections read separately from the thin projected furniture.
        self.pen.rectangle((a,b,c,d), fill=INK)
        for i in range(18, round(c-a+d-b), 19):
            start = (a + max(0, i-(d-b)), b + min(i, d-b))
            stop = (a + min(i, c-a), b + max(0, i-(c-a)))
            self.pen.line((start, stop), fill='#61808b', width=2)

    def save(self, name):
        directory = PREVIEW / 'plans'
        directory.mkdir(exist_ok=True, parents=True)
        self.page.save(directory / f'{name}.png')


def wall_plan(s, model):
    s.place(model, 0, (LEFT, -FRONT, RIGHT-LEFT, FRONT-REAR), (-.67, 1.48), (248, 633))
    x = lambda value: s.point(value, 0)[0]
    a, b, c, d = s.x, s.y, s.right, s.bottom
    wall = 120*s.scale
    outside = b - 410*s.scale
    s.cut(a-wall, outside, x(-1595), b)
    s.cut(x(1595), outside, c+wall, b)
    for lo, hi in ((a-wall,a), (c,c+wall)):
        s.cut(lo, b, hi, d)
    s.cut(a-wall, d, x(700), d+wall)
    s.cut(x(1710), d, c+wall, d+wall)
    # Interior sill and the two leaves in the closed position.
    s.pen.rectangle((x(-1595), outside, x(1595), b), fill='#f6f1e7', outline=MID, width=2)
    y = b-190*s.scale
    for side in (-1, 1):
        s.pen.line((x(-1595), y+side*6, x(1595), y+side*6), fill=INK, width=3)
    for xx in (-1560, 0, 1558):
        s.pen.rectangle((x(xx)-9, y-16, x(xx)+9, y+16), fill=INK)
    s.pen.ellipse((x(1558)-6, y-6, x(1558)+6, y+6), fill=PAPER)
    dash(s.pen, (x(0), outside-21), (x(0), b+111), MID)
    # The leaf is 930 mm in a 1010 mm opening. Its pivot is 95 mm into the hall.
    pin = (x(1694), d+95*s.scale)
    radius = 930*s.scale
    end = (pin[0]-radius*math.cos(.98), pin[1]+radius*math.sin(.98))
    dash(s.pen, (pin[0]-radius, pin[1]), pin)
    s.pen.line((pin,end), fill=INK, width=12)
    s.pen.arc((pin[0]-radius, pin[1]-radius, pin[0]+radius, pin[1]+radius),
              180-math.degrees(.98), 180, fill=MID, width=3)
    s.dimension([LEFT, -1595, 1595, RIGHT], 425, outside)
    s.dimension([LEFT, RIGHT], 315, outside)
    s.dimension([-FRONT, -REAR], 161, a-wall, True)
    s.dimension([-FRONT, 1340, -REAR], 2448, c+wall, True)
    s.dimension([LEFT, 700], 1515, d+wall)
    s.dimension([1710, RIGHT], 1515, d+wall)
    s.text(x(725), 1588, '1010', 34, INK, 540, 'rm')
    s.text(x(750), 1586, '门洞', 30, MID)
    s.text(x(-2560), 857, '观星室', 56, INK, 650, 'mm')
    s.text(x(-2560), 928, '19.33 m²', 43, TEAL, 500, 'mm')
    s.pen.line((x(-3080), 899, x(-2040), 899), fill=TEAL, width=2)
    s.key(1, (-366, 275), (-727, 813))
    s.key(2, (-1360, 2380), (-2020, 1735))
    s.key(3, (124, 2150), (-302, 1680))
    s.key(4, (1490, 2280), (882, 2482))
    s.key(5, (2050, 1070), (1010, 870))
    s.key(6, (3698, 1340), (3225, 950))


def floor_plan(model):
    s = Sheet('A-01', '平面布置图', 'FURNITURE  PLAN', .283, '俯视     上方为主窗  +Z     右侧为圆窗  +X')
    wall_plan(s, model)
    s.notes('gallery', '从长凳一侧看向书桌与两扇窗', [
        ('双扇拱窗', '内口 3190  /  外口 3300'),
        ('软包长凳与披毯', '1700 × 540  /  上方设挂图'),
        ('六弦木吉他', '立放于长凳与后门之间'),
        ('三足边几与台灯', '台面 Ø542  /  高 812'),
        ('胡桃木书桌', '1380 × 1620  /  高 810'),
        ('圆窗及木护墙', '中心距后墙 1430  /  详 A-03'),
    ])
    s.save('a01-plan')


def elevation(model, front):
    if front:
        s = Sheet('A-02', '主窗立面图', 'CASEMENT  ELEVATION', .283, '由室内朝 +Z 看     左侧为圆窗墙')
        view, region, clip = 1, (-RIGHT, -CEILING, RIGHT-LEFT, CEILING), (-.70, .16)
        marks = [-RIGHT, -1595, 1595, -LEFT]
        heights = [-CEILING, -2720, -315, 0]
    else:
        s = Sheet('A-04', '后墙立面图', 'REAR  ELEVATION', .283, '由主窗朝 −Z 看     后门闭合状态')
        view, region, clip = 3, (LEFT, -CEILING, RIGHT-LEFT, CEILING), (1.85, 3.06)
        marks = [LEFT, 700, 1710, RIGHT]
        heights = [-CEILING, -2200, 0]
    s.place(model, view, region, clip, (248, 501))
    s.cut(s.x-28, s.y, s.x, s.bottom)
    s.cut(s.right, s.y, s.right+28, s.bottom)
    s.cut(s.x-28, s.bottom, s.right+28, s.bottom+28)
    s.dimension([marks[0], marks[-1]], 312, s.y)
    s.dimension(marks, 408, s.y)
    s.dimension([-CEILING, 0], 155, s.x-28, True)
    s.dimension(heights, 2452, s.right+28, True)
    px, py = s.point(2940, 0)
    s.pen.polygon([(px, py), (px-16, py-24), (px+16, py-24)], fill=MID)
    s.pen.line((px-27, py-24, px+166, py-24), fill=MID, width=2)
    s.text(px+18, py-54, '±0.000', 34, MID)
    if front:
        s.dimension([-1790, 1790], 1576, s.bottom+28)
        for side in (-1, 1):
            for i in (0, 110, 212):
                a = s.point(510*side + i, -1910)
                b = s.point(510*side + i + 269, -2240)
                s.pen.line((a,b), fill='#ffffff', width=4)
        s.key(1, (-1940, -2933), (-2780, -2710))
        s.key(2, (-1553, -1720), (-2790, -1980))
        s.key(3, (-97, -2724), (649, -3110))
        s.key(4, (-81, -1330), (-659, -923))
        s.key(5, (846, -743), (2450, -1230))
        s.key(6, (1558, -291), (2730, -620))
        s.notes('open', '开窗后，从室内仰望月亮', [
            ('帘杆与吊环', '杆长 3980  /  中心标高 +2.933'),
            ('双幅束帘', '帘长 2586  /  帘腰设编绳'),
            ('弧形窗楣', '内口拱顶标高 +2.720'),
            ('黄铜执手', '面向室外时，左扇向外推开'),
            ('窗台观星环', '底座 530 × 330  /  144 道刻线'),
            ('木窗台', '3580 × 420  /  窗口下沿 +0.315'),
        ])
        s.save('a02-casement')
    else:
        s.dimension([-2210,-510], 1576, s.bottom+28)
        # The circular print lives in the material pass, outside the mesh.
        px, py = s.point(-970, -1889)
        radius = round(.343 * 830 * s.scale)
        s.pen.ellipse((px-radius,py-radius,px+radius,py+radius), fill='#c8dede', outline=MID, width=2)
        for width in (31, 61):
            s.pen.ellipse((px-width,py-radius,px+width,py+radius), outline='#91b2ba', width=2)
        dash(s.pen, (px-radius, py), (px+radius, py), MID, step=13)
        s.key(1, (-1130, -2000), (-2130, -2400))
        s.key(2, (-1935, -558), (-2695, -1042))
        s.key(3, (-1495, -526), (-1307, -1072))
        s.key(4, (174, -777), (-72, -1790))
        s.key(5, (1326, -1679), (2484, -2093))
        s.key(6, (1490, -1207), (2640, -1350))
        s.notes('guitar', '片尾暖光下的吉他与台灯', [
            ('双钉挂图', '画心 910 × 830  /  中心 +1.868'),
            ('阅读长凳', '坐垫、靠垫与条纹披毯'),
            ('摊开的书', '封面 340 × 216  /  双页微抬'),
            ('木吉他', '六根弦与独立弦钮'),
            ('通向走廊的门', '洞口 1010 × 2200  /  外开约 56°'),
            ('黄铜台灯', '十二道灯罩褶纹  /  灯顶 +1.352'),
        ])
        s.save('a04-rear')


def side_wall(model):
    s = Sheet('A-03', '圆窗侧立面与书桌详图', 'SIDE  ELEVATION', .303, '朝 +X 看     右侧为主窗     详图按主图 2 倍绘制')
    s.place(model, 2, (REAR, -CEILING, FRONT-REAR, CEILING), (1.16, 3.8), (235, 475))
    s.cut(s.x-21, s.y, s.x, s.bottom)
    s.cut(s.right, s.y, s.right+21, s.bottom)
    s.cut(s.x-21, s.bottom, s.right+21, s.bottom+23)
    s.dimension([REAR, FRONT], 299, s.y)
    s.dimension([REAR, -1340, FRONT], 394, s.y)
    s.dimension([-CEILING, 0], 146, s.x-21, True)
    s.dimension([-CEILING, -1940, -810, 0], 1101, s.right+21, True)
    for a, b in (((-1340,-3250),(-1340,-934)), ((-2437,-1940),(-270,-1940))):
        dash(s.pen, s.point(*a), s.point(*b), TEAL, width=2, step=30)
    s.dimension([-1990, -370], 1593, s.bottom+23)
    s.key(1, (-1820,-2600), (-2250,-3040))
    s.key(2, (-1350,-1812), (-1883,-2020))
    s.key(3, (-1680,-515), (-2075,-372))
    s.key(4, (-1093,-777), (-704,-434))

    s.pen.line((1236,291,1236,1630), fill=PALE, width=2)
    s.text(1340, 356, '桌面陈设放大', 45, INK, 620)
    s.text(2444, 359, '2 ×', 38, COPPER, 620, 'rm')
    s.scale *= 2
    s.place(model, 2, (-2090,-2150,1820,1505), (1.82,3.05), (1340, 475))
    s.key(5, (-993,-1589.7), (-1636,-1967))
    s.key(6, (-1666,-1032), (-1847,-1346))
    s.dimension([-1990, -370], 1470, s.bottom)
    s.text(1891, 1608, '天球仪球心 +1.590     /     书桌台面 +0.810', 34, MID, 510, 'mm')
    s.notes('writing-desk', '圆窗与天球仪，朝桌面斜拍', [
        ('木框与黄铜圈', '外径 1932  /  共 96 道刻线'),
        ('圆形星空景片', '盘径 1642  /  中心 +1.940'),
        ('木护墙与压顶', '七块面板  /  黄铜嵌线'),
        ('双抽屉书桌', '面板厚 72  /  桌深 1620'),
        ('天球仪', '四重环带  /  球体直径约 353'),
        ('海图、罗盘与书', '桌面陈设沿主窗方向排开'),
    ])
    s.save('a03-oculus')


def camera_path(model):
    from film import Film
    from directions import Director
    from shots import shot_list
    from timeline import FPS, SONG_FRAMES, TAIL_FRAMES

    camera = Film.edit(Director(shot_list()))
    s = Sheet('C-01', '片尾机位与运镜', 'CAMERA  PATH', .4, '俯视     铜色为路径     青色为视向')
    s.place(model, 0, (-1880, 175, RIGHT+1880, 2595), (-.67,1.48), (164, 460), faded=True)
    s.cut(s.right, s.y, s.right+31, s.bottom)
    s.cut(s.x, s.y-47, s.point(-1595, 0)[0], s.y)
    s.cut(s.point(1595, 0)[0], s.y-47, s.right+31, s.y)
    s.cut(s.x, s.bottom, s.point(700, 0)[0], s.bottom+31)
    s.cut(s.point(1710, 0)[0], s.bottom, s.right+31, s.bottom+31)
    s.text(523, 354, '拱窗外侧', 37, MID, 550, 'mm')
    s.text(2050, 361, '天球仪与书桌', 37, MID, 550, 'mm')
    s.text(463, 1641, '后墙', 32, MID, 530, 'mm')

    def location(t):
        x, _, z = camera.sample(t).eye * 1000.
        return s.point(x, -z)

    path = [location(i / FPS) for i in range(148 * FPS, SONG_FRAMES + TAIL_FRAMES)]
    for color, width in ((PAPER, 21), (COPPER, 10)):
        s.pen.line(path, fill=color, width=width, joint='curve')
    steps = [
        (148.10, '穿过活动扇', (-426, -80), 165),
        (148.50, '看向吉他与灯', (-500, 877), 144),
        (149.25, '低头读海图', (283, 1212), 245),
        (149.97, '抬眼见天球仪', (497, 2047), 168),
        (150.87, '绕回主窗', (-467, 2243), 232),
        (153.53, '停在月面', (-1181, 1502), 361),
    ]
    entries = []
    for i, (time, label, offset, length) in enumerate(steps):
        time = round(time * FPS) / FPS
        pose = camera.sample(time)
        height = round((pose.eye[1] + 1.47) * 1000)
        entries.append((f'02:{time-120:05.2f}   {label}', f'镜头中心离地 {height} mm'))
        x, y = location(time)
        dx, _, dz = pose.vp[3, :3]
        v = math.hypot(dx, dz)
        dx, dy = dx/v, -dz/v
        ex, ey = x+dx*length, y+dy*length
        s.pen.line((x,y,ex,ey), fill=TEAL, width=5)
        s.pen.polygon(((ex,ey), (ex-30*dx-12*dy,ey-30*dy+12*dx),
                       (ex-30*dx+12*dy,ey-30*dy-12*dx)), fill=TEAL)
        s.key(i+1, (pose.eye[0]*1000, -pose.eye[2]*1000), offset)
    s.notes('study', '正片 02:29.97  /  圆窗与天球仪', entries)
    s.save('c01-camera')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--work', required=True, type=Path, help='与 V8.2 build.py 共用的工作目录')
    model = Orthographic(parser.parse_args().work)
    floor_plan(model)
    elevation(model, True)
    side_wall(model)
    elevation(model, False)
    camera_path(model)
