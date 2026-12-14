"""Sample the V7.7 score at the playhead and measure the two exposed high notes."""
import subprocess

import numpy as np

from layout import Lane
from timeline import FPS
from v4.film import AUDIO


def high_notes(count):
    # Both crescendos expose C6. Detect its amplitude in the recording instead
    # of animating a linear ramp or treating the whole instrument mix as C6.
    rate = 12000
    raw = subprocess.check_output([
        'ffmpeg', '-nostdin', '-v', 'error', '-i', str(AUDIO), '-ar', str(rate),
        '-ac', '1', '-f', 'f32le', 'pipe:1'])
    samples = np.frombuffer(raw, '<f4')
    window = np.hanning(rate // 10)
    phase = 2 * np.pi * 1046.50226 * np.arange(len(window)) / rate
    kernel = 2 * window * np.exp(-1j * phase) / window.sum()
    levels = np.zeros(count, dtype='f4')
    for start, stop in ((52.85, 54.45), (113.40, 115.04)):
        first, last = round(start * FPS), round(stop * FPS)
        offset = first * (rate // FPS) - len(window) // 2
        audio = samples[offset:offset + (last-first) * (rate // FPS) + len(window)]
        slices = np.lib.stride_tricks.sliding_window_view(audio, len(window))[::rate // FPS]
        amplitude = abs(slices[:last-first] @ kernel)
        levels[first:last] = np.clip((amplitude - .025) / .215, 0., 1.) ** .72
    return levels


def build_meters(score, voices):
    count = len(score['bass'])
    target = np.zeros((count, len(Lane)), dtype='f4')
    for lane, key in ((Lane.LEAD_TONE, 'lead_timbre'), (Lane.HARMONY_TONE, 'harmony_timbre'),
                      (Lane.PIANO, 'piano'), (Lane.GUITAR, 'guitar'), (Lane.OTHER, 'residual')):
        target[:, lane] = score[key][:, 0]
    target[:, Lane.BASS] = score['bass'][:, 1]
    # Let a breath register on the lead meter. A backing entrance requires
    # support from the filtered harmony voice, even when the stem has spill.
    target[:, Lane.HARMONY_TONE] *= voices[1][:, 0] > 0.
    target = np.clip((target - .045) / .955, 0., 1.) ** .68
    high = high_notes(count)
    exposed = high > 0.
    target[exposed, Lane.OTHER] = high[exposed]
    for lane, key in ((Lane.KICK, 'kick'), (Lane.SNARE, 'snare'), (Lane.CYMBALS, 'hats')):
        time, power = score[key].T
        hits = np.rint(time * FPS).astype(int)
        np.maximum.at(target[:, lane], hits, np.clip((power - .12) / .82, 0., 1.))

    # Causal attack and decay. Each frame can be rendered in isolation, even
    # when a drum hit falls just before a segment boundary.
    attack = np.full(len(Lane), .54)
    decay = np.full(len(Lane), .18)
    attack[Lane.KICK:Lane.BASS] = 1.
    decay[Lane.KICK:Lane.BASS] = (.29, .31, .25)
    level = np.zeros_like(target)
    current = np.zeros(len(Lane))
    for frame, value in enumerate(target):
        current += (value-current) * np.where(value > current, attack, decay)
        level[frame] = current
    return level, high


def pitch_names(score, voices):
    # The top row follows the credited notation. Debounce bends in the
    # estimated lower voice before turning them into discrete pitch names.
    lead = np.zeros(len(score['bass']), dtype=int)
    for start, stop, note in score['notes']:
        lead[int(np.ceil(start*FPS)):int(np.ceil(stop*FPS))] = round(note)
    harmony = voices[1][:, 0]
    backing = np.zeros_like(lead)
    for index, note in enumerate(harmony):
        if note == 0.:
            continue
        previous = backing[index-1] if index else 0
        if previous and abs(note-previous) < .72:
            backing[index] = previous
        elif index >= 2 and np.ptp(harmony[index-2:index+1]) < 1.15:
            backing[index] = round(float(np.median(harmony[index-2:index+1])))
        else:
            backing[index] = previous
    return {Lane.LEAD_TONE: lead, Lane.HARMONY_TONE: backing}
