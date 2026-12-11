"""Offline native OpenGL renderer for the Three.js scene and its frame-accurate camera."""
import argparse
import json
import math
from pathlib import Path
import subprocess
import time

import moderngl as gl
import numpy as np
from PIL import Image, ImageDraw

from art import DURATION, FPS, FRAMES, make_controls, reflection_image, sky_image
from lettering import Lettering, ease

SOURCE=Path(__file__).resolve().parent
PROJECT=SOURCE.parent.parent
DATA=SOURCE.parent/'v1'/'data'
AUDIO=PROJECT/'music'/'张卡斯、洛天依 - 窗.mp3'
PREVIEW_START=67
PREVIEW_SECONDS=30


def prepare(work):
    if not (work/'bands.npy').is_file():make_controls(AUDIO,work)
    if not (work/'sky.png').is_file():sky_image().save(work/'sky.png')
    if not (work/'reflection.png').is_file():reflection_image().save(work/'reflection.png')


class Film:
    def __init__(self,work,w=1920,h=1080):
        self.w=w;self.h=h
        self.ctx=ctx=gl.create_standalone_context(require=330)
        print('GPU:',ctx.info['GL_RENDERER'],flush=True)
        self.lens=np.memmap(work/'lens.bin',dtype='<f4',mode='r').reshape(-1,35)
        self.bands=np.load(work/'bands.npy')
        with np.load(DATA/'motion.npz') as m:self.env=np.stack([m[k] for k in ('drums','bass','voice')],axis=1)
        rows=json.loads((DATA/'aligned.json').read_text('utf-8'))
        self.type=Lettering(ctx,rows)
        layout=json.loads((work/'scene.json').read_text())
        self.ranges=layout['ranges'];self.hinge=layout['hinge']
        def shader(name):return (SOURCE/name).read_text('utf-8')
        def screen(name):return ctx.program(vertex_shader=shader('fullscreen.vert'),fragment_shader=shader(name))
        self.world=ctx.program(vertex_shader=shader('world.vert'),fragment_shader=shader('world.frag'))
        self.pane=ctx.program(vertex_shader=shader('world.vert'),fragment_shader=shader('pane.frag'))
        self.sky=screen('sky.frag');self.finish=screen('finish.frag');self.pack=screen('pack.frag')
        self.vbo=ctx.buffer((work/'mesh.bin').read_bytes())
        self.world_vao=ctx.vertex_array(self.world,[(self.vbo,'3f 3f 3f 1f','pos','normal','color','material')])
        # Unused material and colour channels are optimized away for the transparent glass.
        self.pane_vao=ctx.vertex_array(self.pane,[(self.vbo,'3f 3f 12x 1f','pos','normal','material')])
        self.bake_room_shadows()
        dust_v="""#version 330
        in vec4 seed;uniform mat4 vp;uniform float clock,scale;out float strength;
        void main(){
            float ph=seed.w*6.283;vec3 p=seed.xyz;
            p+=vec3(.13*sin(ph+clock*.33),.102*cos(ph+clock*.27),.10*sin(ph+clock*.25));
            gl_Position=vp*vec4(p,1);
            gl_PointSize=clamp((2.7+seed.w*2.0)/max(.6,gl_Position.w),1.15,3.7)*scale;
            strength=(.17+.10*seed.w)*(.58+.42*cos(clock*.5+ph))*smoothstep(.05,.6,gl_Position.w);
        }"""
        dust_f="""#version 330
        in float strength;out vec4 outColor;void main(){float r=length(gl_PointCoord-.5);
        outColor=vec4(.98,.88,.71,strength*(1.-smoothstep(.13,.50,r)));}"""
        self.dust=ctx.program(vertex_shader=dust_v,fragment_shader=dust_f)
        rng=np.random.default_rng(1402);seeds=rng.uniform(size=(115,4)).astype('f4')
        seeds[:,:3]=seeds[:,:3]*[4.6,2.72,3.31]+[-2.45,.68,.10]
        self.dust_vao=ctx.vertex_array(self.dust,[(ctx.buffer(seeds.tobytes()),'4f','seed')])
        self.dust['scale']=w/1920
        quad=ctx.buffer(np.array([[-1,-1],[3,-1],[-1,3]],'f4').tobytes())
        self.sky_vao=ctx.vertex_array(self.sky,[(quad,'2f','p')])
        self.finish_vao=ctx.vertex_array(self.finish,[(quad,'2f','p')])
        self.pack_vao=ctx.vertex_array(self.pack,[(quad,'2f','p')])
        def load_texture(fn,mode,repeat=False):
            with Image.open(work/fn) as file:im=file.convert(mode)
            tx=ctx.texture(im.size,len(mode),im.tobytes(),alignment=1);tx.build_mipmaps()
            tx.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR);tx.repeat_x=repeat;tx.repeat_y=False
            return tx
        self.skytex=load_texture('sky.png','RGB',True);self.portrait=load_texture('reflection.png','RGBA')
        self.grain=ctx.texture((256,256),1,np.random.default_rng(1870).integers(0,256,(256,256),dtype='u1').tobytes())
        self.grain.filter=(gl.NEAREST,gl.NEAREST)
        self.sky['sky']=1;self.pane['portrait']=2
        self.world['hinge']=self.hinge;self.pane['hinge']=self.hinge
        self.finish['sceneTex']=0;self.finish['grain']=4;self.finish['dims']=(w,h)
        self.pack['src']=0;self.pack['size']=(w,h)
        self.ms=ctx.framebuffer([ctx.renderbuffer((w,h),4,samples=2)],ctx.depth_renderbuffer((w,h),samples=2))
        self.scenetex=ctx.texture((w,h),4);self.resolved=ctx.framebuffer([self.scenetex])
        self.finaltex=ctx.texture((w,h),4);self.final=ctx.framebuffer([self.finaltex])
        self.packed=ctx.framebuffer([ctx.texture((w//4,h*3//2),4)])
        ctx.blend_func=(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA)
        ctx.depth_func='<='
    def bake_room_shadows(self):
        ctx=self.ctx
        loc=np.array([-1.49,3.72,3.85]);focus=np.array([.21,1.12,.30])
        z=loc-focus;z/=np.linalg.norm(z)
        x=np.cross([0.,1.,0.],z);x/=np.linalg.norm(x)
        y=np.cross(z,x)
        view=np.eye(4);view[:3,:3]=np.vstack((x,y,z));view[:3,3]=-view[:3,:3]@loc
        f=1/math.tan(math.radians(98)/2);near,far=.17,14.
        proj=np.array([[f,0,0,0],[0,f,0,0],[0,0,(far+near)/(near-far),2*far*near/(near-far)],[0,0,-1,0]])
        vp=np.ascontiguousarray((proj@view).T,dtype='f4').tobytes()
        sh=ctx.program(vertex_shader='#version 330\nin vec3 pos;uniform mat4 lightVP;void main(){gl_Position=lightVP*vec4(pos,1);}',
                       fragment_shader='#version 330\nvoid main(){}')
        vao=ctx.vertex_array(sh,[(self.vbo,'3f 28x','pos')])
        self.cast=ctx.depth_texture((1536,1536));self.cast.compare_func=''
        self.cast.repeat_x=self.cast.repeat_y=False;self.cast.filter=(gl.NEAREST,gl.NEAREST)
        fbo=ctx.framebuffer(depth_attachment=self.cast);fbo.use();fbo.clear(depth=1)
        ctx.enable(gl.DEPTH_TEST);sh['lightVP'].write(vp)
        start,n=self.ranges['fixed'];vao.render(first=start,vertices=n)
        ctx.disable(gl.DEPTH_TEST)
        self.world['lightVP'].write(vp);self.world['cast']=5
        fbo.release();vao.release();sh.release()

    def draw(self,frame):
        t=frame/FPS;ctx=self.ctx; row=self.lens[frame]
        eye=tuple(row[32:].tolist()); vp=row[:16].tobytes()
        idx=min(len(self.env)-1,round(t*100));env=(t,*self.env[idx].tolist())
        angle=1.30*ease((t-93.433)/3.95)
        self.ms.use();ctx.viewport=(0,0,self.w,self.h)
        ctx.disable(gl.BLEND|gl.DEPTH_TEST)
        self.ms.clear(.11,.086,.15,1,depth=1)
        self.sky['inverseVP'].write(row[16:32].tobytes());self.sky['eye']=eye;self.sky['clock']=t;self.skytex.use(1);self.sky_vao.render()
        ctx.enable(gl.DEPTH_TEST);self.ms.depth_mask=True
        g=self.world;g['viewProj'].write(vp);g['eye']=eye;g['music']=env;g['angle']=0.
        self.cast.use(5);g['wind']=angle*.77*(.73+.27*math.sin(t*1.7))
        start,n=self.ranges['fixed'];self.world_vao.render(first=start,vertices=n)
        g['angle']=angle;start,n=self.ranges['leaf'];self.world_vao.render(first=start,vertices=n)
        p=self.pane;p['viewProj'].write(vp);p['eye']=eye;p['music']=env;p['angle']=angle
        p['wind']=0.;p['bands'].write(self.bands[frame].tobytes());self.portrait.use(2)
        ctx.enable(gl.BLEND);self.ms.depth_mask=False
        if t<122:
            ctx.enable(gl.PROGRAM_POINT_SIZE);self.dust['vp'].write(vp);self.dust['clock']=t
            self.dust_vao.render(mode=gl.POINTS);ctx.disable(gl.PROGRAM_POINT_SIZE)
        start,n=self.ranges['pane'];self.pane_vao.render(first=start,vertices=n)
        self.ms.depth_mask=True;ctx.disable(gl.BLEND|gl.DEPTH_TEST)
        ctx.copy_framebuffer(self.resolved,self.ms)
        self.final.use();self.scenetex.use(0);self.grain.use(4)
        fade=(.27+.73*ease(t/.58))*(1.-.90*ease((t-(DURATION-.48))/.48))
        self.finish['look']=(1.,self.type.side(t),fade,t);self.finish_vao.render()
        ctx.enable(gl.BLEND);self.type.draw(t);ctx.disable(gl.BLEND)
    def image(self,frame):
        self.draw(frame)
        return Image.frombytes('RGB',(self.w,self.h),self.final.read(components=3,alignment=1)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    def bytes(self,frame):
        self.draw(frame);self.packed.use();self.finaltex.use(0);self.pack_vao.render()
        return self.packed.read(components=4,alignment=1)


def board(work,destination):
    moments=[.95,4.2,15.6,26.6,44.0,53.5,61.6,70.9,71.91,72.84,78.4,86.0,
             92.4,94.64,99.8,109.5,117.7,122.5,130.,138.,144.4,147.55]
    film=Film(work,960,540)
    width,height=400,225
    out=Image.new('RGB',(width*4,(height+22)*math.ceil(len(moments)/4)),(31,26,40))
    draw=ImageDraw.Draw(out)
    for i,t in enumerate(moments):
        frame=round(t*FPS);pic=film.image(frame)
        x=i%4*width;y=i//4*(height+22)
        out.paste(pic.resize((width,height),Image.Resampling.LANCZOS),(x,y))
        draw.text((x+8,y+height+3),'%02d:%05.2f' % (t//60,t%60),fill=(223,214,191))
        if i in (3,8,11,13,19,20):pic.save(work/('check-%06.2f.jpg'%t),quality=94)
    out.save(destination,quality=92)


def encoder_options():
    probe=subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-f','lavfi','-i','color=size=1920x1080:rate=60',
                          '-frames:v','1','-c:v','h264_nvenc','-f','null','-'],capture_output=True)
    if probe.returncode==0:
        return ['-c:v','h264_nvenc','-preset','p5','-tune','hq','-rc','vbr','-cq','17','-b:v','13M','-maxrate','27M','-bufsize','40M']
    return ['-c:v','libx264','-preset','veryfast','-crf','17']


def movie(work,mode,destination):
    start=PREVIEW_START*FPS if mode=='preview' else 0
    count=PREVIEW_SECONDS*FPS if mode=='preview' else FRAMES
    film=Film(work)
    cmd=['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','yuv420p',
         '-video_size','1920x1080','-framerate',str(FPS),'-i','pipe:0']
    if start:cmd+=['-ss',str(start/FPS)]
    cmd+=['-i',str(AUDIO),'-map','0:v:0','-map','1:a:0']
    if mode=='preview':cmd+=['-t',str(PREVIEW_SECONDS)]
    cmd+=encoder_options()+['-g','120','-profile:v','high','-pix_fmt','yuv420p','-color_range','tv',
         '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','320k',
         '-ar','48000','-metadata','title=窗 · V2.1','-metadata','artist=张卡斯、洛天依',
         '-metadata','comment=原创音乐、原作PV：张卡斯；演唱：洛天依。二创三维影像 V2.1。',
         '-movflags','+faststart',str(destination)]
    log=work/('encoder-'+mode+'.log')
    with log.open('wb') as err:
        proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=err,bufsize=4*1024*1024)
        tick=time.monotonic()
        try:
            for j in range(count):
                proc.stdin.write(film.bytes(start+j))
                if j==0 or (j+1)%480==0:
                    print(f'{mode} {j+1}/{count}, {(j+1)/max(.01,time.monotonic()-tick):.1f} fps',flush=True)
            proc.stdin.close();code=proc.wait()
            if code:raise RuntimeError(log.read_text(errors='replace'))
        except BaseException:
            proc.kill();proc.wait()
            print(log.read_text(errors='replace')[-1500:],flush=True)
            raise


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('work',type=Path);parser.add_argument('mode',choices=['preview','full','board'])
    parser.add_argument('output',type=Path)
    args=parser.parse_args();prepare(args.work)
    if args.mode=='board':board(args.work,args.output)
    else:movie(args.work,args.mode,args.output)

if __name__=='__main__':main()
