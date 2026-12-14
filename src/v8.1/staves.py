"""Space the two sung lines, their colour bands and the seven instrument rows."""
import subprocess

import numpy as np

from layout import BOTTOM, TOP, Lane, ease, envelope_active, passages
from timeline import FPS
from v4.film import AUDIO


def arrange(layout, voices, score, written):
    lead, backing, _ = voices
    lead_activity = envelope_active(score['lead_timbre'][:, 0], .068)
    melody = passages((written > 0) | (lead[:, 0] > 0) | lead_activity, join=2.3)
    harmony = passages(backing[:, 0] > 0, join=3.55)
    # Give the returning lyric time to travel in from the right. The final
    # breath before the downbeat belongs to the same phrase as the new voice.
    lead_tone = np.minimum(melody, passages(lead_activity, join=2.3))
    supported = (backing[:, 0] > 0) & envelope_active(score['harmony_timbre'][:, 0], .045)
    backing_tone = np.minimum(harmony, passages(supported, join=2.55))

    instruments = layout.rows[:, Lane.PIANO:, 2]
    open_rows = np.column_stack((melody, harmony, lead_tone, backing_tone, instruments))
    # Apportion height by presence. An isolated track has a ceiling so the
    # pitch is still legible when there are only one or two sources.
    weights = np.array([106, 88, 46, 43, 50, 50, 52, 28, 28, 28, 40])
    limits = np.array([232, 178, 127, 123, 170, 170, 174, 80, 80, 80, 114])
    room = open_rows * limits
    heights = np.zeros_like(room)
    for _ in weights:
        weight = weights * open_rows * (room > .001)
        spare = np.maximum(0., BOTTOM - TOP - heights.sum(axis=1, keepdims=True))
        extra = np.minimum(room, spare * weight / weight.sum(axis=1, keepdims=True).clip(1e-8))
        heights += extra
        room -= extra
        if extra.max() < .001:
            break

    # The shader uses a single bounding box for the two vocal staves.
    sizes = np.column_stack((heights[:, 0] + heights[:, 1], heights[:, 2:]))
    presence = np.column_stack((np.maximum(melody, harmony), open_rows[:, 2:]))
    top = TOP + .5 * (BOTTOM - TOP - sizes.sum(axis=1, keepdims=True))
    layout.rows[:, :, 0] = top + sizes.cumsum(axis=1) - .5 * sizes
    layout.rows[:, :, 1] = sizes
    layout.rows[:, :, 2] = presence
    layout.label_alpha = presence * ease((sizes - 15.) / 11.)
    # Fade the staff and its octave labels together, while C4 and C5 still
    # have at least 16 pixels between their baselines on a closing row.
    layout.melody = melody * ease((heights[:, 0] - 59.) / 31.)
    layout.harmony = harmony * ease((heights[:, 1] - 46.) / 29.)
    return heights[:, :2]


def stereo_envelope():
    """Two real channel envelopes with the side signal as a measure of width."""
    start, end = 71, 99
    raw = subprocess.check_output([
        'ffmpeg', '-v', 'error', '-nostdin', '-ss', str(start), '-i', str(AUDIO),
        '-t', str(end-start), '-ac', '2', '-ar', '48000', '-f', 'f32le', 'pipe:1'])
    channels = np.frombuffer(raw, '<f4').reshape(-1, 48000 // FPS, 2)
    energy = np.mean(channels ** 2, axis=1)
    side = np.mean((channels[:, :, 0] - channels[:, :, 1]) ** 2, axis=1)
    width = np.sqrt(side / (2 * energy.sum(axis=1) + 1e-8))
    levels = np.sqrt(energy / np.percentile(energy, 99.6)).clip(0., 1.)
    return start * FPS, levels, width


def plucks(guitar):
    """Spectral flux of the separated guitar, retaining only distinct attacks."""
    bands = guitar[:, 1:]
    rises = np.diff(bands, axis=0, prepend=bands[:1]).clip(min=0.)
    flux = np.linalg.norm(rises, axis=1) * np.sqrt(guitar[:, 0])
    floor = np.convolve(flux, np.ones(23) / 23, mode='same')
    excess = (flux - 1.4 * floor).clip(min=0.)
    peaks = np.max(np.lib.stride_tricks.sliding_window_view(np.pad(excess, 3), 7), axis=1)
    scale = max(1e-6, np.percentile(excess, 99.4))
    events = np.flatnonzero((excess == peaks) & (excess > .14 * scale))
    return events, rises[events].argmax(axis=1), (excess[events] / scale).clip(max=1.)
