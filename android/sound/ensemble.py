"""Tiny acoustic instruments for Monster Office. Everything starts as air or a string."""
from math import pi

import numpy as np
from scipy import signal

SR = 48_000
TAU = 2 * pi


def clock(seconds):
    return np.arange(round(SR * seconds)) / SR


def pitch(key):
    return 440 * 2 ** ((key - 69) / 12)


def band(x, lo, hi):
    sos = signal.butter(2, [lo, hi], 'bandpass', fs=SR, output='sos')
    return signal.sosfilt(sos, x, axis=0)


def grain(rng, t, lo, hi):
    n = band(rng.standard_normal(len(t)), lo, hi)
    return n / (np.std(n) + 1e-9)


def ramp(t, dur):
    return .5 - .5 * np.cos(pi * np.clip(t / dur, 0, 1))


def release(t, start, dur):
    return 1 - ramp(t - start, dur)


def modes(t, f, ratios, amplitudes, decay, stretch=0., phase=0.):
    """Damped modes. f may also be an integrated pitch contour."""
    wave = np.zeros_like(t)
    cycles = TAU * f * t if np.ndim(f) == 0 else TAU * f
    for r, a, d in zip(ratios, amplitudes, decay, strict=True):
        wave += a * np.sin(cycles * (r + stretch * r ** 3) + phase * r) * np.exp(-t / d)
    return wave


def tine(rng, f, gate, strength, kind):
    # Rubber heads on a steel tine, a felt-tipped mallet on rosewood, or
    # glass. Individual bars speak for quite different lengths of time.
    colors = {
        'reedkey': ([1, 2.005, 3.001, 5.02, 6.04], [1, .18, .21, .065, .048],
                    [1.30, .32, .43, .14, .077], .009, .39),
        'marimba': ([1, 4.013, 9.68, 13.91], [1, .24, .12, .025],
                    [.32, .071, .02, .009], .002, .16),
        'celesta': ([1, 2.001, 3.988, 5.313, 7.21], [1, .27, .106, .10, .047],
                    [.69, .45, .11, .031, .018], .004, .33),
        'glass': ([1, 1.003, 2.686, 4.3, 6.8], [.72, .34, .18, .062, .024],
                  [1.51, 1.02, .43, .17, .12], .014, .55),
        'vibes': ([1, 4.012, 10.11, 14.4], [1, .18, .043, .021],
                  [.97, .138, .06, .022], .006, .49),
    }
    ratios, a, d, onset, tail = colors[kind]
    t = clock(gate + tail)
    a = [v * (1 if i == 0 else strength) for i, v in enumerate(a)]
    x = modes(t, f, ratios, a, d)
    if kind == 'reedkey':
        x = np.tanh(x * 1.38) * .95
        x += .107 * np.sin(TAU * f * t * 1.0021) * np.exp(-t / .91)
    if kind == 'vibes':
        x *= .94 + .06 * np.sin(TAU * 4.27 * t)
    tap = grain(rng, t, 490, 3620) * np.exp(-t / .011)
    return (x * ramp(t, onset) + .048 * tap * ramp(t, .0009)) * release(t, gate, tail)


def string(rng, f, gate, strength, kind):
    # Plucked strings: the bridge and the moving hand alternate with the
    # damped hammer of the piano. Pitch settles and partials die at different rates.
    bass = kind == 'bass'
    felt = kind == 'felt'
    short = kind == 'mando'
    tail = .37 if felt else .22 if bass else .14 if short else .31
    t = clock(gate + tail)
    if bass:
        amplitudes = [1, .69, .43, .23, .101, .066, .056, .032, .016, .013, .01]
        decay, onset, stretch, bridge = .437, .010, .000087, .039
    elif felt:
        amplitudes = [1, .507, .292, .154, .176, .09, .043, .039, .019, .016, .008]
        decay, onset, stretch, bridge = 1.42, .0067, .000148, .039
    elif short:
        amplitudes = [.85, .64, .42, .32, .24, .122, .063, .052, .030]
        decay, onset, stretch, bridge = .281, .002, .00010, .055
    else:
        amplitudes = [.99, .64, .38, .28, .221, .142, .11, .067, .04, .035, .022]
        decay, onset, stretch, bridge = .57, .003, .000028, .065
    # Pick nearer the neck for one stroke and the bridge for another.
    contact = rng.uniform(.162, .332)
    bend = .028 if bass else .0011 if felt else .009
    phase = f * (t + bend * .045 * (1 - np.exp(-t / .045)))
    vals = []
    for i, a in enumerate(amplitudes):
        position = 1 if felt or i == 0 else .19 + .91 * abs(np.sin((i + 1) * pi * contact))
        vals.append(position * a * rng.uniform(.91, 1.07) * (1 if not i else strength))
    x = modes(t, phase, range(1, 1 + len(vals)), vals,
              [decay / (1 + i * (.43 if bass else .64)) for i in range(len(vals))], stretch)
    if felt or short:
        ratio = rng.uniform(1.0008, 1.0026)
        unison = modes(t, phase * ratio, (1, 2, 3), (.361, .212, .126), (.836, .51, .25), stretch)
        x = x * .73 + unison
    if felt:
        # A third string and a little bridge coupling give the decay motion.
        x += modes(t, phase * .9982, (1, 2, 4), (.118, .082, .032),
                   (1.46, .91, .436), stretch, .81)
        x *= .86
    low, high = (90, 1890) if bass or felt else (260, 6100)
    touch = grain(rng, t, low, high) * np.exp(-t / (.034 if bass else .013))
    body = band(x, 85 if bass else 180, 240 if bass else 455)
    click = np.sin(TAU * t * (92 if bass else 194)) * np.exp(-t / .029)
    if felt:
        # The hammers stop on felt under the keys. Include both impact
        # and the quiet rise of the lever after the finger releases.
        click += band(touch, 87, 378) * 4
        click += np.interp(t - gate, t, touch, left=0) * .263
    elif not bass:
        # The wound string briefly scrapes against the player's finger.
        x += np.sin(TAU * 1193 * t) * np.exp(-t / .014) * .069
        click += np.interp(t - gate, t, touch, left=0) * .46
    return ((x + .14 * body) * ramp(t, onset) + (bridge * touch + .069 * click)
            * ramp(t, .0013)) * release(t, gate, tail)


def wind(rng, f, gate, strength, kind):
    # A breath that rises to pitch and a delayed, hand-shaped vibrato.
    pad = kind == 'organ'
    tail = .61 if pad else .18
    t = clock(gate + tail)
    rate = rng.uniform(4.1, 5.65)
    onset = min(gate * .53, .29 if pad else .073)
    vibrato = (.0015 if pad else .0052) * np.sin(TAU * rate * t) * ramp(t, .51)
    drift = -.002 if pad else -.019 * np.exp(-t / .038)
    phi = TAU * f * np.cumsum(1 + drift + vibrato) / SR
    if pad:
        x = .53 * np.sin(phi) + .34 * np.sin(phi * 1.005) + .37 * np.sin(phi * .996)
        x += .32 * np.sin(phi * 2.001) + .113 * np.sin(phi * 3.0001)
    else:
        airy = kind == 'flute'
        odds = [.92, .13, .082, .025, .021] if airy else [.88, .10, .39, .058, .104]
        x = sum(a * np.sin((k + 1) * phi) for k, a in enumerate(odds))
        x *= .966 + .034 * np.sin(TAU * rate * t + .8)
        x += (.013 if airy else .0095) * grain(rng, t, 870, 6100)
    return x * (.8 + .2 * strength) * ramp(t, onset) * release(t, gate, tail)


def note(rng, instrument, key, seconds, velocity):
    fn = string if instrument in ('bass', 'nylon', 'felt', 'mando') else (
        wind if instrument in ('clarinet', 'flute', 'organ') else tine)
    f = pitch(key + rng.normal(0, .017))
    return fn(rng, f, seconds, .47 + .64 * velocity, instrument)


def beat(rng, kind):
    """Hand percussion. Include the fingertip, shell response, and rattle."""
    if kind == 'heel':
        t = clock(.32)
        f = rng.uniform(71, 75)
        phase = TAU * (f * t + 1.61 * (1 - np.exp(-t / .018)))
        x = np.sin(phase) + .26 * np.sin(2.16 * phase)
        x = x * np.exp(-t / .061) + .17 * grain(rng, t, 180, 1050) * np.exp(-t / .009)
    elif kind in ('rim', 'clave', 'tom', 'bongo'):
        t = clock(.27)
        f = {'rim': 456, 'clave': 895, 'tom': 157, 'bongo': 274}[kind] * rng.uniform(.976, 1.024)
        body = kind in ('tom', 'bongo')
        d = .078 if body else .027
        phase = f * (t + .0025 * (1 - np.exp(-t / .023)))
        x = modes(t, phase, (1, 1.49, 2.34, 3.49), (.92, .65, .33, .28),
                  (d, .76 * d, .36 * d, .17 * d))
        x += .51 * grain(rng, t, 810, 4810) * np.exp(-t / (.019 if kind == 'rim' else .008))
    elif kind == 'brush':
        t = clock(.39)
        x = grain(rng, t, 380, 4850) * np.exp(-t / .074)
        x += .49 * np.sin(TAU * 198 * t) * np.exp(-t / .055)
        x += .17 * grain(rng, t, 6200, 11300) * np.exp(-t / .078)
    elif kind == 'sweep':
        t = clock(.6)
        # A moving brush on a skin has a low resonant swish with a few
        # bristles briefly coming into sharper focus as the wrist turns.
        x = (.41 * grain(rng, t, 230, 1480) + .09 * grain(rng, t, 3500, 8100))
        x *= (np.sin(pi * t / .6) ** 1.63 * (1 + .141*np.sin(38*t)))
    elif kind in ('egg', 'sand'):
        t = clock(.201)
        d = rng.uniform(.025, .037) if kind == 'egg' else rng.uniform(.046, .057)
        x = grain(rng, t, 3700, 10700) + .37 * grain(rng, t, 1260, 4100)
        x *= np.exp(-t / d) * ramp(t, .014 if kind == 'egg' else .048)
    else:
        raise ValueError(kind)
    return x * ramp(t, .0015) * release(t, t[-1] - .021, .021)


def space(dry, size, wet):
    """A small stereo room with lateral reflections and a diffuse, dark tail."""
    rng = np.random.default_rng(147)
    t = clock(size)
    mono = dry.mean(axis=1)
    mix = dry.copy()
    for ear in range(2):
        ir = grain(rng, t, 190, 4650) * np.exp(-7.13 * t / size) * ramp(t - .012, .061)
        ir += .63 * grain(rng, t, 160, 1240) * np.exp(-5.87 * t / size) * ramp(t - .024, .069)
        ir *= .75 / np.linalg.norm(ir)
        for delay, gain in [(.011, .36), (.019, -.28), (.027, .19), (.046, .18), (.060, -.14)]:
            ir[round((delay + rng.uniform(-.0026, .0026)) * SR)] += gain
        spread = signal.oaconvolve(mono, ir)
        mix[:, ear] += wet * spread[:len(mix)]
        # Fold the room over the same boundary as the played notes.
        mix[:len(ir) - 1, ear] += wet * spread[len(mix):]
    return mix
