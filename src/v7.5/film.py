"""A moving score with printed sources and one continuous return through the window."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import moderngl as gl

HERE = Path(__file__).resolve().parent
spec = spec_from_file_location('window_score74', HERE.parent/'v7.4'/'film.py')
v74 = module_from_spec(spec)
spec.loader.exec_module(v74)

from coda import RETURN_SHOT, ReturnCut
from folio import CREDIT, CYAN, HANDLE, LEFT, QUAD_VERTEX, RIGHT, WHITE
from score_type import FACES
from timeline import FPS, SONG_FRAMES
from v6.subtitles import smooth
from v7.film import Film as WindowFilm

PV_URL = 'https://www.bilibili.com/video/BV1r7et6PEgG/'
MIDI_URL = 'https://www.midishow.com/midi/262236.html'
PV_BYLINE = '原版 PV　张卡斯 × 洛天依'
MIDI_BYLINE = '主旋律 MIDI 扒谱　木又寸'
SONG_END = SONG_FRAMES / FPS


class ScoreType(v74.ScoreType):
    faces = {**v74.ScoreType.faces, 'url': (FACES['mono'][0], 29, 0)}

    def __init__(self, ctx, entries, quad):
        entries = dict(entries, label=[*entries['label'], PV_BYLINE, MIDI_BYLINE],
                       url=[PV_URL, MIDI_URL])
        super().__init__(ctx, entries, quad)


class WindowFolio(v74.AdaptiveFolio):
    atlas_class = ScoreType
    author_uid = None

    @staticmethod
    def note_opacity(x):
        # With 203 pixels per second of score travel, each edge lasts about 3/4 second.
        return smooth((x-LEFT)/150.) * smooth((RIGHT-x)/170.)

    def prepare_credits(self):
        self.scrim = self.ctx.program(vertex_shader=QUAD_VERTEX,
                                      fragment_shader=(HERE/'credits.frag').read_text('utf8'))
        self.scrim_surface = self.ctx.vertex_array(self.scrim, [(self.quad,'2f','corner')])

    def titles(self, t, bridge):
        if 77.4 < t < 87.0:
            opacity = smooth((t-77.4)/.4)*smooth((87.-t)/.4)
            self.add('credit', CREDIT, 960., 225., WHITE, opacity, glow=.90)
            self.add('label', HANDLE, 960., 355., CYAN, opacity*.95, scale=1.00)
        else:
            super().titles(t, bridge)

    def print_text(self, role, text, x, y, color, alpha=1., scale=1.):
        if alpha <= .002:
            return
        self.text.add(role,text,x+.9,y+1.6,(.027,.034,.061,.83*alpha),
                      scale=scale,align='left',glow=.32)
        self.text.add(role,text,x,y,(*color,alpha),scale=scale,align='left',glow=.22)

    def corners(self, t):
        self.scrim['credits'] = smooth((t-SONG_END)/.52)
        self.scrim_surface.render()
        paper = (.95,.97,1.)
        ice = (.75,.88,.95)
        self.print_text('label',PV_BYLINE,128.,51.,ice,.97,.81)
        self.print_text('url',PV_URL,128.,86.,paper,1.,.94)
        self.print_text('label',MIDI_BYLINE,128.,988.,ice,.97,.81)
        self.print_text('url',MIDI_URL,128.,1023.,paper,1.,.94)
        if t < SONG_END:
            self.add('mono','95 BPM',1737.,89.,WHITE,.84,scale=.86)

    def end_card(self, film, elapsed):
        film.final.use()
        self.ctx.disable(gl.DEPTH_TEST)
        self.ctx.enable(gl.BLEND)
        self.ctx.blend_func = (gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA)
        self.corners(SONG_END + elapsed)
        self.fade = smooth(elapsed/.52)
        blue = (.73,.86,.93)
        paper = (.97,.98,1.)
        self.stroke(130.,415.,712.,415.,.9,blue,.66,.24)
        self.stroke(130.,775.,712.,775.,.7,blue,.45,.18)
        self.draw_lines()
        labels = v74.CARD_LABELS
        for role,text,x,y,ink,scale in (
                ('title','窗',124.,302.,paper,.96),
                ('key',labels[0],339.,358.,blue,.94),
                ('key',labels[1],130.,475.,blue,1.),
                ('name','洛天依',471.,474.,paper,1.),
                ('key',labels[2],130.,565.,blue,1.),
                ('key',labels[3],130.,602.,blue,1.),
                ('name','张卡斯',471.,581.,paper,1.),
                ('key',labels[4],130.,690.,blue,1.),
                ('name','木又寸',471.,684.,paper,1.),
                ('source',v74.CARD_DETAILS[0],473.,735.,blue,.94)):
            self.print_text(role,text,x,y,ink,self.fade,scale)
        if self.author_uid:
            self.print_text('uid',self.author_uid,473.,630.,blue,self.fade,.90)
        self.text.draw()
        self.ctx.disable(gl.BLEND)


class Film(v74.Film):
    title = '窗 · V7.5 窗前总谱'
    comment = (v74.Film.comment+' V7.5. Unbroken return through the casement, printed sources, '
               'and feathered syllables. Original PV: '+PV_URL)
    folio_class = WindowFolio
    edit = staticmethod(ReturnCut)
    extra_picture_checks = v74.Film.extra_picture_checks + (144.5,147.25,148.60,148.62,149.52,150.62,153.58)

    def room_exposure(self, t):
        return smooth(t/.45)

    def moon_radius(self, pose):
        return .029 if pose.segment == RETURN_SHOT else super().moon_radius(pose)

    def draw(self, frame):
        WindowFilm.draw(self, frame)
        if frame < self.score.count:
            self.folio.draw(self, frame/FPS)
        else:
            self.folio.end_card(self, (frame-self.score.count)/FPS)


if __name__ == '__main__':
    from publish import main
    main(Film)
