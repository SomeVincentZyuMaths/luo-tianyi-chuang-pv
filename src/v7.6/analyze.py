"""Measure sung lead and simultaneous backing pitches on the picture clock."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import fft, ndimage, signal


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
STEMS = ROOT/'output'/'V7'/'分轨'
SOURCE_RATE, RATE, FPS = 44100, 14700, 60
WINDOW, FFT, BATCH = 1536, 4096, 64
NOTES = np.arange(39, 88)
OFFSETS = np.array([-.375, -.125, .125, .375])
GRID = (NOTES[:, None] + OFFSETS).ravel()
PARTIALS = np.arange(1, 9)
HZ = np.fft.rfftfreq(FFT, 1/RATE).astype('f4')
FUND = 440. * 2.**((GRID-69.)/12.)
BINS = FUND[:, None] * PARTIALS * FFT/RATE
LO = np.minimum(BINS.astype(int), len(HZ)-2)
FRAC = (BINS-LO).clip(0., 1.).astype('f4')
WEIGHT = np.array([1., .89, .82, .69, .56, .46, .37, .30], dtype='f4')


def read_stem(path):
    samples, rate = sf.read(path, dtype='float32', always_2d=True)
    if rate != SOURCE_RATE or samples.shape[1] != 2:
        raise ValueError(f'Expected a stereo 44.1 kHz stem: {path}')
    return signal.resample_poly(samples, 1, 3, axis=0)


def centered_windows(audio):
    padded = np.pad(audio, ((WINDOW//2, WINDOW+RATE//FPS), (0, 0)))
    return np.lib.stride_tricks.sliding_window_view(padded, WINDOW, axis=0)[::RATE//FPS]


def features(windows, taper):
    # Keep the two physical channel energies so wide / out-of-phase backing survives.
    spectrum = fft.rfft(windows*taper, n=FFT, axis=-1)
    energy = np.mean(spectrum.real**2 + spectrum.imag**2, axis=1)
    return np.sqrt(energy) * (2./taper.sum())


def suppress_partials(weights, pitch):
    f0 = 440. * 2.**((pitch[:, None]-69.)/12.)
    multiple = np.maximum(1., np.rint(HZ/f0))
    distance = abs(HZ - multiple*f0)
    width = 11. + .013*HZ
    keep = np.clip((distance-.66*width)/(1.12*width), 0., 1.)
    return weights * np.where(pitch[:, None] > 0., keep, 1.)


def comb(clean, reference=None, resolve_octaves=False):
    local = ndimage.gaussian_filter1d(clean, 15., axis=1, mode='nearest')
    whitened = clean/(.0008+local)**.56
    peak = np.maximum(.008, whitened.max(axis=1)) if reference is None else reference
    weights = np.minimum(1.4, whitened/peak[:, None])
    sampled = weights[:, LO]*(1.-FRAC) + weights[:, LO+1]*FRAC
    sampled *= (BINS < len(HZ)-1)
    # The odd partials distinguish a fundamental from a spurious octave below it.
    weighted = sampled*WEIGHT
    summed = weighted.sum(axis=2)/WEIGHT.sum()
    odd = weighted[:, :, ::2].sum(axis=2)/WEIGHT[::2].sum()
    second = np.partition(sampled, -2, axis=2)[:, :, -2]
    third = np.partition(sampled, -3, axis=2)[:, :, -3]
    salience = .51*summed + .22*odd + .17*second + .10*third
    if resolve_octaves:
        # An overtone at 2f cannot explain peaks at f, 3f, 5f and 7f.
        # Two such peaks can still identify f when the second harmonic is loudest.
        octave = 12*len(OFFSETS)
        odd_pair = np.partition(sampled[:, :, ::2], -2, axis=2)[:, :, -2]
        proof = np.clip((odd_pair[:, :-octave]-.14)/.42, 0., 1.)
        salience[:, octave:] *= 1.-.42*proof
    salience = salience.reshape(len(clean), len(NOTES), len(OFFSETS))
    best = salience.argmax(axis=2)
    strength = salience.max(axis=2)
    return strength, (NOTES[None, :]+OFFSETS[best]).astype('f4'), peak


def evidence(target, lead, instruments):
    spill = (.13*lead)**2 + (.16*instruments)**2
    ratio = target/np.sqrt(target**2 + spill + 1.e-12)
    return target*(.07 + .93*ratio**1.5)


def db_peak(magnitude):
    return 20.*np.log10(np.maximum(1.e-8, magnitude.max(axis=1)))


def level_weight(level, floor):
    return np.clip((level-floor)/11., 0., 1.)


def track(strength, fine, gate, minimum):
    """Choose a continuous route, allowing an explicit rest at every frame."""
    n = len(NOTES)
    cost = .30 + np.minimum(2.35, .15*abs(NOTES[:, None]-NOTES))
    np.fill_diagonal(cost, 0.)
    cost = np.pad(cost, ((0, 1), (0, 1)), constant_values=.84)
    cost[-1, -1] = 0.
    log_evidence = np.log(np.maximum(.002, np.column_stack((strength, np.full(len(strength), gate)))))
    previous = np.zeros(n+1)
    parents = np.empty(log_evidence.shape, 'u1')
    for i, row in enumerate(log_evidence):
        options = previous[:, None] - cost
        parents[i] = options.argmax(axis=0)
        previous = options.max(axis=0) + row
        previous -= previous.max()
    state = previous.argmax()
    path = np.empty(len(strength), int)
    for i in range(len(path)-1, -1, -1):
        path[i], state = state, parents[i, state]
    note, power = np.zeros((2, len(path)), 'f4')
    active = np.flatnonzero(path < n)
    note[active] = fine[active, path[active]]
    power[active] = np.clip((strength[active, path[active]]-.45*gate)/(.57-.45*gate), .12, 1.)
    for a, b in np.flatnonzero(np.diff(np.r_[False, note > 0., False])).reshape(-1, 2):
        if b-a < minimum:
            note[a:b] = power[a:b] = 0.
        else:
            note[a:b] = ndimage.median_filter(note[a:b], 3, mode='nearest')
    return np.column_stack((note, power))


def analyze():
    arrangement = HERE.parent/'v7.2'/'data'/'arrangement.npz'
    with np.load(arrangement) as score:
        count = len(score['bass'])
        notes, audio_sha, midi_sha = score['notes'], str(score['audio_sha']), str(score['midi_sha'])
    if sha256(next((ROOT/'music').glob('*.mp3')).read_bytes()).hexdigest() != audio_sha:
        raise ValueError('录音与引用谱的时间轴不一致')
    with np.load(HERE.parent/'v7'/'data'/'music.npz') as old:
        seeds = [np.column_stack((old[name], old[name+'_power'])) for name in ('lead', 'backing')]
    indices = np.arange(count)
    written = np.zeros(count, 'f4')
    for start, stop, pitch in notes:
        written[(indices >= start*FPS) & (indices < stop*FPS)] = pitch
    sung = ndimage.maximum_filter1d((written > 0.).astype('f4'), 35, mode='nearest')
    seed_note, seed_power = seeds[1].T
    support = np.exp(-.5*((NOTES[None, :]-seed_note[:, None])/.95)**2)*seed_power[:, None]
    context = ndimage.gaussian_filter1d(support, 18., axis=0, mode='nearest')

    paths = [next(STEMS.glob(f'{n:02d} *.flac')) for n in range(1, 6)]
    lead, backing = (read_stem(path) for path in paths[:2])
    instruments = read_stem(paths[2])
    for path in paths[3:]:
        instruments += read_stem(path)
    if not (lead.shape == backing.shape == instruments.shape and
            abs(len(lead)/RATE-count/FPS) < .04):
        raise ValueError('分轨、声道或帧数未对齐')
    windows = [centered_windows(part) for part in (lead, backing, instruments)]
    del lead, backing, instruments
    taper = np.hanning(WINDOW).astype('f4')
    matrix = np.zeros((3, count, len(NOTES)), 'f4')
    pitches = np.zeros_like(matrix)
    starts = range(0, count, BATCH)
    def spectra(section):
        return tuple(features(w[section], taper) for w in windows)

    for start in starts:
        section = slice(start, min(count, start+BATCH))
        l, b, a = spectra(section)
        for lane, spec, spill, floor in ((0, l, b, -59.), (1, b, l, -56.5)):
            clean = evidence(spec, spill, a)
            strength, fine, _ = comb(clean, resolve_octaves=lane == 1)
            guidance, confidence = seeds[lane][section].T
            proximity = np.exp(-.5*((fine-guidance[:, None])/1.05)**2)
            strength *= 1.+(.16 if lane else .32)*confidence[:, None]*proximity
            if lane == 0:
                strength *= 1.+.25*np.exp(-.5*((fine-written[section, None])/1.8)**2)
            else:
                strength *= 1.+.46*context[section]
            level = db_peak(clean)
            # An unscored vocal entrance needs enough independent energy to stand out.
            isolation = level_weight(level-db_peak(a), -16.)
            presence = np.maximum(sung[section], level_weight(level, -40.)*isolation)
            matrix[lane, section] = strength*(level_weight(level, floor)*(.30+.70*presence))[:, None]
            pitches[lane, section] = fine

    lead = track(matrix[0], pitches[0], .19, 3)
    backing = track(matrix[1], pitches[1], .216, 4)
    for start in starts:
        section = slice(start, min(count, start+BATCH))
        l, b, a = spectra(section)
        clean = evidence(b, l, a)
        local = ndimage.gaussian_filter1d(clean, 15., axis=1, mode='nearest')
        reference = np.maximum(.008, (clean/(.0008+local)**.56).max(axis=1))
        residual = suppress_partials(clean, backing[section, 0])
        # A second colour needs support independent of both the first voice and lead spill.
        residual = suppress_partials(residual, lead[section, 0])
        strength, fine, _ = comb(residual, reference)
        matrix[2, section] = strength*level_weight(db_peak(residual), -52.)[:, None]
        pitches[2, section] = fine
    extra = track(matrix[2], pitches[2], .245, 7)
    extra[backing[:, 0] == 0.] = 0.
    with np.load(HERE.parent/'v1'/'data'/'motion.npz') as clock:
        phase = float(clock['phase'])
    out = HERE/'data'/'vocal_contours.npz'
    out.parent.mkdir(exist_ok=True)
    np.savez_compressed(out, lead=lead, backing=backing, extra=extra, fps=FPS, phase=phase,
                        audio_sha=audio_sha, midi_sha=midi_sha,
                        stem_sha=[sha256(p.read_bytes()).hexdigest() for p in paths])
    for name, voice in zip(('lead', 'backing', 'additional harmony'), (lead, backing, extra)):
        print(f'{name}: {np.count_nonzero(voice[:, 0])/FPS:.2f} s')
    for t in (10.15, 50.67, 51.31, 51.63, 51.83, 52.03, 78.5, 101.95, 124.6):
        print(f'{t:6.2f}', [v[round(t*FPS)].round(2).tolist() for v in (lead, backing, extra)])


if __name__ == '__main__':
    analyze()
