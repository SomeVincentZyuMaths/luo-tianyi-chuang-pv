"""An English-labelled score with moving staves and a separate moonlit credit page."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys

import moderngl as gl
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from layout import LABELS, Lane, TrackLayout
from timeline import FPS, SONG_FRAMES, TAIL_FRAMES

spec = spec_from_file_location('window_score73',HERE.parent/'v7.3'/'film.py')
v73 = module_from_spec(spec)
spec.loader.exec_module(v73)
from folio import AMBER, BRIDGE, CURSOR, CYAN, FOOT, LEFT, LILAC, MINT, QUAD_VERTEX
from folio import QUIET, RIGHT, ROSE, SITE, WHITE, arch
from v6.subtitles import smooth


TRACK_INK = (CYAN, CYAN, AMBER, AMBER, ROSE, LILAC, AMBER, ROSE, CYAN, MINT)
CARD_LABELS = ('粉丝二创 MV','演唱 · 虚拟歌姬','作词 · 作曲 · 编曲','调校 · 混音 · 原版 PV',
               '主旋律 MIDI 扒谱','原作视频','曲谱出处')
CARD_DETAILS = ('B 站 UID 456255451', 'BV1r7et6PEgG', SITE)


class ScoreType(v73.ScoreType):
    faces = {**v73.ScoreType.faces,
             'title': (v73.FACES['echo'][0],183,620),
             'name': (v73.SMILEY,49,0), 'key': (v73.SMILEY,30,0),
             'source': (v73.SMILEY,29,0)}

    def __init__(self,ctx,entries,quad):
        entries = dict(entries, label=[*entries['label'],'Lead Melody','Harmony',*LABELS[1:]],
                       title=['窗'],name=['洛天依','张卡斯','木又寸'],key=CARD_LABELS,source=CARD_DETAILS)
        super().__init__(ctx,entries,quad)


class AdaptiveFolio(v73.WideFolio):
    atlas_class = ScoreType

    def paper_source(self):
        common = super().paper_source().split('void main()',1)[0]
        return common+(HERE/'lanes.glsl').read_text('utf8')

    def __init__(self,film,arrangement,voice,rows):
        super().__init__(film,arrangement,voice,rows)
        if self.count != SONG_FRAMES:
            raise ValueError('录音帧数与片尾剪辑点不一致')
        self.layout = TrackLayout(arrangement,voice)
        self.prepare_credits()

    def prepare_credits(self):
        self.card = self.ctx.program(vertex_shader=QUAD_VERTEX,fragment_shader=(HERE/'card.frag').read_text('utf8'))
        self.card['windowScene'] = 0
        self.card_surface = self.ctx.vertex_array(self.card,[(self.quad,'2f','corner')])
        self.card_image = None

    def note_y(self,note):
        center,height,_ = self.rows[Lane.PITCH]
        return center+(67.-note)/44.*(height-2.*min(18.,height*.17))

    def drum_row(self,lane,bridge):
        center,height,opacity = self.rows[Lane.KICK+lane]
        return center,max(.64,min(1.45,(height/40.)**.45)),opacity*smooth(height/22.)

    def track_label(self,text,center,color,opacity,scale=.91):
        if opacity<.012:
            return
        self.stroke(125.,center,135.,center,1.85,color,opacity*.87)
        self.add('label',text,151.,center,color,opacity*.97,scale=scale,align='left')

    def staff_labels(self,frame):
        axis_offset=arch(LEFT)
        center,height,_=self.rows[Lane.PITCH]
        lead,harmony=self.layout.melody[frame],self.layout.harmony[frame]
        opacity=self.layout.label_alpha[frame,Lane.PITCH]
        spread=min(23.,height*.18)
        self.track_label('Lead Melody',center+axis_offset-spread*harmony,CYAN,opacity*lead,.99)
        self.track_label('Harmony',center+axis_offset+spread*lead,AMBER,opacity*harmony,.99)
        if height>90.:
            for text,note in (('C3',48.),('C4',60.),('C5',72.)):
                self.add('mono',text,1793.,self.note_y(note)+arch(RIGHT),QUIET,opacity*.66,scale=.56)
        for lane in list(Lane)[1:]:
            self.track_label(LABELS[lane],self.rows[lane,0]+axis_offset,TRACK_INK[lane],
                             self.layout.label_alpha[frame,lane])

    def draw_lines(self):
        if self.lines:
            self.line_buffer.write(np.asarray(self.lines,'f4').tobytes())
            self.vao.render(instances=len(self.lines))
            self.lines.clear()

    def draw(self,film,t):
        frame=min(round(t*FPS),self.count-1)
        self.rows=self.layout.rows[frame]
        self.fade=smooth(t/.44)*smooth((film.score.duration-t)/.86)
        bridge=smooth((t-BRIDGE[0])/.85)*smooth((BRIDGE[1]-t)/.88)
        ctx=self.ctx
        ctx.copy_framebuffer(self.back,film.final)
        film.final.use()
        ctx.disable(gl.DEPTH_TEST|gl.BLEND)
        self.bg.use(0)
        self.level.use(6)
        self.bands.use(7)
        self.timbre.use(8)
        self.paper['clock'],self.paper['fade']=t,self.fade
        self.paper['lanes'].write(self.rows.tobytes())
        self.surface.render()
        ctx.enable(gl.BLEND)
        ctx.blend_func=(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA)
        self.melody(t,0.,self.layout.melody[frame],self.layout.harmony[frame])
        self.drums(t,0.,0.)
        self.spectrum(film,t,bridge)
        self.staff_labels(frame)
        tip=self.rows[0,0]-self.rows[0,1]*.5-3.
        present=float(self.rows[:,2].max())
        self.stroke(CURSOR-5.,tip-5.,CURSOR,tip,1.6,WHITE,present*.75)
        self.stroke(CURSOR,tip,CURSOR+5.,tip-5.,1.6,WHITE,present*.75)
        self.draw_lines()
        self.lyric(t)
        if t<self.starts[0]-.10 or BRIDGE[0]<t<BRIDGE[1]:
            self.titles(t,bridge)
        self.corners(t)
        self.text.draw()
        ctx.disable(gl.BLEND)

    def corners(self,t):
        self.add('label','窗　／　张卡斯 × 洛天依',132.,89.,WHITE,.84,scale=.92,align='left')
        self.add('mono','95 BPM',1737.,89.,WHITE,.84,scale=.86)
        self.add('label',FOOT,132.,1011.,QUIET,.90,scale=.82,align='left')

    def end_card(self,film,elapsed):
        ctx=self.ctx
        if self.card_image is None:
            # The credited window and moon are rendered cleanly from the project's own 3D set.
            v73.v72.WindowFilm.draw(film,round(13.55*FPS))
            self.card_image=ctx.texture((self.width,self.height),4)
            self.card_image.filter=(gl.LINEAR,gl.LINEAR)
            self.card_image.repeat_x=self.card_image.repeat_y=False
            snapshot=ctx.framebuffer([self.card_image])
            ctx.copy_framebuffer(snapshot,film.final)
            snapshot.release()
        film.final.use()
        ctx.disable(gl.DEPTH_TEST|gl.BLEND)
        self.card_image.use(0)
        self.card['elapsed']=elapsed
        self.card_surface.render()
        ctx.enable(gl.BLEND)
        ctx.blend_func=(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA)
        self.fade=smooth(elapsed/.30)
        self.stroke(146.,338.,793.,338.,.8,CYAN,.51,.18)
        self.stroke(146.,723.,793.,723.,.7,CYAN,.31,.15)
        self.draw_lines()
        paper=(.91,.95,1.)
        teal=(.62,.82,.91)
        def caption(role,text,x,y,ink,glow=.19):
            self.text.add(role,text,x,y,(*ink,self.fade),align='left',glow=glow)
        caption('title','窗',142.,213.,paper,.38)
        caption('key',CARD_LABELS[0],365.,272.,teal)
        caption('key',CARD_LABELS[1],148.,409.,teal)
        caption('name','洛天依',460.,406.,paper)
        caption('key',CARD_LABELS[2],148.,499.,teal)
        caption('key',CARD_LABELS[3],148.,539.,teal)
        caption('name','张卡斯',460.,516.,paper)
        caption('key',CARD_LABELS[4],148.,636.,teal)
        caption('name','木又寸',460.,623.,paper)
        caption('source',CARD_DETAILS[0],462.,674.,teal)
        caption('key',CARD_LABELS[5],148.,783.,teal)
        caption('source',CARD_DETAILS[1],351.,782.,paper)
        caption('key',CARD_LABELS[6],148.,846.,teal)
        caption('source',SITE,351.,845.,paper)
        self.text.draw()
        ctx.disable(gl.BLEND)


class Film(v73.Film):
    folio_class=AdaptiveFolio
    title='窗 · V7.4 窗前总谱'
    comment=v73.Film.comment+' V7.4. Adaptive instrument staves; five-second song and transcription credits.'
    tail_frames=TAIL_FRAMES
    extra_picture_checks=v73.Film.extra_picture_checks+(20.22,94.80,115.90,146.90,147.78,148.28,149.2,152.8)

    def draw(self,frame):
        if frame<self.score.count:
            super().draw(frame)
        else:
            self.folio.end_card(self,(frame-self.score.count)/FPS)


if __name__=='__main__':
    from publish import main
    main(Film)
