"""A wider glass spectrum and Smiley Sans score annotations for the window film."""
import hashlib
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent/'v7.2'
sys.path[:0] = [str(PREVIOUS),str(HERE.parent)]
spec = spec_from_file_location('window_score72',PREVIOUS/'film.py')
v72 = module_from_spec(spec)
spec.loader.exec_module(v72)
from folio import CREDIT, FOOT, HANDLE, ORIGINAL, SITE, Folio
from score_type import FACES, SMILEY, TypeAtlas
from v4.film import AUDIO, FPS


class ScoreType(TypeAtlas):
    # Use native-size outlines of the same oblique face as the main sung words.
    faces = {**FACES,'label':(SMILEY,31,0),'note':(SMILEY,33,0),'mono':(SMILEY,33,0)}


class WideFolio(Folio):
    atlas_class = ScoreType

    def __init__(self, film, arrangement, voice, rows):
        super().__init__(film, arrangement, voice, rows)
        with np.load(HERE/'data/spectrum.npz') as recording:
            self.levels = recording['levels'].astype('f4')
            edges = recording['edges']
            if (self.levels.shape!=(self.count,96) or len(edges)!=97 or
                    not np.all(np.diff(edges)>0) or not np.allclose(edges[[0,-1]],[25.,20000.]) or
                    int(recording['fps'])!=FPS or str(recording['audio_sha'])!=hashlib.sha256(AUDIO.read_bytes()).hexdigest()):
                raise ValueError('V7.3 频谱与音源、帧率或频带不匹配')
        u = np.linspace(-1.,1.,96)
        self.bar_x = 960.+(np.arange(96)-47.5)*14.
        self.bar_y = 385.-9.*u*u
        self.bar_travel = 103.-10.*u*u
        pigments = np.array([[.51,.84,1.],[.69,.94,.94],[.83,.77,1.]])
        self.bar_ink = np.column_stack([np.interp(u,[-1.,0.,1.],column) for column in pigments.T])

    def add(self, role, text, x, y, color, alpha=1., **style):
        if role=='hero':
            y-=36.
        elif role=='echo':
            y-=58.
        elif role=='credit':
            y-=57. if text==CREDIT else 31.
        if text==SITE:
            y-=65.
        elif text==HANDLE:
            y-=75.
        elif text==ORIGINAL:
            y-=64.
        elif text==FOOT:
            y-=20.
        if role in ('note','label','mono'):
            if role=='note':
                y-=3.
            # A cool shadow keeps narrow luminous strokes printable on the cream wall.
            shadow=dict(style,glow=.16)
            super().add(role,text,x+.65,y+1.45,(.032,.045,.093),alpha*.60,**shadow)
            style['glow']=max(style.get('glow',0.),.62 if role=='note' else .47)
        super().add(role,text,x,y,color,alpha,**style)

    def spectrum(self,film,t,bridge):
        frame=min(round(t*FPS),self.count-1)
        levels=self.levels[frame]
        activity=min(1.,float(levels.max())*4.)
        if activity<.018:
            return
        for x,base,travel,pigment,energy in zip(self.bar_x,self.bar_y,self.bar_travel,self.bar_ink,levels):
            energy=float(energy)
            span=5.+travel*energy
            top,bottom=base-.82*span,base+.18*span
            alpha=activity*(.19+.71*energy**.55)
            self.stroke(x,top,x,bottom,4.7,pigment,alpha,.64)
            if energy>.36:
                cap=(energy-.36)/.64
                self.stroke(x,top,x,top+1.1,2.45,(.93,.98,1.),.61*cap,.48)


class Film(v72.Film):
    folio_class=WideFolio
    title='窗 · V7.3 窗前总谱'
    comment=v72.Film.comment+' V7.3. Smiley Sans annotations. 96 stereo ERB bands, 25 Hz to 20 kHz.'
    extra_picture_checks=v72.Film.extra_picture_checks+(15.58,16.16,82.63,106.75,128.42,142.18)


if __name__=='__main__':
    from publish import main
    main(Film)
