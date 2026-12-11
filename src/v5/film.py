"""Render the V5 travelling camera, hand-painted set and per-character typography."""
import argparse
from pathlib import Path
import subprocess
import sys
import time

import moderngl as gl
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from v5.camera import Camera, pack
from v5.lyrics import Lyrics, smooth
from v5.night import paint_sky
from v4.film import Film as WindowStudy, COLOR, FPS, AUDIO, encoder


SKY_VERTEX = """#version 330
in vec2 p;
void main(){gl_Position=vec4(p,1.,1.);}
"""


class Film(WindowStudy):
    title = '窗 · V5 穿窗'
    comment = '词曲、编曲、调校、混音 张卡斯 / 演唱 洛天依 / 原创三维窗景'

    def shader(self, name):
        if name == 'material.frag':
            room = super().shader(name).replace('void main()', 'void shadeRoom()', 1)
            return room + '\n' + (HERE / 'surfaces.glsl').read_text('utf-8')
        if name == 'finish.frag':
            room = super().shader(name).replace('uniform float clock;', 'uniform float clock, exposure;')
            return room.replace('color=vec4(c,1.);', 'color=vec4(c*exposure,1.);')
        local = HERE / name
        return local.read_text('utf-8') if local.is_file() else super().shader(name)

    def __init__(self, work, width=1920, height=1080):
        super().__init__(work, width, height)
        ctx = self.ctx
        self.camera = Camera()
        self.titles = Lyrics(ctx, self.text, self.camera)
        self.titles.program['viewport'] = (width,height)
        self.door_time = self.text.rows[17]['words'][1]['s']
        self.baked_angle = 0.
        self.room_fb = ctx.framebuffer(depth_attachment=self.room_depth)
        panorama = paint_sky()
        self.sky_tex = ctx.texture(panorama.size, 3, panorama.tobytes(), alignment=1)
        self.sky_tex.repeat_y = False
        self.sky_tex.build_mipmaps()
        self.sky_tex.filter = (gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR)
        tri = ctx.buffer(np.asarray([[-1,-1],[3,-1],[-1,3]], 'f4').tobytes())
        self.sky = ctx.program(vertex_shader=SKY_VERTEX, fragment_shader=self.shader('horizon.frag'))
        self.sky_vao = ctx.vertex_array(self.sky, [(tri,'2f','p')])
        self.sky['sky'], self.sky['paper'], self.sky['size'] = 6, 2, (width,height)
        self.spectrum = ctx.program(vertex_shader=self.shader('spectrum.vert'),
                                    fragment_shader=self.shader('spectrum.frag'))
        corners = ctx.buffer(np.asarray([(0,0),(1,0),(0,1),(0,1),(1,0),(1,1)],'f4').tobytes())
        self.levels = ctx.buffer(reserve=32*4, dynamic=True)
        self.spectrum_vao = ctx.vertex_array(self.spectrum, [(corners,'2f','corner'),
                                                            (self.levels,'1f /i','level')])
        self.spectrum['scene'], self.spectrum['size'] = 0, (width,height)

    def draw(self, frame):
        t = frame / FPS
        ctx = self.ctx
        pose = self.camera.sample(t)
        vp = pack(pose.vp)
        eye, offset = tuple(pose.eye), tuple(pose.offset)
        motion, strike = self.movement(frame)
        angle = .98*smooth((t-self.door_time)/1.42)
        self.shadow['doorAngle'] = angle
        if abs(self.baked_angle-angle) > .00001:
            self.bake_shadow(self.room_fb, self.key_vp, ('fixed','cloth'), (0.,0.,0.,0.))
            self.baked_angle = angle
        self.bake_shadow(self.sash_fb, self.sill_vp, ('sash',), motion)
        for program in (self.body, self.pane):
            program['vp'].write(vp)
            program['motion'], program['offset'], program['eye'] = motion, offset, eye
            program['doorAngle'] = angle
        self.ms.use()
        self.ms.depth_mask = True
        self.ms.clear(.12,.09,.16,1.,depth=1.)
        self.room_depth.use(4)
        self.sash_depth.use(5)
        self.paper.use(2)
        first, count = self.ranges['sash']
        self.body_vao.render(first=0,vertices=first+count)

        self.ms.depth_mask = False
        self.sky_tex.use(6)
        self.sky['inverseVP'].write(pack(np.linalg.inv(pose.vp)))
        self.sky['eye'], self.sky['offset'] = eye, offset
        self.sky_vao.render()
        ctx.enable(gl.BLEND | gl.PROGRAM_POINT_SIZE)
        self.dust['vp'].write(vp)
        self.dust['offset'], self.dust['clock'] = offset, t
        self.dust_vao.render(mode=gl.POINTS)
        self.pane['strike'] = strike
        first, count = self.ranges['glazing']
        self.pane_vao.render(first=first,vertices=count)
        self.ms.depth_mask = True
        ctx.disable(gl.BLEND | gl.PROGRAM_POINT_SIZE | gl.DEPTH_TEST)
        ctx.copy_framebuffer(self.resolved,self.ms)
        self.glow_fb.use()
        self.scene_tex.use(0)
        self.bloom_vao.render()
        self.final.use()
        self.glow_tex.use(1)
        exposure = smooth(t/.48)*smooth((self.score.duration-t)/1.05)
        self.finish['clock'], self.finish['exposure'] = t, exposure
        self.finish_vao.render()
        ctx.enable(gl.BLEND)
        self.titles.draw(t,pose,exposure)
        self.levels.write(self.score.bands[frame].tobytes())
        self.spectrum['opacity'] = .76*exposure*smooth((t-1.85)/.60)
        self.spectrum_vao.render(instances=32)
        ctx.disable(gl.BLEND)

    def encode(self, output):
        cuts = ','.join(str(sec) for sec in self.camera.starts[1:])
        cmd = ['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','yuv420p',
               '-video_size',f'{self.width}x{self.height}','-framerate',str(FPS),*COLOR,'-i','pipe:0',
               '-i',str(AUDIO),'-map','0:v:0','-map','1:a:0',*encoder(),'-g','120',
               '-force_key_frames',cuts,'-profile:v','high','-pix_fmt','yuv420p',*COLOR,
               '-c:a','aac','-b:a','320k','-ar','48000','-ac','2','-movflags','+faststart',
               '-metadata',f'title={self.title}','-metadata','artist=张卡斯、洛天依',
               '-metadata',f'comment={self.comment}',
               str(output)]
        proc = subprocess.Popen(cmd,stdin=subprocess.PIPE,bufsize=4*1024*1024)
        start = time.monotonic()
        try:
            for frame in range(self.score.count):
                proc.stdin.write(self.yuv(frame))
                if frame == 0 or (frame+1)%300 == 0:
                    fps = (frame+1)/max(.01,time.monotonic()-start)
                    print(f'{frame+1}/{self.score.count} frames, {fps:.1f} fps',flush=True)
            proc.stdin.close()
            if proc.wait():
                raise RuntimeError(f'FFmpeg failed to encode {self.title}')
        except BaseException:
            proc.kill()
            proc.wait()
            raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('work',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--frames',type=float,nargs='+',metavar='SECONDS',
                        help='Render one PNG, or several time-labelled PNGs to a directory.')
    args = parser.parse_args()
    film = Film(args.work)
    if args.frames:
        for t in args.frames:
            if not 0 <= t < film.score.duration:
                parser.error(f'{t} seconds falls outside the song')
            path = args.output if args.output.suffix.lower()=='.png' and len(args.frames)==1 else args.output/f'{t:07.3f}.png'
            path.parent.mkdir(parents=True,exist_ok=True)
            film.image(min(round(t*FPS),film.score.count-1)).save(path)
        return
    film.encode(args.output)
    from render import check_palette
    check_palette(film,args.output)


if __name__ == '__main__':
    main()
