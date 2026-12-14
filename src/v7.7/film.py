"""Two permanent vocal staves with timbre behind the measured pitch paths."""
import importlib.util
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
previous = HERE.parent / 'v7.6'
sys.path.insert(0, str(previous))
spec = importlib.util.spec_from_file_location('window76', previous / 'film.py')
v76 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v76)
from layout import BOTTOM, LABELS, TOP, Lane
from folio import LEFT, arch
from vocal_score import VocalScore

UID = 'B 站 UID 1080170095'


class ScoreType(v76.ScoreType):
    faces = {**v76.ScoreType.faces, 'uid': v76.ScoreType.faces['source']}

    def __init__(self, ctx, entries, quad):
        super().__init__(ctx, dict(entries, uid=[UID]), quad)


def phrase_supported(voice, gap, support):
    result = voice.copy()
    active = np.flatnonzero(voice[:, 0] > 0)
    for group in np.split(active, np.flatnonzero(np.diff(active) > gap + 1) + 1):
        if len(group) < support:
            result[group] = 0
    return result


class WindowFolio(v76.WindowFolio):
    atlas_class = ScoreType
    beat_offset_x = -280.
    author_uid = UID

    def paper_source(self):
        return super().paper_source().replace('#version 330', '#version 330\n#define MERGED_VOCAL_TONE', 1)

    def __init__(self, *args):
        super().__init__(*args)
        lead, harmony, extra = self.vocals.voices
        harmony = phrase_supported(harmony, gap=15, support=36)
        extra = extra.copy()
        extra[harmony[:, 0] == 0] = 0
        self.vocals = VocalScore((lead, harmony, phrase_supported(extra, 12, 42)), args[1])
        layout = self.layout
        rows = layout.rows
        # Row zero supplies the score cursor's bounds. Its two coloured fields
        # are drawn by the existing timbre shader on rows one and two.
        heights = (132., 118.)
        rows[:, Lane.PITCH] = (TOP + sum(heights)/2, sum(heights), 1)
        top = TOP
        for lane, h in zip((Lane.LEAD_TONE, Lane.HARMONY_TONE), heights):
            rows[:, lane] = (top+h/2, h, 1)
            top += h
        instruments = rows[:, Lane.PIANO:]
        h = instruments[:, :, 1]
        h *= np.minimum(1., (BOTTOM-top)/np.maximum(1., h.sum(axis=1)))[:, None]
        instruments[:, :, 0] = top + np.cumsum(h, axis=1) - h/2
        layout.label_alpha[:, Lane.PIANO:] *= np.clip((h-14.)/13., 0., 1.)
        layout.harmony[:] = layout.melody[:] = 1.

    def melody(self, t, bridge, lead, harmony):
        self.vocals.areas = [(center-h/2, h) for center,h,_ in
                             self.rows[[Lane.LEAD_TONE, Lane.HARMONY_TONE]]]
        self.vocals.draw_notes(self, t, lead)
        self.vocals.draw_traces(self, t, lead, harmony)

    def staff_labels(self, frame):
        self.vocals.guides(self, (self.layout.melody[frame], self.layout.harmony[frame]))
        for lane in list(Lane)[Lane.PIANO:]:
            self.track_label(LABELS[lane], self.rows[lane,0]+arch(LEFT),
                             v76.v75.v74.TRACK_INK[lane], self.layout.label_alpha[frame,lane])


class Film(v76.Film):
    folio_class = WindowFolio
    title = '窗 · V7.7 双声部窗前总谱'


if __name__ == '__main__':
    from publish import main
    main(Film)
