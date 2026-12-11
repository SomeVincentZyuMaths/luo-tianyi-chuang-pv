import os,sys,json,math,bisect,subprocess,time,random
from pathlib import Path
from functools import lru_cache
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import moderngl as gl

DURATION=148.608979
FPS=30
NFR=math.ceil(DURATION*FPS)
# Time, scene, window center and half-size, daylight / figure / figure scale / ridgelines.
SHOTS=[
 (0.00,0,(1.238,.506,.376,.345),(.30,.91,1.02,0)),
 (7.18,0,(1.258,.510,.505,.415),(.095,.80,1.17,0)),
 (12.15,6,(.465,.439,.220,.0),(.0,.0,1.,.45)),
 (17.15,6,(.414,.446,.292,.0),(.0,.0,1.,.58)),
 (22.61,1,(.447,.512,.445,.423),(.92,1.,1.01,0)),
 (27.63,1,(.392,.530,.521,.502),(.82,1.,1.17,0)),
 (32.31,1,(.354,.558,.619,.669),(.90,1.,1.35,0)),
 (37.48,1,(.462,.497,.405,.438),(.63,.99,1.07,0)),
 (42.46,7,(1.292,.492,.365,.408),(.26,1.,.97,0)),
 (47.53,7,(1.226,.490,.486,.45),(.83,1.,1.02,0)),
 (52.13,1,(.89,.501,.421,.396),(.97,.06,1.0,0)),
 (55.08,2,(1.272,.499,.415,.381),(.16,.92,1.08,.69)),
 (60.25,8,(1.341,.647,.125,.0),(.055,.76,1.24,.82)),
 (65.27,0,(.457,.515,.506,.472),(.16,.91,1.25,0)),
 (70.25,7,(1.212,.506,.493,.453),(.08,1.,1.30,.20)),
 (75.68,4,(.996,.503,.685,.465),(.08,.28,1.15,.09)),
 (77.91,4,(.91,.52,0,0),(.0,.0,1.,.05)),
 (86.93,4,(.916,.553,.123,.215),(.81,.36,1.1,.33)),
 (92.56,3,(.64,.5,.97,0),(.0,.0,1.,0)),
 (98.03,3,(.616,.5,1.52,0),(.0,.0,1.,0)),
 (103.08,3,(.657,.5,.79,0),(.0,.0,1.,0)),
 (108.08,3,(.691,.5,1.12,0),(.0,.0,1.,0)),
 (113.24,2,(.708,.522,.119,.179),(.91,.0,1.,.89)),
 (115.76,8,(1.305,.614,.171,.0),(.29,.93,1.08,1.)),
 (120.72,2,(1.35,.483,.493,.449),(.13,.74,1.22,.90)),
 (125.84,6,(.511,.401,.264,.0),(.39,.88,1.13,1.)),
 (130.77,8,(.425,.645,.141,.0),(.23,.62,1.27,1.)),
 (135.97,5,(.462,.501,.414,.39),(.87,.91,1.00,0)),
 (140.89,5,(.466,.495,.336,.346),(.95,.65,.98,0)),
 (144.67,5,(.485,.495,.317,.302),(.96,.93,.99,0))]
TIMES=[v[0] for v in SHOTS]
CUTS=[(22.61,.30),(55.08,.33),(75.68,.20),(92.56,.17),(115.76,.29),(135.97,.26)]
SPLIT=[4,2,4,2,4,4,0,4,3,2,2,5,4,2,4,2,2,2,5,3,2,3,4,2,4,2,4,3]
LYR=json.loads(Path('aligned.json').read_text(encoding='utf8'))
LAYOUT=['L','L','R','R','R','R','R','R','R','L','L','L','L','L','R','L','V','V','V','V','V','V','L','L','R','R','R','R']
FONTS={'ser':('NotoSerifSC-VF.ttf',170,620), 'title':('NotoSerifSC-VF.ttf',300,840),
       'sans':('NotoSansSC-VF.ttf',100,490),'call':('LXGWWenKaiMono-Medium.ttf',132,None),
       'en':('georgiai.ttf',136,None)}
def smooth(a,b,x):
    y=max(0.,min(1.,(x-a)/(b-a)));return y*y*(3.-2.*y)
def mix(a,b,v):return a+(b-a)*v
def line_alpha(t,a,b,fade=.22):return smooth(a,a+fade,t)*(1.-smooth(b-fade,b,t))

class Typesetter:
    def __init__(self,ctx):
        self.ctx=ctx; self.glyph={}
        fixed='窗Window张卡斯洛天依演唱词曲编曲调校混音原及影像二创·、 /PV'
        lyrics=''.join(ln['text'] for ln in LYR)
        roles={'ser':set(lyrics+fixed),'title':set('窗'),'sans':set(lyrics+fixed),'call':set(lyrics),'en':set('Window')}
        atlasImage=Image.new('L',(4096,4096)); painter=ImageDraw.Draw(atlasImage)
        x=y=lineHeight=0
        for role,(file,fs,weight) in FONTS.items():
            f=ImageFont.truetype(str(Path('C:/Windows/Fonts')/file),fs)
            if weight: f.set_variation_by_axes([weight])
            for ch in sorted(roles[role]):
                if ch.isspace(): continue
                bbox=f.getbbox(ch,anchor='ls'); l,top,r,bottom=bbox
                pad=5; w=max(1,r-l)+2*pad;h=max(1,bottom-top)+2*pad
                if x+w+2>atlasImage.width:x=0;y+=lineHeight+2;lineHeight=0
                if y+h+2>atlasImage.height: raise ValueError('Text atlas exhausted')
                painter.text((x+pad-l,y+pad-top),ch,font=f,anchor='ls',fill=255)
                self.glyph[(role,ch)]=(x/atlasImage.width,y/atlasImage.height,w/atlasImage.width,h/atlasImage.height,l-pad,top-pad,w,h,float(f.getlength(ch))/fs)
                x+=w+2;lineHeight=max(lineHeight,h)
        self.tex=ctx.texture(atlasImage.size,1,atlasImage.tobytes(),alignment=1)
        self.tex.build_mipmaps();self.tex.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR);self.tex.use(7)
        self.prog=ctx.program(vertex_shader=Path('text.vert').read_text(),fragment_shader=Path('text.frag').read_text())
        self.prog['fonts']=7
        quad=ctx.buffer(np.array([[0,0],[1,0],[0,1],[0,1],[1,0],[1,1]],dtype='f4').tobytes())
        self.instances=ctx.buffer(reserve=20*4*250,dynamic=True)
        self.vao=ctx.vertex_array(self.prog,[(quad,'2f','in_pos'),(self.instances,'4f 4f 4f 4f 4f /i','box','atlas','base','lit','state')])
        self.commands=[]
    def add(self,role,ch,x,y,size,color,activeColor=None,wipe=-.2,sing=0,vertical=0):
        if ch.isspace():return size*(.48 if role in ('sans','en') else .8)
        g=self.glyph[(role,ch)]; scale=size/FONTS[role][1]; au,av,aw,ah,l,top,w,h,advance=g
        self.commands.append((x+l*scale,y+.87*size+top*scale,w*scale,h*scale,au,av,aw,ah,*color,*(activeColor or color),wipe,sing,vertical,0))
        return advance*size
    def string(self,txt,role,x,y,size,gap,color):
        for ch in txt:x+=self.add(role,ch,x,y,size,color)+gap
    def flush(self):
        if self.commands:
            a=np.array(self.commands,dtype='f4');self.instances.write(a.tobytes());self.vao.render(gl.TRIANGLES,vertices=6,instances=len(self.commands))
        self.commands=[]
    def title(self,t):
        if t<2.04:
            a=line_alpha(t,.005,2.04,.32)
            dy=(1-smooth(.02,.75,t))*11
            self.add('title','窗',170,266+dy,289,(.93,.887,.800,a))
            self.string('Window','en',342,535+dy,62,0,(.74,.85,.84,a))
        if t>144.52:
            a=line_alpha(t,144.52,DURATION-.19,.52);x=1064
            self.string('洛天依','ser',x+3,754,36,3,(.22,.158,.25,a))
            self.string('演唱','sans',x+151,766,24,4,(.354,.258,.31,a))
            self.string('张卡斯','ser',x+3,817,36,3,(.22,.158,.25,a))
            self.string('词曲、编曲、调校、混音及原 PV','sans',x+151,829,24,1.3,(.354,.258,.31,a))
    def lyric(self,idx,t,mode):
        line=LYR[idx]; ws=line['words']; position=LAYOUT[idx]
        nextStart=LYR[idx+1]['start'] if idx+1<len(LYR) else 144.7
        start=min(line['start'],ws[0]['s'])
        end=min(nextStart-.035,ws[-1]['e']+.63)
        if idx==27:end=148.04
        if t<start-.12 or t>end:return
        a=line_alpha(t,start-.12,end,.21)
        enter=1.-smooth(start-.12,start+.32,t)
        light=mode in (1,5)
        if light: small=(.315,.248,.300);main=(.259,.200,.284);active=(.459,.178,.215)
        elif mode==3:small=(.726,.663,.701);main=(.835,.784,.770);active=(1.,.831,.635)
        else:small=(.74,.765,.823);main=(.808,.826,.893);active=(1.,.909,.736)
        split=SPLIT[idx]; mainCount=len(ws)-split
        def group(inds,x,y,size,tracking,role,c,vert=False):
            for k in inds:
                w=ws[k]; upto=(ws[k+1]['s'] if k+1<len(ws) else w['e'])
                du=max(.07,min(upto-w['s'],max(.12,w['e']-w['s']+.105)))
                f=(t-w['s'])/du; wipe=-.12+1.24*smooth(0,1,f)
                anim=math.sin(math.pi*max(0,min(1,f))) if 0<=f<=1 else 0
                dx=enter*6. if vert else 0
                dy=enter*10.-2.6*anim
                step=self.add(role,w['c'],x+dx,y+dy,size,(*c,a),(*active,a),wipe,anim,int(vert))
                if vert:y+=size+tracking
                else:x+=step+tracking
        if position=='V':
            # Traditional column order. Short clauses are read from the right.
            big=79 if mainCount>3 else 98
            if idx in (18,21):
                group(range(split),1478,205,49,8,'sans',small,True)
                group(range(split,len(ws)),1301,284,big,10,'call',main,True)
            else:
                group(range(split),1464,287,54,9,'sans',small,True)
                group(range(split,len(ws)),1285,352,big,11,'call',main,True)
        else:
            x=150 if position=='L' else 1064
            if idx in (2,3,14,24,25):x=1070
            size={2:120,3:112,4:104,5:94,6:85,7:79}.get(mainCount,97)
            if split==0:
                group(range(len(ws)),x,480,90,8,'ser',main);return
            y=417 if idx in (0,1,12,13,22,23) else 404
            if idx in (9,10):y=427
            if idx in (26,27):y=424
            group(range(split),x+4,y-45,51,8,'sans' if idx not in (26,27) else 'call',small)
            group(range(split,len(ws)),x,y+52,size,7 if mainCount<6 else 5,'ser',main)

class Glass:
    def __init__(self,ctx):
        rng=np.random.default_rng(2918);hit=np.array([1.015,.464]);n=17
        angles=np.arange(n)*math.tau/n + rng.uniform(-.065,.065,n)
        rings=[]
        for k,radius in enumerate([.085,.214,.40,.653,.96,1.43]):
            ang=angles+rng.uniform(-.078,.078,n)
            rr=radius*rng.uniform(.76,1.20,n)
            rings.append(hit+np.stack([np.cos(ang)*rr,np.sin(ang)*rr*.86],axis=1))
        data=[]
        for i,current in enumerate(rings):
            for j in range(n):
                k=(j+1)%n
                polygon=np.array([hit,current[j],current[k]]) if i==0 else np.array([rings[i-1][j],current[j],current[k],rings[i-1][k]])
                center=polygon.mean(axis=0);props=rng.random(4)
                for f,p0 in enumerate(polygon):
                    p1=polygon[(f+1)%len(polygon)];vec=p1-p0
                    d=abs(vec[0]*(center[1]-p0[1])-vec[1]*(center[0]-p0[0]))/(np.linalg.norm(vec)+1.e-9)
                    for p,edge in ((center,d),(p0,0),(p1,0)):data.append([*p,*center,*props,edge])
        self.prog=ctx.program(vertex_shader=Path('glass.vert').read_text(),fragment_shader=Path('glass.frag').read_text())
        self.prog['skyTex']=0; self.prog['girlTex']=2
        vbo=ctx.buffer(np.array(data,dtype='f4').tobytes())
        self.vao=ctx.vertex_array(self.prog,[(vbo,'2f 2f 4f 1f','origin','center','props','edge')])
    def draw(self,t,beat):
        if 72.79<t<90.44:
            self.prog['clock']=t-72.79
            if 'beat' in self.prog:self.prog['beat']=beat
            self.vao.render()

class Film:
    def __init__(self,w=1920,h=1080):
        self.w=w;self.h=h;self.ctx=ctx=gl.create_standalone_context(require=330)
        self.fbo=ctx.simple_framebuffer((w,h),components=3);self.fbo.use()
        self.bg=ctx.program(vertex_shader=Path('bg.vert').read_text(),fragment_shader=Path('bg.frag').read_text())
        verts=np.array([[-1,-1],[3,-1],[-1,3]],dtype='f4')
        self.screen=ctx.vertex_array(self.bg,[(ctx.buffer(verts.tobytes()),'2f','in_pos')])
        self.texes=[]
        for i,(file,key,fmt) in enumerate([('sky.png','skyTex','RGB'),('room.jpg','roomTex','RGB'),('figure.png','girlTex','RGBA'),('ranges.png','ridgeTex','RGBA')]):
            im=Image.open(file).convert(fmt);tex=ctx.texture(im.size,len(fmt),im.tobytes(),alignment=1)
            tex.build_mipmaps();tex.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR);tex.repeat_x=tex.repeat_y=False
            tex.use(i);self.texes.append(tex);self.bg[key]=i
        noise=np.random.default_rng(865).integers(0,256,(256,256),dtype='u1');noiseTex=ctx.texture((256,256),1,noise.tobytes(),alignment=1)
        noiseTex.filter=(gl.NEAREST,gl.NEAREST);noiseTex.use(4);self.texes.append(noiseTex);self.bg['grainTex']=4
        moon=Image.open('moon.png').convert('L');mt=ctx.texture(moon.size,1,moon.tobytes(),alignment=1);mt.build_mipmaps();mt.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR);mt.repeat_x=mt.repeat_y=False;mt.use(5);self.texes.append(mt);self.bg['moonTex']=5
        self.type=Typesetter(ctx);self.glass=Glass(ctx)
        m=np.load('motion.npz');self.env={k:m[k] for k in ['drums','bass','voice']};self.period=float(m['period']);self.phase=float(m['phase'])
        self.starts=[l['start']-.13 for l in LYR]
        ctx.blend_func=(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA)
    def draw(self,t):
        g=self.bg;ctx=self.ctx;ctx.disable(gl.BLEND)
        i=max(0,bisect.bisect_right(TIMES,t)-1);start,mode,w,look=SHOTS[i]
        end=TIMES[i+1] if i<len(TIMES)-1 else DURATION
        f=min(1,max(0,(t-start)/(end-start)));s=smooth(0,1,f)
        cx,cy,hx,hy=w
        drift=1 if i%2==0 else -1
        if mode!=3:
            zoom=1.+(.045 if mode not in (4,5) else .029)*s*drift
            cx+=drift*(s-.5)*.020;cy+=(s-.5)*.012;hx*=zoom;hy*=zoom
        else:cx+=.008*(s-.5);hx*=1.+.055*s
        ei=min(int(t*100),len(self.env['bass'])-1)
        drum=float(self.env['drums'][ei]);bass=float(self.env['bass'][ei])
        beat=math.exp(-((t-self.phase)%self.period)/.137)
        # In the instrumental, the remaining lit pane contracts into the distance.
        if i==17:hy*=1.-.20*s;hx*=1.-.20*s
        lightLeak=0.
        for c,strength in CUTS:
            if c-.19<t<c+.35:lightLeak=max(lightLeak,strength*math.exp(-abs(t-c)/.105))
        if mode==3:
            op=.22+.61*smooth(92.7,94.85,t)-.55*smooth(95.46,97.38,t)+.39*smooth(98.0,102.,t)+.24*smooth(105.6,113.1,t)
        else:op=.65
        fade=.18+.82*smooth(0,.33,t)
        fade*=1.-.93*smooth(DURATION-.61,DURATION,t)
        g['mode']=mode;g['win']=(cx,cy,hx,hy);g['look']=look
        idx=bisect.bisect_right(self.starts,t)-1
        side=0 if 75.82<t<92.8 or 52.65<t<54.9 else (-1 if idx<0 or LAYOUT[idx]=='L' else 1)
        g['letterSide']=float(side)
        g['anim']=(s,t,drum,bass);g['optic']=(op,lightLeak,fade,i*.41)
        self.screen.render(gl.TRIANGLES)
        ctx.enable(gl.BLEND)
        self.glass.draw(t,beat)
        for j in range(max(0,idx-1),min(len(LYR),idx+1)):self.type.lyric(j,t,mode)
        self.type.title(t);self.type.flush()
    def get(self):return self.fbo.read(components=3,alignment=1)
    def preview(self,t):
        self.draw(t)
        return Image.frombytes('RGB',(self.w,self.h),self.get()).transpose(Image.Transpose.FLIP_TOP_BOTTOM)

def board():
    times=[.93,3.75,13.56,19.45,23.80,31.12,35.45,45.91,52.9,58.45,68.12,74.65,77.6,81.15,85.3,90.12,94.15,99.70,110.2,117.5,127.5,137.8,143.19,146.28]
    f=Film(960,540); out=Image.new('RGB',(4*400,6*246),(23,21,29));d=ImageDraw.Draw(out)
    for i,t in enumerate(times):
        im=f.preview(t);im.save(f'qa-{t:06.2f}.jpg',quality=94)
        im.thumbnail((400,225),Image.Resampling.LANCZOS);x=i%4*400;y=i//4*246;out.paste(im,(x,y));d.text((x+8,y+227),f'{t:.2f}',fill=(211,212,211))
    out.save('storyboard.jpg',quality=92)
def render():
    f=Film(); args=['ffmpeg','-hide_banner','-loglevel','warning','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{f.w}x{f.h}','-framerate',str(FPS),'-i','pipe:0','-i','netease.mp3','-map','0:v:0','-map','1:a:0','-vf','vflip,scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','h264_nvenc','-preset','p5','-tune','hq','-rc','vbr','-cq','18','-b:v','10M','-maxrate','19M','-bufsize','32M','-g','90','-profile:v','high','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','320k','-ar','48000','-movflags','+faststart','-metadata','title=窗 · 二创 MV','-metadata','artist=张卡斯、洛天依','-metadata','comment=二创影像，音乐及原PV：张卡斯；演唱：洛天依','final.mp4']
    with open('encoder.log','wb') as log:
        proc=subprocess.Popen(args,stdin=subprocess.PIPE,stderr=log,bufsize=6*1024*1024)
        tick=time.perf_counter()
        try:
            for i in range(NFR):
                f.draw(i/FPS);proc.stdin.write(f.get())
                if i%300==0:print(f'{i}/{NFR}  {i/FPS:.0f}s  {i/max(.1,time.perf_counter()-tick):.1f} fps',flush=True)
            proc.stdin.close();code=proc.wait()
            if code:raise RuntimeError(Path('encoder.log').read_text(errors='replace')[-1600:])
        except BaseException:
            proc.kill();proc.wait();raise
    print('Encoded all',NFR,'frames in',round(time.perf_counter()-tick,1),'seconds',flush=True)
if __name__=='__main__':
    if sys.argv[1]=='board':board()
    else:render()

