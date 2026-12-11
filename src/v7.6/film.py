"""Render the V7.6 vocal score and the beat indicator on the V7.5 window set."""
from importlib.util import module_from_spec, spec_from_file_location
import math
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent/'v7.5'
sys.path.insert(0, str(PREVIOUS))
spec = spec_from_file_location('window_score75', PREVIOUS/'film.py')
v75 = module_from_spec(spec)
spec.loader.exec_module(v75)

from folio import LEFT, WHITE, arch
from layout import LABELS, Lane
from score_type import FONTS
from v6.subtitles import smooth
from vocal_score import VocalScore


class ScoreType(v75.ScoreType):
    faces = {**v75.ScoreType.faces, 'url': (FONTS/'segoeuisl.ttf', 29, 0)}


class WindowFolio(v75.WindowFolio):
    atlas_class = ScoreType
    beat_offset_x = 0.

    def paper_source(self):
        return super().paper_source().replace('#version 330', '#version 330\n#define SEPARATE_VOCAL_STAVES', 1)

    def __init__(self, film, arrangement, previous_voice, rows):
        with np.load(HERE/'data'/'vocal_contours.npz') as measured:
            if (int(measured['fps']) != v75.FPS or str(measured['audio_sha']) != str(arrangement['audio_sha'])
                    or str(measured['midi_sha']) != str(arrangement['midi_sha'])):
                raise ValueError('分声部音高、录音和主旋律 MIDI 时间轴不匹配')
            voices = tuple(measured[key] for key in ('lead', 'backing', 'extra'))
            self.beat_phase = float(measured['phase'])
        count = len(arrangement['bass'])
        if any(v.shape != (count, 2) or not np.isfinite(v).all() or
               not np.array_equal(v[:, 0] > 0., v[:, 1] > 0.) for v in voices):
            raise ValueError('分声部音高帧缺失')
        super().__init__(film, arrangement, voices[1], rows)
        self.vocals = VocalScore(voices, arrangement)
        self.paper['gridPhase'] = self.beat_phase

    def melody(self, t, bridge, lead, harmony):
        center, height, _ = self.rows[Lane.PITCH]
        self.vocals.place(center, height, lead, harmony)
        self.vocals.draw_notes(self, t, lead)
        self.vocals.draw_traces(self, t, lead, harmony)

    def staff_labels(self, frame):
        self.vocals.guides(self, (self.layout.melody[frame], self.layout.harmony[frame]))
        for lane in list(Lane)[1:]:
            self.track_label(LABELS[lane], self.rows[lane, 0]+arch(LEFT), v75.v74.TRACK_INK[lane],
                             self.layout.label_alpha[frame, lane])

    def metronome(self, t):
        beat = (t-self.beat_phase)/self.beat
        swing = math.radians(38.)
        angle = swing*math.cos(math.pi*beat)
        pulse = math.exp(-10.*(beat%1.))
        pivot_x, pivot_y, radius = 1637.+self.beat_offset_x, 107., 43.
        brass, face = (1., .76, .49), (.81, .89, .94)
        dark = (.058, .065, .095)
        def point(theta, length):
            return pivot_x+length*math.sin(theta), pivot_y-length*math.cos(theta)
        def mark(a, b, width, color, alpha=1.):
            self.stroke(*a, *b, width+1.0, dark, .46*alpha, .12)
            self.stroke(*a, *b, width, color, alpha, .22)
        points = [point(swing*j/8., radius) for j in range(-8, 9)]
        for a, b in zip(points, points[1:]):
            mark(a, b, .72, face, .56)
        for j in range(-2, 3):
            theta = swing*j/2.
            active = abs(j) == 2 and (j > 0) == (round(beat)%2 == 0)
            lit = pulse if active else 0.
            mark(point(theta, radius-1.5), point(theta, radius+(4.8 if abs(j)==2 else 2.8)),
                 1.02+.6*lit, brass if abs(j)==2 else face, .59+.38*lit)
        mark((pivot_x-11., pivot_y+6.), (pivot_x+11., pivot_y+6.), 1.26, face, .66)
        mark((pivot_x, pivot_y), point(angle, radius-2.), 1.46, brass)
        x, y = point(angle, radius*.65)
        dx, dy = 3.5*math.cos(angle), 3.5*math.sin(angle)
        mark((x-dx, y-dy), (x+dx, y+dy), 2.8, brass, .96)
        mark((pivot_x, pivot_y), (pivot_x, pivot_y), 3., face, .92)
        if pulse > .09:
            tip = point(angle, radius-2.)
            self.stroke(*tip, *tip, 2.0+1.6*pulse, WHITE, .86*pulse, .90)
        self.draw_lines()

    def corners(self, t):
        self.scrim['credits'] = smooth((t-v75.SONG_END)/.52)
        self.scrim_surface.render()
        ice, paper = (.75, .88, .95), (.90, .94, .99)
        self.print_text('label', v75.PV_BYLINE, 128., 51., ice, .85, .81)
        self.print_text('url', v75.PV_URL, 128., 86., paper, .62, .94)
        self.print_text('label', v75.MIDI_BYLINE, 128., 988., ice, .85, .81)
        self.print_text('url', v75.MIDI_URL, 128., 1023., paper, .64, .94)
        if t < v75.SONG_END:
            self.metronome(t)
            self.add('mono', '95 BPM', 1737.+self.beat_offset_x, 89., WHITE, .84, scale=.86)


class Film(v75.Film):
    folio_class = WindowFolio
    title = '窗 · V7.6 窗前总谱'
    comment = (v75.Film.comment+' V7.6. Stereo vocal contours with independent harmony, '
               'translucent source credits and a phase-locked brass metronome.')
    extra_picture_checks = v75.Film.extra_picture_checks+(10.15, 49.95, 51.32, 51.63, 52., 78.5, 101.95, 124.60)

    def __init__(self, work, width=1920, height=1080):
        super().__init__(work, width, height)
        # The two near stars use the same performances as the two main staves.
        for column, voice in zip((0, 2), self.folio.vocals.voices[:2]):
            position = level = 0.
            for i, (note, power) in enumerate(voice):
                if power > 0.:
                    position += .30*(np.clip((note-65.)/12., -1.6, 1.6)-position)
                level += (.34 if power>level else .19)*(power-level)
                self.singers[i, column:column+2] = position, level


if __name__ == '__main__':
    from publish import main
    main(Film)
