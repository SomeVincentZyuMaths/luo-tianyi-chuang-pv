"""Render the three original-time excerpts of the V4 window study."""
import argparse
import json
import math
from pathlib import Path
import subprocess
import sys
import time

import moderngl as gl
import numpy as np
from PIL import Image

SOURCE = Path(__file__).resolve().parent
sys.path.insert(0, str(SOURCE.parent / 'v3'))
from lettering import Lettering, ease
from render import encoder, paper_tile, SCREEN
from score import AUDIO, DATA, FPS, Score

STARTS = (50, 70, 92)
SHOT = 4
COUNT = len(STARTS) * SHOT * FPS
COLOR = ['-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709']
POSITION = (.448, .052)
KEY = (-1.70, 1.91, -.91)

BLOOM = """#version 330
uniform sampler2D scene;
uniform vec2 size;
out vec4 color;
vec3 bright(vec2 uv){
    vec3 c=texture(scene,uv).rgb;
    float l=dot(c,vec3(.213,.715,.072));
    return c*smoothstep(.55,.89,l);
}
void main(){
    vec2 uv=gl_FragCoord.xy/size, dx=vec2(1.05/size.x,0.);
    vec3 c=.20*bright(uv);
    for(int i=1;i<=5;i++){
        float w=exp(-float(i*i)/8.0)*.20;
        c+=w*(bright(uv+float(i)*dx)+bright(uv-float(i)*dx));
    }
    color=vec4(c,1.);
}"""
DUST_V = """#version 330
in vec4 seed;
uniform mat4 vp;
uniform vec2 offset;
uniform float clock, scale;
out float strength;
void main(){
    float phase=seed.w*6.283;
    vec3 p=seed.xyz+vec3(.061*sin(clock*.55+phase),.042*cos(clock*.44+phase),.034*sin(clock*.63-phase));
    gl_Position=vp*vec4(p,1.);
    gl_Position.xy+=offset*gl_Position.w;
    gl_PointSize=scale*(1.4+2.1*seed.w);
    strength=(.12+.16*seed.w)*(.65+.35*sin(phase+clock*.60));
}"""
DUST_F = """#version 330
in float strength;
out vec4 color;
void main(){
    vec2 p=gl_PointCoord-.5;
    color=vec4(1.,.944,.792,strength*(1.-smoothstep(.12,.50,length(p))));
}"""


def source_frame(frame):
    index, offset = divmod(frame, SHOT * FPS)
    return STARTS[index] * FPS + offset


def light_matrix(eye, target, fov):
    eye = np.asarray(eye, dtype=float)
    back = eye - np.asarray(target)
    back /= np.linalg.norm(back)
    right = np.cross((0., 1., 0.), back)
    right /= np.linalg.norm(right)
    view = np.eye(4)
    view[:3, :3] = np.stack((right, np.cross(back, right), back))
    view[:3, 3] = -view[:3, :3] @ eye
    cot = 1 / math.tan(math.radians(fov) / 2)
    near, far = .15, 11.
    proj = np.array([[cot,0,0,0],[0,cot,0,0],
                     [0,0,(far+near)/(near-far),2*far*near/(near-far)],[0,0,-1,0]])
    return np.ascontiguousarray((proj @ view).T, dtype='f4').tobytes()


class Film:
    shadow_sizes = (1536, 1024)
    sample_count = 4
    scene_format = 'f1'

    def make_lettering(self, ctx, rows, duration):
        return Lettering(ctx, rows, duration)

    def shader(self, name):
        return (SOURCE/name).read_text('utf-8')

    def __init__(self, work, width=1920, height=1080):
        self.width, self.height = width, height
        if width % 4 or height % 4:
            raise ValueError('The planar packing shader needs dimensions divisible by four')
        self.ctx = ctx = gl.create_standalone_context(require=330)
        print(ctx.info['GL_RENDERER'], flush=True)
        self.score = Score()
        rows = json.loads((DATA/'aligned.json').read_text('utf-8'))
        self.collision = next(w['s'] for w in rows[15]['words'] if w['c']=='撞')
        self.open_on = next(w['s'] for w in rows[16]['words'] if w['c']=='开')
        self.text = self.make_lettering(ctx, rows, self.score.duration)
        model = json.loads((work/'room.json').read_text('utf-8'))
        self.ranges = model['ranges']
        self.vp = np.asarray(model['vp'], dtype='f4').tobytes()
        self.key_vp = light_matrix(KEY, (-.10,-.37,-2.68), 118.)
        self.sill_vp = light_matrix((-1.46,2.29,-2.85), (.20,-.91,.27), 75.)
        self.mesh = ctx.buffer((work/'room.bin').read_bytes())
        self.paper = ctx.texture((256,256), 2, paper_tile())
        self.paper.build_mipmaps()
        self.paper.filter = (gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR)
        self.paper.use(2)
        shader = self.shader
        vertex = shader('room.vert')
        self.body = ctx.program(vertex_shader=vertex, fragment_shader=shader('material.frag'))
        self.pane = ctx.program(vertex_shader=vertex, fragment_shader=shader('glass.frag'))
        self.shadow = ctx.program(vertex_shader=vertex, fragment_shader='#version 330\nvoid main(){}')
        def geometry(program):
            return ctx.vertex_array(program, [(self.mesh,'3f 3f 3f 2f 1f 1f','pos','normal',
                'tint','coord','material','part')], skip_errors=True)
        self.body_vao, self.pane_vao, self.shadow_vao = map(geometry, (self.body,self.pane,self.shadow))
        for prog in (self.body,self.pane,self.shadow):
            prog['hinge'] = model['hinge']
        for prog in (self.body,self.pane):
            prog['vp'].write(self.vp)
            prog['offset'] = POSITION
            prog['eye'] = model['eye']
        self.body['keyVP'].write(self.key_vp)
        self.body['sillVP'].write(self.sill_vp)
        self.body['keyPos'] = KEY
        self.body['paper'], self.body['roomShadow'], self.body['sashShadow'] = 2,4,5
        self.shadow['offset'] = (0.,0.)
        def shadow_target(size):
            tex = ctx.depth_texture((size,size))
            tex.compare_func = '<='
            tex.repeat_x = tex.repeat_y = False
            tex.filter = (gl.LINEAR, gl.LINEAR)
            return tex, ctx.framebuffer(depth_attachment=tex)
        self.room_depth, room_fb = shadow_target(self.shadow_sizes[0])
        self.sash_depth, self.sash_fb = shadow_target(self.shadow_sizes[1])
        self.bake_shadow(room_fb,self.key_vp,('fixed','cloth'),(0.,0.,0.,0.))
        room_fb.release()
        self.dust = ctx.program(vertex_shader=DUST_V, fragment_shader=DUST_F)
        seeds = np.random.default_rng(4621).uniform(size=(89,4)).astype('f4')
        seeds[:,:3] = seeds[:,:3]*[4.4,2.94,1.80]+[-2.2,-1.30,-2.38]
        self.dust_vao = ctx.vertex_array(self.dust,[(ctx.buffer(seeds.tobytes()),'4f','seed')])
        self.dust['vp'].write(self.vp)
        self.dust['offset'], self.dust['scale'] = POSITION, width/1920
        self.bloom = ctx.program(vertex_shader=SCREEN, fragment_shader=BLOOM)
        self.finish = ctx.program(vertex_shader=SCREEN, fragment_shader=shader('finish.frag'))
        pack_src = (SOURCE.parent/'v2.1'/'pack.frag').read_text('utf-8')
        self.pack = ctx.program(vertex_shader=SCREEN, fragment_shader=pack_src)
        triangle = ctx.buffer(np.array([[-1,-1],[3,-1],[-1,3]],'f4').tobytes())
        self.bloom_vao,self.finish_vao,self.pack_vao = [
            ctx.vertex_array(prog,[(triangle,'2f','p')]) for prog in (self.bloom,self.finish,self.pack)]
        self.bloom_size = width//4, height//4
        self.bloom['scene'], self.bloom['size'] = 0, self.bloom_size
        self.finish['scene'], self.finish['bloom'], self.finish['paper'] = 0, 1, 2
        self.finish['size'] = (width,height)
        self.pack['src'], self.pack['size'] = 0, (width,height)
        samples = min(self.sample_count,ctx.max_samples)
        self.ms = ctx.framebuffer([ctx.renderbuffer((width,height),4,samples=samples,dtype=self.scene_format)],
                                  ctx.depth_renderbuffer((width,height),samples=samples))
        def target(size,dtype='f1'):
            tex = ctx.texture(size,4,dtype=dtype)
            tex.repeat_x = tex.repeat_y = False
            tex.filter = (gl.LINEAR, gl.LINEAR)
            return tex, ctx.framebuffer([tex])
        self.scene_tex,self.resolved = target((width,height),self.scene_format)
        self.glow_tex,self.glow_fb = target(self.bloom_size,self.scene_format)
        self.final_tex,self.final = target((width,height))
        self.packed = ctx.framebuffer([ctx.texture((width//4,height*3//2),4)])
        ctx.blend_func = (gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA)
        ctx.depth_func = '<='

    def bake_shadow(self, fb, lens, groups, motion):
        fb.use()
        fb.depth_mask = True
        fb.clear(depth=1)
        self.ctx.enable(gl.DEPTH_TEST)
        self.ctx.disable(gl.BLEND)
        self.shadow['vp'].write(lens)
        self.shadow['motion'] = motion
        for name in groups:
            first, count = self.ranges[name]
            self.shadow_vao.render(first=first, vertices=count)

    def movement(self, frame):
        t = frame / FPS
        dt = t-self.collision
        decay = math.exp(-4.2*dt) if 0 <= dt < 2. else 0.
        bounce = decay*math.sin(29.*dt)
        open_dt = max(0.,t-self.open_on)
        opened = ease(open_dt/1.55)
        settle = max(0.,open_dt-1.30)
        angle = 1.10*opened + .041*math.sin(6.2*settle)*math.exp(-3*settle)
        beat = self.score.rock[frame] if frame < self.score.count else 0.
        angle += .026*beat+.155*bounce
        flex = -.017*beat-.039*bounce
        delayed_frame = max(0,frame-7)
        delayed = self.score.lift[delayed_frame] if delayed_frame < self.score.count else 0.
        tail = max(0.,dt-.10)
        aftershock = .064*math.sin(tail*12.5)*math.exp(-3.5*tail)
        air = .022*delayed + aftershock + .092*opened + .10*math.sin(open_dt*3.3)*opened*math.exp(-.9*open_dt)
        return (angle, flex, air, t), (dt, bounce, decay)

    def draw(self, frame):
        ctx = self.ctx
        motion,strike = self.movement(frame)
        self.bake_shadow(self.sash_fb,self.sill_vp,('sash',),motion)
        self.ms.use()
        self.ms.depth_mask = True
        self.ms.clear(.13,.10,.18,1.,depth=1.)
        self.room_depth.use(4)
        self.sash_depth.use(5)
        self.paper.use(2)
        self.body['motion'] = motion
        first, sash_count = self.ranges['sash']
        self.body_vao.render(first=0, vertices=first+sash_count)
        ctx.enable(gl.BLEND | gl.PROGRAM_POINT_SIZE)
        self.ms.depth_mask = False
        self.dust['clock'] = motion[3]
        self.dust_vao.render(mode=gl.POINTS)
        self.pane['motion'], self.pane['strike'] = motion, strike
        first,count = self.ranges['glazing']
        self.pane_vao.render(first=first, vertices=count)
        self.ms.depth_mask = True
        ctx.disable(gl.BLEND | gl.PROGRAM_POINT_SIZE | gl.DEPTH_TEST)
        ctx.copy_framebuffer(self.resolved,self.ms)
        self.glow_fb.use()
        self.scene_tex.use(0)
        self.bloom_vao.render()
        self.final.use()
        self.glow_tex.use(1)
        self.finish['clock'] = motion[3]
        self.finish_vao.render()
        ctx.enable(gl.BLEND)
        self.text.draw(motion[3],self.score.bands[frame],1.)
        ctx.disable(gl.BLEND)

    def image(self, frame):
        self.draw(frame)
        raw = self.final.read(components=3,alignment=1)
        return Image.frombytes('RGB',(self.width,self.height),raw).transpose(Image.Transpose.FLIP_TOP_BOTTOM)

    def yuv(self, frame):
        self.draw(frame)
        self.packed.use()
        self.final_tex.use(0)
        self.pack_vao.render()
        return self.packed.read(components=4,alignment=1)


def encode(film, output):
    # Cut the decoded song at exact sample indices. Five-ms edge ramps suppress splice clicks.
    rate = 48000
    graph = ['[1:a]aresample=48000,asplit=3[a0][a1][a2]']
    for i,start in enumerate(STARTS):
        graph.append(f'[a{i}]atrim=start_sample={start*rate}:end_sample={(start+SHOT)*rate},'
                     f'asetpts=PTS-STARTPTS,afade=t=in:d=0.005,afade=t=out:st=3.995:d=0.005[s{i}]')
    graph.append('[s0][s1][s2]concat=n=3:v=0:a=1[music]')
    cmd = ['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','yuv420p',
           '-video_size',f'{film.width}x{film.height}','-framerate',str(FPS),*COLOR,'-i','pipe:0',
           '-i',str(AUDIO),'-filter_complex',';'.join(graph),'-map','0:v:0','-map','[music]',
           *encoder(),'-g','120','-force_key_frames','4,8','-profile:v','high','-pix_fmt','yuv420p',
           *COLOR,'-c:a','aac','-b:a','320k','-ar',str(rate),'-ac','2','-movflags','+faststart',
           '-metadata','title=窗 · V4 暖窗、撞窗与开窗','-metadata','artist=张卡斯、洛天依',str(output)]
    proc = subprocess.Popen(cmd,stdin=subprocess.PIPE,bufsize=4*1024*1024)
    start_time = time.monotonic()
    try:
        for i in range(COUNT):
            proc.stdin.write(film.yuv(source_frame(i)))
            if i == 0 or (i+1)%120 == 0:
                print(f'{i+1}/{COUNT} frames, {time.monotonic()-start_time:.1f}s',flush=True)
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError('FFmpeg failed to encode the preview')
    except BaseException:
        proc.kill()
        proc.wait()
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('work',type=Path)
    parser.add_argument('output',type=Path)
    action = parser.add_mutually_exclusive_group()
    action.add_argument('--frame',type=float,help='Original song time in seconds, output PNG')
    action.add_argument('--proofs',action='store_true',help='Render closed, impact and open states to a directory')
    action.add_argument('--verify',action='store_true')
    args = parser.parse_args()
    film = Film(args.work)
    if args.frame is not None:
        if not 0 <= args.frame < film.score.duration:
            parser.error('Frame time falls outside the song')
        film.image(round(args.frame*FPS)).save(args.output)
    elif args.proofs:
        for name,sec in [('closed',52.3),('struck',film.collision+.085),('open',95.37)]:
            film.image(round(sec*FPS)).save(args.output/(name+'.png'))
    else:
        from preview_check import verify
        if not args.verify:
            encode(film,args.output)
        verify(film,args.output,STARTS,SHOT,FPS,source_frame)


if __name__=='__main__':
    main()
