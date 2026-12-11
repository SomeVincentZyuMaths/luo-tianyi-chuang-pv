"""The 207 written notes and the vocal lines measured from the recording."""
import numpy as np

from folio import CURSOR, CYAN, LEFT, RIGHT, SPEED, WHITE, arch
from timeline import FPS
from v6.subtitles import smooth


BACK_INK = (1., .70, .38)
INNER_INK = (1., .58, .53)
RANGES = (([38., 53., 56., 76., 81., 88.], [1., .95, .85, .16, .05, 0.]),
          ([38., 48., 76., 88.], [1., .83, .18, 0.]))


class VocalScore:
    """Two expanding staves share the space allocated to pitched vocals."""
    def __init__(self, voices, arrangement):
        self.traces = []
        for index, voice in enumerate(voices):
            pitch, power = voice.T
            timbre = arrangement['lead_timbre' if index == 0 else 'harmony_timbre'][:, 0]
            strength = power**.65*(.63+.37*np.sqrt(timbre.clip(0., 1.)))
            valid = (pitch[:-1] > 0.) & (pitch[1:] > 0.) & (abs(np.diff(pitch)) <= 3.5)
            first = np.flatnonzero(valid)
            positions = np.interp(pitch, *RANGES[min(index, 1)])
            self.traces.append((first, positions, strength))
        self.voices = voices

    def place(self, center, height, lead, harmony):
        top = center-height*.5
        share = lead/max(.0001, lead+.84*harmony)
        self.areas = ((top, height*share), (top+height*share, height*(1.-share)))

    def on_page(self, lane, normalized):
        top, height = self.areas[lane]
        # The strip above the written note holds the corresponding sung character.
        upper = min(23., height*.22) if lane == 0 else min(9., height*.14)
        lower = min(10., height*.12)
        return top+upper+normalized*(height-upper-lower)

    def pitch_y(self, lane, pitch):
        return self.on_page(lane, np.interp(pitch, *RANGES[lane]))

    def guides(self, page, alphas):
        for lane, (name, color) in enumerate((('Lead Melody', CYAN), ('Harmony', BACK_INK))):
            top, height = self.areas[lane]
            visibility = alphas[lane]*smooth((height-18.)/23.)
            if visibility <= .01:
                continue
            page.track_label(name, top+height*.50+arch(LEFT), color, visibility, .98)
            for note, label in ((48., 'C3'), (60., 'C4'), (72., 'C5')):
                if lane == 0 and note == 48.:
                    continue
                y = self.pitch_y(lane, note)
                page.curved(LEFT, RIGHT, y, .52, color, .17*visibility, .05)
                if lane == 1 and note == 60. and height < 111.:
                    continue
                page.add('mono', label, 1793., y+arch(RIGHT), color, .60*visibility, scale=.50)
        top, height = self.areas[1]
        opacity = min(alphas)*smooth(height/35.)
        if opacity > .02:
            page.curved(LEFT, RIGHT, top, .65, BACK_INK, .20*opacity, .14)

    def draw_notes(self, page, t, opacity):
        if opacity <= .01:
            return
        lo = t+(LEFT-CURSOR)/SPEED
        hi = t+(RIGHT-CURSOR)/SPEED
        first = page.notes[:, 1].searchsorted(lo)
        last = page.notes[:, 0].searchsorted(hi, side='right')
        for i in range(first, last):
            start, stop, pitch = page.notes[i]
            raw = CURSOR+(float(start)-t)*SPEED
            x1, x2 = max(LEFT, raw), min(RIGHT, CURSOR+(float(stop)-t)*SPEED-3.7)
            if x1 >= x2:
                continue
            y = self.pitch_y(0, pitch)-6.
            live = start <= t < stop
            strength = .68 if start <= t else .40
            page.curved(x1, x2, y, 1.65, CYAN, strength*opacity, .38)
            word = str(page.words[i])
            if word:
                page.add('note', word, raw+8., y+arch(raw)-17., WHITE if live else CYAN,
                         (.99 if live else .79 if start <= t else .53)*page.note_opacity(raw)*opacity,
                         scale=.82, glow=.34)

    def draw_traces(self, page, t, lead, harmony):
        frame = round(t*FPS)
        lo = frame+(LEFT-CURSOR)/SPEED*FPS
        hi = frame+(RIGHT-CURSOR)/SPEED*FPS
        # Draw the finer inner part first so crossings keep the main harmony legible.
        for index in (2, 1, 0):
            lane = min(index, 1)
            opacity = (lead, harmony)[lane]*smooth((self.areas[lane][1]-12.)/20.)
            if opacity < .01:
                continue
            color = (CYAN, BACK_INK, INNER_INK)[index]
            first, positions, strength = self.traces[index]
            begin, end = np.searchsorted(first, [lo-1., hi])
            ix = first[begin:end]
            if len(ix):
                x = np.clip(CURSOR+(ix-frame)*SPEED/FPS, LEFT, RIGHT)
                after = np.clip(CURSOR+(ix+1-frame)*SPEED/FPS, LEFT, RIGHT)
                y = self.on_page(lane, positions[ix])+arch(x)
                yy = self.on_page(lane, positions[ix+1])+arch(after)
                energy = np.minimum(strength[ix], strength[ix+1])
                edge = np.clip(np.minimum((x-LEFT+1.)/29., (RIGHT-after+1.)/36.), 0., 1.)
                alpha = (.51+.46*energy)*np.where(x<CURSOR, 1., .72)*edge*opacity*page.fade
                width = (1.85, 2.15, 1.13)[index]+(.83, 1.05, .66)[index]*energy
                lines = np.empty((len(ix), 10), 'f4')
                lines[:, 0], lines[:, 1], lines[:, 2], lines[:, 3] = x, y, after, yy
                lines[:, 4:7] = color
                lines[:, 7] = alpha*(.84 if index == 2 else 1.)
                lines[:, 8], lines[:, 9] = width, .70
                page.lines.extend(lines)
            if self.voices[index][frame, 1] > 0.:
                y = self.on_page(lane, positions[frame])
                r = (4.7, 5.0, 3.5)[index]+1.8*strength[frame]
                page.stroke(CURSOR, y, CURSOR, y, r+3.4, color, .23*opacity, .95)
                page.stroke(CURSOR, y, CURSOR, y, r, color, .98*opacity, .90)
                page.stroke(CURSOR, y, CURSOR, y, r*.47, WHITE, .90*opacity, .60)
