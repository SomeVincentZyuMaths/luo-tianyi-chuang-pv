"""Render the floating casement as a native 3-D scene and encode the music video."""
import argparse
import json
import math
from pathlib import Path
import subprocess
import time

import moderngl as gl
import numpy as np
from PIL import Image

from lettering import Lettering, ease
from model import HINGE_X, window_model
from score import AUDIO, DATA, FPS, SOURCE, Score


PREVIOUS = SOURCE.parent / 'v2.1'
SCREEN = """#version 330
in vec2 p;
void main(){gl_Position=vec4(p,0.,1.);}"""


def paper_tile():
    rng = np.random.default_rng(71356)
    fine = rng.integers(0, 256, (256,256), dtype='u1')
    # Crop the middle period after interpolation, preserving the seamless wrap.
    coarse = rng.integers(16, 240, (8,8), dtype='u1')
    tile = Image.fromarray(np.tile(coarse,(3,3))).resize((768,768), Image.Resampling.BICUBIC)
    return np.dstack((fine,np.asarray(tile)[256:512,256:512])).tobytes()


def rotation(yaw,pitch,roll):
    cy,sy = math.cos(yaw),math.sin(yaw)
    cx,sx = math.cos(pitch),math.sin(pitch)
    cz,sz = math.cos(roll),math.sin(roll)
    y = np.array(((cy,0,sy),(0,1,0),(-sy,0,cy)))
    x = np.array(((1,0,0),(0,cx,-sx),(0,sx,cx)))
    z = np.array(((cz,-sz,0),(sz,cz,0),(0,0,1)))
    return np.ascontiguousarray((z@x@y).T, dtype='f4').tobytes()


class Film:
    def __init__(self, width, height):
        self.width,self.height = width,height
        if width % 4 or height % 4:
            raise ValueError('The planar packing shader needs dimensions divisible by four')
        self.score = Score()
        self.ctx = ctx = gl.create_standalone_context(require=330)
        print(f'{ctx.info["GL_RENDERER"]}, {self.score.count} frames',flush=True)
        rows = json.loads((DATA/'aligned.json').read_text(encoding='utf-8'))
        self.collision = next(w['s'] for w in rows[15]['words'] if w['c']=='撞')
        self.open_on = next(w['s'] for w in rows[16]['words'] if w['c']=='开')
        self.text = Lettering(ctx,rows,self.score.duration)
        self.paper = ctx.texture((256,256),2,paper_tile())
        self.paper.filter = (gl.LINEAR, gl.LINEAR)
        read = lambda name: (SOURCE/name).read_text(encoding='utf-8')
        self.background = ctx.program(vertex_shader=SCREEN,fragment_shader=read('paper.frag'))
        self.paint = ctx.program(vertex_shader=read('model.vert'),fragment_shader=read('paint.frag'))
        self.veil = ctx.program(vertex_shader=SCREEN,fragment_shader=
                                '#version 330\nuniform float opacity;out vec4 color;'
                                'void main(){color=vec4(.105,.079,.155,opacity);}')
        self.pack = ctx.program(vertex_shader=SCREEN,fragment_shader=(PREVIOUS/'pack.frag').read_text('utf-8'))
        self.pack['src'] = 0
        self.pack['size'] = (width,height)
        self.paint['paper'] = self.background['paper'] = 2
        self.background['resolution'] = (width,height)
        self.paint['hinge'] = HINGE_X
        triangle = ctx.buffer(np.array([(-1,-1),(3,-1),(-1,3)],'f4').tobytes())
        def fullscreen(prog):
            return ctx.vertex_array(prog,[(triangle,'2f','p')])
        self.bg_vao,self.veil_vao,self.pack_vao = map(fullscreen,(self.background,self.veil,self.pack))
        opaque,pane = window_model()
        def geometry(data):
            vbo = ctx.buffer(data.tobytes())
            return ctx.vertex_array(self.paint,[(vbo,'3f 3f 3f 1f 1f','pos','normal','tint','part','material')])
        self.body,self.glass = geometry(opaque),geometry(pane)
        samples = min(4,ctx.max_samples)
        self.ms = ctx.framebuffer([ctx.renderbuffer((width,height),4,samples=samples)],
                                  ctx.depth_renderbuffer((width,height),samples=samples))
        self.texture = ctx.texture((width,height),4)
        self.resolved = ctx.framebuffer([self.texture])
        self.packed = ctx.framebuffer([ctx.texture((width//4,height*3//2),4)])
        ctx.blend_func = gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        ctx.depth_func = '<='

    def draw(self,frame):
        score,ctx = self.score,self.ctx
        t = frame/FPS
        hit,rock,bass = score.lift[frame],score.rock[frame],score.bass[frame]
        opened = ease((t-self.open_on)/2.16)
        dt = t-self.collision
        impact = math.sin(dt*32)*math.exp(-dt*4.7) if 0 <= dt < 1.8 else 0.
        solo = ease((t-75.76)/2)*ease((93.133-t)/2)
        yaw = -.395 + .110*math.sin(t*.28+.48) + .045*rock + solo*.085*math.sin(t*.67)
        pitch = .176 + .036*math.sin(t*.23+.6) + .038*hit
        roll = .023 + .014*math.sin(t*.38) + .074*rock + .104*impact
        angle = opened*1.26 + .018*hit + .105*impact
        if opened > 0:
            dt = max(0.,t-self.open_on-1.20)
            angle += .045*math.sin(dt*5.6)*math.exp(-dt*1.5)*opened
        center_x = 1412 + 4*math.sin(t*.24) + 6*rock + 14*impact
        center_y = 513 + 4*math.sin(t*.37) + 20*hit - 3*bass + 4*impact
        zoom = 194*(1 + .012*bass + .012*opened)
        self.ms.use()
        ctx.viewport = (0,0,self.width,self.height)
        ctx.disable(gl.DEPTH_TEST | gl.BLEND)
        self.ms.depth_mask = True
        self.ms.clear(.16,.12,.23,1.,depth=1)
        self.paper.use(2)
        self.background['score'] = (opened,float(score.flash[frame]))
        self.bg_vao.render()
        ctx.enable(gl.DEPTH_TEST)
        self.paint['tilt'].write(rotation(yaw,pitch,roll))
        self.paint['placement'] = (center_x,center_y,zoom)
        self.paint['opening'] = angle
        self.paint['music'] = (t,float(score.flash[frame]),opened)
        self.paint['rippleAge'] = t-self.collision
        self.paint['glazing'] = 0.
        self.body.render()
        ctx.enable(gl.BLEND)
        self.ms.depth_mask = False
        self.paint['glazing'] = 1.
        self.glass.render()
        self.ms.depth_mask = True
        ctx.disable(gl.DEPTH_TEST)
        self.text.draw(t,score.bands[frame],1.)
        veil = max(.65*(1-ease(t/.36)),ease((t-(score.duration-.77))/.70))
        if veil:
            self.veil['opacity'] = veil
            self.veil_vao.render()
        ctx.disable(gl.BLEND)
        ctx.copy_framebuffer(self.resolved,self.ms)

    def image(self,frame):
        self.draw(frame)
        raw = self.resolved.read(components=3,alignment=1)
        return Image.frombytes('RGB',(self.width,self.height),raw).transpose(Image.Transpose.FLIP_TOP_BOTTOM)

    def yuv(self,frame):
        self.draw(frame)
        self.packed.use()
        self.texture.use(0)
        self.pack_vao.render()
        return self.packed.read(components=4,alignment=1)


def encoder():
    probe = subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','color=size=1920x1080:rate=60',
                            '-frames:v','1','-c:v','h264_nvenc','-f','null','-'],capture_output=True)
    if probe.returncode == 0:
        return ['-c:v','h264_nvenc','-preset','p5','-tune','hq','-rc','vbr','-cq','17',
                '-b:v','12M','-maxrate','24M','-bufsize','36M']
    return ['-c:v','libx264','-preset','veryfast','-crf','17']


def movie(film,destination):
    # The packed input already contains limited-range BT.709 YUV.
    # Mark both ends so FFmpeg preserves the painted palette during encoding.
    color = ['-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709']
    cmd = ['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','yuv420p',
           '-video_size',f'{film.width}x{film.height}','-framerate',str(FPS),*color,'-i','pipe:0',
           '-i',str(AUDIO),'-map','0:v:0','-map','1:a:0',*encoder(),'-g','120','-profile:v','high',
           '-pix_fmt','yuv420p',*color,'-c:a','aac','-b:a','320k','-ar','48000','-metadata','title=窗 · V3',
           '-metadata','artist=张卡斯、洛天依','-metadata','comment=张卡斯 词曲；洛天依 演唱。原创窗景二创 PV。',
           '-movflags','+faststart',str(destination)]
    proc = subprocess.Popen(cmd,stdin=subprocess.PIPE,bufsize=4*1024*1024)
    start = time.monotonic()
    try:
        for i in range(film.score.count):
            proc.stdin.write(film.yuv(i))
            if i == 0 or (i+1)%600 == 0:
                print(f'{i+1}/{film.score.count}  {(i+1)/max(.01,time.monotonic()-start):.1f} fps',flush=True)
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError('FFmpeg could not encode the movie')
    except BaseException:
        proc.kill()
        proc.wait()
        raise


def check_palette(film,file,times=(4.3,95.1)):
    """Compare the encoded planes with the renderer before and after the sash opens."""
    pixels = film.width * film.height
    cuts = (pixels, pixels+pixels//4)
    for seconds in times:
        frame = round(seconds*FPS)
        reference = film.yuv(frame)
        decoded = subprocess.check_output(['ffmpeg','-nostdin','-v','error','-ss',f'{frame/FPS:.6f}',
                                           '-i',str(file),'-frames:v','1','-an','-pix_fmt','yuv420p',
                                           '-f','rawvideo','pipe:1'])
        if len(decoded) != len(reference):
            raise ValueError(f'Incomplete decoded frame at {seconds}')
        diff = np.frombuffer(decoded,'u1').astype('i2') - np.frombuffer(reference,'u1')
        planes = np.split(diff,cuts)
        bias = [round(float(p.mean()),3) for p in planes]
        error = [round(float(np.abs(p).mean()),3) for p in planes]
        if max(map(abs,bias)) > 1.25 or max(error) > 3.0:
            raise ValueError(f'Palette mismatch at {seconds:.2f}s: {bias=}, {error=}')
        print(f'{seconds:.2f}s: Y/U/V mean bias {bias}, mean absolute error {error}', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    action = parser.add_mutually_exclusive_group()
    action.add_argument('--frame',type=float,help='Save one frame at this time in seconds')
    action.add_argument('--check-picture',action='store_true',help='Compare a finished video with the render')
    args = parser.parse_args()
    film = Film(1920,1080)
    if args.check_picture:
        check_palette(film,args.output)
    elif args.frame is None:
        movie(film,args.output)
        check_palette(film,args.output)
    else:
        frame = max(0,min(round(args.frame*FPS),film.score.count-1))
        film.image(frame).save(args.output)


if __name__ == '__main__':
    main()
