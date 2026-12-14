"""V8.0: level-sensitive track labels and the pair of exposed C6 crescendos."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
spec = spec_from_file_location('window77', HERE.parent / 'v7.7/film.py')
v77 = module_from_spec(spec)
spec.loader.exec_module(v77)

from folio import AMBER, CURSOR, LEFT, RIGHT, SPEED, LILAC, MINT, ROSE, WHITE, arch
from layout import LABELS, Lane
from listening import build_meters, pitch_names
from timeline import FPS

LANE_BY_NAME = {name: Lane(i) for i, name in enumerate(LABELS) if name}
LANE_BY_NAME.update({'Lead Melody': Lane.LEAD_TONE, 'Harmony': Lane.HARMONY_TONE})
PITCHES = ('C', 'Db', 'D', 'Eb', 'E', 'F', 'Gb', 'G', 'Ab', 'A', 'Bb', 'B')
NAMES = [f'{PITCHES[i % 12]}{i // 12 - 1}' for i in range(128)]


class ScoreType(v77.ScoreType):
    faces = {**v77.ScoreType.faces, 'pitch': v77.ScoreType.faces['mono']}

    def __init__(self, ctx, entries, quad):
        super().__init__(ctx, dict(entries, pitch=NAMES), quad)


class WindowFolio(v77.WindowFolio):
    atlas_class = ScoreType
    high_note_offset = 16.

    def __init__(self, film, arrangement, previous_voice, rows):
        super().__init__(film, arrangement, previous_voice, rows)
        self.levels_now, self.high_c = build_meters(arrangement, self.vocals.voices)
        self.pitches = pitch_names(arrangement, self.vocals.voices)
        self.bands_at_cursor = (
            (Lane.PIANO, AMBER, arrangement['piano'][:, 1:]),
            (Lane.GUITAR, ROSE, arrangement['guitar'][:, 1:]),
            (Lane.OTHER, LILAC, arrangement['residual'][:, 1:]),
        )
        self.bass = arrangement['bass']
        self.strips = []
        program = self.ctx.program(vertex_shader=(HERE/'meters.vert').read_text('utf8'),
                                   fragment_shader=(HERE/'meters.frag').read_text('utf8'))
        self.instances = self.ctx.buffer(reserve=len(Lane)*9*4, dynamic=True)
        self.meters = self.ctx.vertex_array(program, [
            (self.quad, '2f', 'corner'),
            (self.instances, '4f 4f 1f /i', 'bounds', 'tint', 'level')])

    def track_label(self, text, center, color, opacity, scale=.91):
        if opacity < .015:
            return
        lane = LANE_BY_NAME[text]
        singer = lane in self.pitches
        if singer:
            voice = 0 if lane == Lane.LEAD_TONE else 1
            height = min(28., self.vocals.areas[voice][1]*.46)
        else:
            height = min(17., self.rows[lane, 1]*.46)
        level = self.levels_now[self.frame, lane]
        self.strips.append((center, height, float(singer), 78., *color, opacity*self.fade, level))
        lit = min(1., level*1.85)
        ink = tuple(c + (1.-c)*.38*level for c in color)
        y = center - 5. if singer else center
        size = min(.90, scale) if singer else min(.85, height / 15.)
        self.add('label', text, 93., y, ink, opacity*(.57+.43*lit),
                 scale=size, align='left', glow=.38+.50*level)
        if singer:
            note = self.pitches[lane][self.frame]
            if note:
                self.add('pitch', NAMES[note], 257., y, color, opacity*(.60+.40*lit),
                         scale=.67, glow=.28+.27*level)

    def instrument_contacts(self, frame):
        # Match the 16 frequency bands and bass mapping in v7.4/lanes.glsl.
        # A strum can light several bands at once without inventing a pitch.
        for lane, colour, bands in self.bands_at_cursor:
            center, height, visible = self.rows[lane]
            strength = self.levels_now[frame, lane] * visible
            if strength < .06 or height < 12.:
                continue
            step = (height-6.) / 15.
            for index, value in enumerate(bands[frame]):
                if value < .12:
                    continue
                y = center + (7.5-index)*step
                self.stroke(CURSOR, y-step*.42, CURSOR, y+step*.42, 1.5+1.8*value,
                            colour, strength*value*.67, .77)
        center, height, visible = self.rows[Lane.BASS]
        pitch, power = self.bass[frame]
        if power > .06 and height > 10.:
            y = center - np.clip(pitch-41., -14., 14.) * height * .021
            self.stroke(CURSOR, y, CURSOR, y, 2.+power*3., MINT, visible*power, .94)
            self.stroke(CURSOR, y, CURSOR, y, 1.75, WHITE, visible*power)

    def high_note(self, frame):
        center, height, opacity = self.rows[Lane.OTHER]
        if height < 12. or opacity < .04:
            return
        # Same time scale and bow as the scrolling spectral field.
        start = max(0, frame - int((CURSOR-LEFT)*FPS/SPEED))
        stop = min(self.count, frame + int((RIGHT-CURSOR)*FPS/SPEED))
        active = np.flatnonzero(self.high_c[start:stop] > 0.) + start
        for i in active:
            x = CURSOR + (i-frame)*SPEED/FPS
            amp = self.high_c[i]
            y = center + arch(x)
            self.stroke(x, y, x+SPEED/FPS, y, .7+2.4*amp, LILAC,
                        self.note_opacity(x)*opacity*(.41+.58*amp), .81)
        amp = self.high_c[frame]
        if amp > .02:
            self.stroke(CURSOR, center, CURSOR, center, 2.+amp*4., WHITE, opacity, .92)
            self.add('pitch', 'C6', CURSOR+23., center-self.high_note_offset, LILAC,
                     opacity*min(1.,amp*6.), scale=.66, glow=.68)

    def staff_labels(self, frame):
        self.frame = frame
        self.instrument_contacts(frame)
        self.high_note(frame)
        super().staff_labels(frame)
        if self.strips:
            self.instances.write(np.asarray(self.strips, dtype='f4').tobytes())
            self.meters.render(instances=len(self.strips))
            self.strips.clear()


class Film(v77.Film):
    folio_class = WindowFolio
    title = '窗 · V8.0 声部微光'
    comment = v77.Film.comment + ' V8.0. Playhead meters and measured C6 swells.'
    extra_picture_checks = v77.Film.extra_picture_checks + (1.8, 20.83, 53.9, 54.8, 83.5, 114.65, 115.42, 138.4)


if __name__ == '__main__':
    from publish import main
    main(Film)
