"""Window, observatory, night platform and lighthouse in the V6.3 edit."""
import importlib.util
import json
from pathlib import Path
import sys

import moderngl as gl
import numpy as np
from PIL import Image, ImageFont

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('window_v62', HERE.parent/'v6.2'/'film.py')
previous = importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)
sys.path.insert(0, str(HERE))
from directions import Director, OBSERVATORY, PLATFORM, BEACON
from inscriptions import lettering_type
from plates import celestial_globe, clock_dial, platform_sign
from v4.film import FPS
from v5.camera import pack
from v5.film import SKY_VERTEX
from v6.subtitles import EM

Lettering = lettering_type(previous)
MIRROR = np.diag([1., -1., 1., 1.])
LOCATIONS = {
    OBSERVATORY: ('observatory', None, (-.83,1.36,-.57), (-.22,.88,.34), (2.4,2.0), 3072),
    PLATFORM: ('platform', 'paving', (.73,1.05,-.44), (-.40,1.3,13.), (25.,16.), 3072),
    BEACON: ('beacon', 'sea', (.65,.60,-.54), (-.78,2.,5.81), (5.8,5.4), 2048),
}


def orthographic_light(direction, target, extents):
    forward = -np.asarray(direction, dtype=float)
    forward /= np.linalg.norm(forward)
    right = np.cross(forward, (0.,1.,0.))
    right /= np.linalg.norm(right)
    basis = np.stack((right, np.cross(right,forward), -forward))
    length = max(extents)*3.
    view = np.eye(4)
    view[:3,:3] = basis
    view[:3,3] = -basis @ (np.asarray(target)-forward*length)
    projection = np.diag([1./extents[0], 1./extents[1], -1./length, 1.])
    projection[2,3] = -1.
    return -forward, pack(projection@view)


class Film(previous.Film):
    title = '窗 · V6.3 循光'
    comment = previous.Film.comment + ' V6.3 原创黄铜浑仪、夜站月台、礁岸灯塔与动态水面。'
    sample_count = 8
    scene_format = 'f2'
    shadow_sizes = (3072, 2048)

    @staticmethod
    def prepare_panorama(work):
        source = HERE.parent/'v6'/'assets'/'galactic-night.webp'
        raw = work/'galactic-night.rgb'
        with Image.open(source) as image:
            width,height = image.size
            if not raw.is_file() or raw.stat().st_size != width*height*3 or raw.stat().st_mtime < source.stat().st_mtime:
                with raw.open('wb') as stream:
                    for y in range(0,height,64):
                        strip = image.crop((0,y,width,min(y+64,height))).convert('RGB')
                        stream.write(strip.tobytes())
        return raw,width,height

    def load_star_map(self, ctx, work):
        raw,width,height = self.panorama
        texture = ctx.texture((width,height),3)
        with raw.open('rb') as stream:
            for y in range(0,height,64):
                h = min(64,height-y)
                texture.write(stream.read(width*h*3),viewport=(0,y,width,h),alignment=1)
        return texture

    def make_lettering(self, ctx, rows, duration):
        font = HERE.parent/'v6.1'/'assets'/'smiley-sans'/'SmileySans-Oblique.otf'
        return Lettering(ctx, rows, duration, lyric_font=ImageFont.truetype(str(font),EM),
                         echo_bend=.20, lyric_slant=0., stile_exceptions=(6,7,8,19,20,21))

    def shader(self, name):
        if name == 'material.frag':
            base = super().shader(name).replace('void main()', 'void shadeLinenRoom()', 1)
            return base+'\n'+(HERE/'room-light.glsl').read_text('utf-8')
        path = HERE/name
        if not path.is_file():
            return super().shader(name)
        source = path.read_text('utf-8')
        for filename in ('waves.glsl', 'cloth.glsl', 'celestial.glsl'):
            directive = '#include "'+filename+'"'
            if directive in source:
                folder = HERE.parent/'v6' if filename=='celestial.glsl' else HERE
                source = source.replace(directive, (folder/filename).read_text('utf-8'))
        return source

    def __init__(self, work, width=1920, height=1080):
        self.panorama = self.prepare_panorama(work)
        super().__init__(work, width, height)
        self.camera = Director(self.camera)
        self.text.attach_camera(self.camera)
        ctx = self.ctx
        self.location_ranges = json.loads((work/'locations.json').read_text('utf-8'))
        path = work/'locations.bin'
        mesh = ctx.buffer(reserve=path.stat().st_size)
        with path.open('rb') as stream:
            offset=0
            while chunk:=stream.read(1024*1024):
                mesh.write(chunk,offset=offset)
                offset+=len(chunk)
        layout = (mesh, '3f 3f 3f 2f 1f 12x 1f 4x', 'pos', 'normal', 'tint', 'uv', 'material', 'seed')
        vertex = self.shader('location.vert')
        self.surface = ctx.program(vertex_shader=vertex, fragment_shader=self.shader('location.frag'))
        self.geo = ctx.vertex_array(self.surface,[layout])
        depth = ctx.program(vertex_shader=vertex, fragment_shader='#version 330\nvoid main(){}')
        depth_geo = ctx.vertex_array(depth,[layout],skip_errors=True)
        depth['clock'], depth['offset'] = 0., (0.,0.)
        self.location_lights = {}
        ctx.enable(gl.DEPTH_TEST)
        ctx.disable(gl.BLEND)
        for shot,(name,ground,direction,target,extents,resolution) in LOCATIONS.items():
            key, vp = orthographic_light(direction, target, extents)
            shadow = ctx.depth_texture((resolution,resolution))
            shadow.compare_func = '<='
            shadow.repeat_x = shadow.repeat_y = False
            shadow.filter = (gl.LINEAR,gl.LINEAR)
            fb = ctx.framebuffer(depth_attachment=shadow)
            fb.use()
            fb.clear(depth=1.)
            depth['vp'].write(vp)
            self.render_mesh(name, depth_geo)
            if shot == PLATFORM:
                self.render_mesh(ground, depth_geo)
            self.location_lights[shot] = key, vp, shadow
            if shot == OBSERVATORY:
                self.instrument_shadow = fb, depth, depth_geo
            else:
                fb.release()
        self.pictures = []
        for img in (celestial_globe(), clock_dial(), platform_sign()):
            tex = ctx.texture(img.size,3,img.tobytes(),alignment=1)
            tex.build_mipmaps()
            tex.filter = (gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
            tex.repeat_x = tex.repeat_y = False
            tex.anisotropy = min(8., ctx.max_anisotropy)
            self.pictures.append(tex)
        self.surface['paper'], self.surface['depthMap'], self.surface['mirror'] = 2,14,11
        self.surface['globe'], self.surface['dial'] = 12,13
        self.surface['stationSign'] = 15
        self.mirror = ctx.texture((width//2,height//2),4,dtype='f2')
        self.mirror.repeat_x = self.mirror.repeat_y = False
        self.mirror.filter = (gl.LINEAR,gl.LINEAR)
        self.mirror_fb = ctx.framebuffer([self.mirror], ctx.depth_renderbuffer(self.mirror.size))
        self.backdrop = ctx.program(vertex_shader=SKY_VERTEX,fragment_shader=self.shader('location-sky.frag'))
        self.beam = ctx.program(vertex_shader=SKY_VERTEX,fragment_shader=self.shader('beam.frag'))
        tri = ctx.buffer(np.array([[-1,-1],[3,-1],[-1,3]],'f4').tobytes())
        self.backdrop_vao,self.beam_vao = [ctx.vertex_array(prog,[(tri,'2f','p')]) for prog in (self.backdrop,self.beam)]
        self.backdrop['sky'],self.backdrop['paper'] = 6,2
        self.lamps = ctx.program(vertex_shader=self.shader('lamps.vert'),fragment_shader=self.shader('lamps.frag'))
        quad = ctx.buffer(np.array([[-1,-1],[1,-1],[-1,1],[-1,1],[1,-1],[1,1]],'f4').tobytes())
        self.lamp_vao = ctx.vertex_array(self.lamps,[(quad,'2f','corner')])
        print(f'{self.ms.samples}× MSAA, RGBA16F, new scene triangles '+
              str(sum(count for _,count in self.location_ranges.values())//3),flush=True)

    def render_mesh(self, name, vao=None):
        first, count = self.location_ranges[name]
        (self.geo if vao is None else vao).render(vertices=count, first=first)

    def cast_room_shadows(self, angle, motion):
        self.shadow['doorAngle'] = angle
        self.bake_shadow(self.room_fb,self.key_vp,('fixed','cloth'),motion)
        self.bake_shadow(self.sash_fb,self.sill_vp,('cloth','sash'),motion)

    def window_meter(self, frame, pose):
        p = self.meter
        p['vp'].write(pack(pose.vp))
        p['offset'] = tuple(pose.offset)
        self.bands.write(self.score.bands[frame].tobytes())
        for site, opacity in self.text.meter_sites(pose):
            spacing = float(site.span/32.)
            p['barSize'] = (spacing,spacing*.71,.085,.45)
            p['origin'], p['unit'] = (site.x,site.y), site.em
            p['anchor'] = tuple(site.anchor)
            p['axisR'],p['axisU'],p['axisF'] = tuple(site.right),tuple(site.up),tuple(site.forward)
            p['direction'],p['opacity'] = (-1. if site.skin else 1.),opacity
            self.meter_vao.render(instances=32)

    def insert_meter(self, frame, pose, desk):
        self.window_meter(frame, pose)

    def location_pass(self, target, pose, t, reflected):
        shot = pose.segment
        name, ground, *_ = LOCATIONS[shot]
        ctx = self.ctx
        vp = pose.vp@MIRROR if reflected else pose.vp
        eye = pose.eye*np.array((1.,-1.,1.)) if reflected else pose.eye
        offset = tuple(pose.offset)
        inverse = pack(np.linalg.inv(vp))
        matrix = pack(vp)
        target.use()
        target.depth_mask = True
        target.clear(.085,.079,.13,1.,depth=1.)
        ctx.enable(gl.DEPTH_TEST)
        ctx.disable(gl.BLEND)
        p = self.surface
        p['vp'].write(matrix)
        p['eye'],p['offset'],p['clock'],p['size'] = tuple(eye),offset,t,target.size
        p['reflected'],p['location'] = int(reflected),shot
        (self.pictures[0] if reflected else self.mirror).use(11)
        self.render_mesh(name)
        if ground is not None and not reflected:
            self.render_mesh(ground)
        target.depth_mask = False
        sky = self.backdrop
        sky['inverseVP'].write(inverse)
        sky['eye'],sky['offset'],sky['size'] = tuple(eye),offset,target.size
        sky['location'],sky['clock'] = shot,t
        self.backdrop_vao.render()
        if shot == OBSERVATORY:
            return
        ctx.enable(gl.BLEND)
        if shot == BEACON:
            p = self.beam
            p['vp'].write(matrix)
            p['inverseVP'].write(inverse)
            p['eye'],p['offset'],p['size'],p['clock'] = tuple(eye),offset,target.size,t
            self.beam_vao.render()
        p = self.lamps
        p['vp'].write(matrix)
        p['eye'],p['offset'],p['location'] = tuple(eye),offset,shot
        p['axisR'],p['axisU'] = tuple(vp[0,:3]),tuple(vp[1,:3])
        self.lamp_vao.render(instances=1 if shot==BEACON else 12)

    def draw(self, frame):
        t = frame/FPS
        pose = self.camera.sample(t)
        if pose.segment not in LOCATIONS:
            super().draw(frame)
            return
        ctx = self.ctx
        self.paper.use(2)
        self.star_map.use(6)
        self.pictures[0].use(12)
        self.pictures[1].use(13)
        self.pictures[2].use(15)
        key, light_vp, shadow = self.location_lights[pose.segment]
        self.surface['key'] = tuple(key)
        self.surface['lightVP'].write(light_vp)
        shadow.use(14)
        if pose.segment == OBSERVATORY:
            fb, program, vao = self.instrument_shadow
            fb.use()
            fb.depth_mask = True
            fb.clear(depth=1.)
            ctx.enable(gl.DEPTH_TEST)
            ctx.disable(gl.BLEND)
            program['vp'].write(light_vp)
            program['clock'] = t
            self.render_mesh('observatory',vao)
        else:
            self.location_pass(self.mirror_fb,pose,t,True)
        self.location_pass(self.ms,pose,t,False)
        ctx.enable(gl.BLEND)
        self.text.draw(t,pose)
        self.window_meter(frame,pose)
        ctx.disable(gl.BLEND|gl.DEPTH_TEST)
        self.ms.depth_mask = True
        ctx.copy_framebuffer(self.resolved,self.ms)
        self.glow_fb.use()
        self.scene_tex.use(0)
        self.bloom_vao.render()
        self.final.use()
        self.glow_tex.use(1)
        self.finish['clock'],self.finish['exposure'] = t,1.
        self.finish_vao.render()


if __name__ == '__main__':
    from export import main
    main(Film,previous.shot_list)
