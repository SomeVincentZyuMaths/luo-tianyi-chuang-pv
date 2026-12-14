"""Adaptive pitch and timbre staves, live stereo detail and the return to the study."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
previous = HERE.parent / 'v8.0'
sys.path.insert(0, str(previous))
spec = spec_from_file_location('window80', previous / 'film.py')
v80 = module_from_spec(spec)
spec.loader.exec_module(v80)

from folio import AMBER, CREDIT, CURSOR, CYAN, HANDLE, LEFT, LILAC, QUAD_VERTEX, RIGHT, ROSE, SPEED, WHITE, arch
from layout import LABELS, Lane
from staves import arrange, plucks, stereo_envelope
from study import StudyCut, study_material
from coda import RETURN_SHOT
from timeline import FPS
from v6.subtitles import smooth
from vocal_score import BACK_INK


class ScoreType(v80.ScoreType):
    def __init__(self, ctx, entries, quad):
        super().__init__(ctx, dict(entries, mono=[*entries['mono'], 'L', 'R']), quad)


class WindowFolio(v80.WindowFolio):
    atlas_class = ScoreType
    high_note_offset = 28.

    def paper_source(self):
        # The colour rows now have their own space below the pitch lines.
        return super().paper_source().replace('#define MERGED_VOCAL_TONE', '')

    def __init__(self, film, arrangement, previous_voice, rows):
        # Bring out quiet harmonics in the warm colour band. Column zero
        # retains its measured level for the gate and the level meter.
        arrangement = dict(arrangement)
        harmonics = arrangement['harmony_timbre'][:, 1:]
        harmonics *= 1.72 - .72*harmonics
        super().__init__(film, arrangement, previous_voice, rows)
        self.voice_heights = arrange(self.layout, self.vocals.voices, arrangement,
                                     self.pitches[Lane.LEAD_TONE])
        self.tones = ((Lane.LEAD_TONE, CYAN, arrangement['lead_timbre'][:, 1:]),
                      (Lane.HARMONY_TONE, BACK_INK, arrangement['harmony_timbre'][:, 1:]))
        self.bands_at_cursor += self.tones
        self.attacks, self.strings, self.strengths = plucks(arrangement['guitar'])
        self.stereo_start, self.stereo, self.widths = stereo_envelope()

    def prepare_credits(self):
        self.scrim = self.ctx.program(vertex_shader=QUAD_VERTEX,
                                      fragment_shader=(HERE/'credits.frag').read_text('utf8'))
        self.scrim['scenery'] = 0
        self.scrim_surface = self.ctx.vertex_array(self.scrim, [(self.quad, '2f', 'corner')])

    def end_card(self, film, elapsed):
        self.ctx.copy_framebuffer(self.back, film.final)
        self.bg.use(0)
        super().end_card(film, elapsed)

    def melody(self, t, bridge, lead, harmony):
        frame = min(round(t * FPS), self.count - 1)
        center, height, _ = self.rows[Lane.PITCH]
        top = center - height * .5
        main, lower = self.voice_heights[frame]
        self.vocals.areas = ((top, main), (top + main, lower))
        self.vocals.draw_notes(self, t, lead)
        self.vocals.draw_traces(self, t, lead, harmony)

    def timbre_labels(self, frame):
        for lane, color, bands in self.tones:
            alpha = self.layout.label_alpha[frame, lane]
            if alpha < .02:
                continue
            level = self.levels_now[frame, lane]
            y = self.rows[lane, 0] + arch(LEFT)
            self.stroke(78., y-9., 78., y+9., 1.38, color, alpha*(.42+.58*level), .54)
            self.add('label', LABELS[lane], 94., y, color, alpha*(.65+.35*level),
                     scale=.71, align='left', glow=.3+.52*level)
            for band, power in enumerate(bands[frame].reshape(8, 2).max(axis=1)):
                x = 227. + 6.7*band
                radius = 1. + 9.*power
                self.stroke(x, y-radius, x, y+radius, 1.52, color,
                            alpha*(.26+.68*power), .48)

    def accents(self, frame):
        # The string attack follows its actual frequency band as it crosses the cursor.
        center, height, visible = self.rows[Lane.GUITAR]
        start, end = self.attacks.searchsorted([frame-13, frame+1])
        for i in range(start, end):
            age = frame - self.attacks[i]
            x = CURSOR - age * SPEED / FPS
            y = center + arch(x) + (7.5-self.strings[i]) * (height-6.) / 15.
            alpha = self.strengths[i] * (1. - age/14.) ** 2 * visible
            self.stroke(x, y, x, y, 4.2, ROSE, .85*alpha, 1.)
            self.stroke(x, y, x, y, 1.85, WHITE, alpha, .80)
        # The three percussion voices decay independently, even on rapid rolls.
        for lane, color in ((Lane.KICK, AMBER), (Lane.SNARE, ROSE), (Lane.CYMBALS, CYAN)):
            center, height, visible = self.rows[lane]
            power = self.levels_now[frame, lane] * visible
            if height > 14. and power > .08:
                self.stroke(CURSOR, center, CURSOR, center, 3.+4.*power, color, power*.76, .96)
                self.stroke(CURSOR, center, CURSOR, center, 1.45+power, WHITE, power, .75)

    def stereo_ribbon(self, frame):
        t = frame / FPS
        fade = smooth((t-76.5)/.65)*smooth((92.4-t)/.8)
        if fade < .01:
            return
        # Align both channels to the very same time axis as the instrument score.
        center = 239.
        for channel, label, tint, sign in ((0, 'L', CYAN, -1), (1, 'R', LILAC, 1)):
            self.add('mono', label, LEFT-25., center+sign*16., tint, fade*.95, scale=.72)
            first = int((LEFT-CURSOR)*FPS/SPEED)
            last = int((RIGHT-CURSOR)*FPS/SPEED)
            for delta in range(first, last+1):
                x = CURSOR + delta*SPEED/FPS
                i = frame + delta - self.stereo_start
                amp = self.stereo[i, channel]
                width = self.widths[i]
                past = 1. if delta <= 0 else .67
                y = center + sign*3.
                self.stroke(x, y, x, y+sign*30.*amp, 1.18, tint,
                            fade*self.note_opacity(x)*past*(.41+.59*width), .31)
        self.stroke(CURSOR, center-36., CURSOR, center+36., 1., WHITE, .93*fade, .85)
        self.draw_lines()

    def titles(self, t, bridge):
        if 77.4 < t < 87.:
            opacity = smooth((t-77.4)/.4) * smooth((87.-t)/.4)
            self.add('credit', CREDIT, 960., 161., WHITE, opacity, scale=.87, glow=.83)
            self.add('label', HANDLE, 960., 241., CYAN, opacity*.96, scale=.95)
        elif 74.9 < t < 93.:
            alpha = bridge * (smooth((77.45-t)/.4) if t < 78. else smooth((t-86.95)/.4))
            self.add('credit', '器乐间奏', 960., 161., WHITE, alpha, glow=.82)
        else:
            super().titles(t, bridge)

    def staff_labels(self, frame):
        self.timbre_labels(frame)
        self.accents(frame)
        self.stereo_ribbon(frame)
        super().staff_labels(frame)


class Film(v80.Film):
    folio_class = WindowFolio
    edit = staticmethod(StudyCut)
    title = '窗 · V8.1 观星室'
    comment = v80.Film.comment + ' V8.1. Adaptive vocal staves, stereo interlude and observatory coda.'
    extra_picture_checks = v80.Film.extra_picture_checks + (
        22.6, 35., 53.55, 54.05, 76.9, 81.4, 92.2, 95.5, 107.6, 148.8, 149.3, 149.95, 150.25, 151.7)

    def shader(self, name):
        source = super().shader(name)
        return study_material(source) if name == 'material.frag' else source

    def set_sky(self, t):
        super().set_sky(t)
        self.body['studySky'], self.body['compassInk'], self.body['celestialInk'] = 16, 8, 12
        self.body['returnLight'] = smooth((t-146.5)/1.9)
        self.card.use(8)
        self.pictures[0].use(12)

    def moon_radius(self, pose):
        return .039 if pose.segment == RETURN_SHOT else super().moon_radius(pose)

    @staticmethod
    def prepare_panorama(work):
        # Each 32-second render runs in a fresh process. Reuse the decoded
        # 8K panorama without opening a second copy of the WebP in memory.
        raw = work / 'galactic-night.rgb'
        source = HERE.parent / 'v6/assets/galactic-night.webp'
        if (raw.is_file() and raw.stat().st_size == 8192*4096*3
                and raw.stat().st_mtime >= source.stat().st_mtime):
            return raw, 8192, 4096
        return v80.Film.prepare_panorama(work)


if __name__ == '__main__':
    from publish import main
    main(Film)
