"""Render the V7 window set behind a score led by the credited public melody."""
import hashlib
from pathlib import Path
import sys

import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from v7.film import Film as WindowFilm
from v4.film import AUDIO, FPS
from folio import Folio


class StageText:
    """The foreground renderer places type after the glass and camera pass."""
    def __init__(self,rows):
        self.rows=rows

    def attach_camera(self,camera):
        self.camera=camera

    def draw(self,t,pose):
        pass


class Film(WindowFilm):
    folio_class=Folio
    title='窗 · V7.2 窗前总谱'
    comment=(WindowFilm.comment+' V7.2. Public lead transcription: 木又寸, MidiShow 262236, '
             'https://www.midishow.com/midi/262236.html . Word-aligned melody, estimated backing voice, '
             'kick, snare, cymbals, bass, piano and guitar. Fan-made MV of 张卡斯 / 洛天依.')
    extra_picture_checks=WindowFilm.extra_picture_checks+(5.8,60.4,72.,79.,83.5,89.,119.8)

    def make_lettering(self,ctx,rows,duration):
        return StageText(rows)

    def window_meter(self,frame,pose):
        # The screen-space score and its curved spectrum share one foreground pass.
        pass

    def __init__(self,work,width=1920,height=1080):
        super().__init__(work,width,height)
        score=HERE.parents[1]/'midi'/'【洛天依原创】窗【张卡斯】.mid'
        with np.load(HERE/'data/arrangement.npz') as arrangement, np.load(HERE.parent/'v7/data/music.npz') as old:
            for path,field in [(AUDIO,'audio_sha'),(score,'midi_sha')]:
                if str(arrangement[field])!=hashlib.sha256(path.read_bytes()).hexdigest():
                    raise ValueError(f'可视化分析和当前源文件不一致 {path.name}')
            if int(arrangement['fps'])!=FPS or len(arrangement['bass'])!=self.score.count:
                raise ValueError('总谱和渲染时钟不匹配')
            voice=np.column_stack((old['backing'],old['backing_power']))
            self.folio=self.folio_class(self,arrangement,voice,self.text.rows)

    def draw(self,frame):
        super().draw(frame)
        self.folio.draw(self,frame/FPS)


if __name__=='__main__':
    from publish import main
    main(Film)
