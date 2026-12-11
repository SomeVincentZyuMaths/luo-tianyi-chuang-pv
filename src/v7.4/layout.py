"""Measure instrument passages and distribute the available score height at 60 fps."""
from enum import IntEnum

import numpy as np
from timeline import FPS


TOP, BOTTOM = 439., 969.


class Lane(IntEnum):
    PITCH, LEAD_TONE, HARMONY_TONE, PIANO, GUITAR, OTHER, KICK, SNARE, CYMBALS, BASS = range(10)


LABELS = ('', 'Lead Tone', 'Harmony Tone', 'Piano', 'Guitar', 'Other Inst.',
          'Kick', 'Snare', 'Cymbals', 'Bass')
WEIGHTS = np.array([4.35, 1.32, 1.32, 1.46, 1.46, 1.46, .79, .79, .79, 1.14])
MAX_HEIGHT = np.array([312., 154., 154., 162., 162., 162., 81., 81., 81., 116.])


def ease(x):
    x = np.clip(x, 0., 1.)
    return x*x*(3.-2.*x)


def passages(active, join=1.85):
    """Hold through short musical rests and give a new entrance its space in advance."""
    hit = np.flatnonzero(active)
    result = np.zeros(len(active), dtype='f4')
    if not len(hit):
        return result
    groups = np.split(hit, np.flatnonzero(np.diff(hit) > round(join*FPS))+1)
    attack, hold, release = 56, 30, 63
    for group in groups:
        first, last = int(group[0]), int(group[-1])
        a, b = max(0, first-attack), min(len(active), last+hold+release+1)
        frames = np.arange(a,b)
        result[a:b] = np.maximum(result[a:b], ease((frames-first+attack)/attack)
                                * ease((last+hold+release-frames)/release))
    return result


def envelope_active(energy, threshold):
    window = np.hanning(13)
    return np.convolve(energy, window/window.sum(), mode='same') >= threshold


class TrackLayout:
    def __init__(self, score, harmony):
        count = len(score['bass'])
        boundaries = np.zeros(count+1, dtype=int)
        notes = score['notes']
        starts = np.clip(np.ceil(notes[:,0]*FPS).astype(int), 0, count)
        stops = np.clip(np.ceil(notes[:,1]*FPS).astype(int), 0, count)
        np.add.at(boundaries, starts, 1)
        np.add.at(boundaries, stops, -1)
        self.melody = passages(np.cumsum(boundaries[:-1]) > 0)
        self.harmony = passages(envelope_active(harmony[:,1], .14))

        opened = np.zeros((count,len(Lane)), dtype='f4')
        opened[:,Lane.PITCH] = np.maximum(self.melody, self.harmony)
        for lane, key, threshold in ((Lane.LEAD_TONE,'lead_timbre',.068),
                                     (Lane.HARMONY_TONE,'harmony_timbre',.074),
                                     (Lane.PIANO,'piano',.085), (Lane.GUITAR,'guitar',.065),
                                     (Lane.OTHER,'residual',.10)):
            opened[:,lane] = passages(envelope_active(score[key][:,0],threshold))
        opened[:,Lane.LEAD_TONE] = np.minimum(opened[:,Lane.LEAD_TONE], self.melody)
        opened[:,Lane.HARMONY_TONE] = np.minimum(opened[:,Lane.HARMONY_TONE], self.harmony)
        opened[:,Lane.BASS] = passages(envelope_active(score['bass'][:,1], .062))
        for lane, key in ((Lane.KICK,'kick'), (Lane.SNARE,'snare'), (Lane.CYMBALS,'hats')):
            onsets = np.zeros(count, dtype=bool)
            onsets[np.rint(score[key][:,0]*FPS).astype(int)] = True
            opened[:,lane] = passages(onsets, join=2.35)

        # Allocate the complete field where possible. A lone kick cannot fill it.
        capacity = opened*MAX_HEIGHT
        height = np.zeros_like(capacity)
        for _ in Lane:
            room = np.maximum(0., capacity-height)
            weights = np.where(room>.001, opened*WEIGHTS, 0.)
            unused = np.maximum(0., BOTTOM-TOP-height.sum(axis=1,keepdims=True))
            share = unused*weights/np.maximum(1e-9, weights.sum(axis=1,keepdims=True))
            height += np.minimum(room, share)
        top = TOP + .5*(BOTTOM-TOP-height.sum(axis=1,keepdims=True))
        center = top + np.cumsum(height,axis=1)-.5*height
        self.rows = np.ascontiguousarray(np.stack((center, height, opened),axis=-1), dtype='f4')
        self.label_alpha = (opened*ease((height-22.)/12.)).astype('f4')
