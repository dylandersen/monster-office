"""Lightweight monster chatter using a vocal tract and a puff of air.

All four characters share a pulse generator and a moving bank of resonators.
Each has its own throat size, glottal shape and rhythms. No recordings.
"""

import numpy as np
from scipy import signal
from scipy.interpolate import PchipInterpolator

SR = 48_000
MS = SR // 1000
# Formant scale, glottal opening, breathiness, subharmonic, consonant length.
_VOICES = [
    (1.20, .68, .26, .077, .96),   # bright and inquisitive
    (1.04, .76, .22, .096, 1.17),  # rounded and unhurried
    (.817, .63, .29, .361, 1.09),  # deep and gravelly
    (1.36, .74, .44, .103, .79),   # light, quick and fluttery
]

# Mouth positions. Each vowel or glide sets five resonances in Hz.
_TRACT = {
    'a': (777, 1385, 2500, 3430, 4550),
    'e': (551, 1875, 2500, 3450, 4600),
    'i': (342, 2210, 2960, 3720, 4650),
    'o': (541, 957, 2370, 3210, 4250),
    'u': (374, 885, 2180, 3230, 4120),
    'y': (389, 2060, 2700, 3420, 4560),
    'r': (475, 1320, 1810, 3290, 4400),
    'l': (437, 1234, 2630, 3510, 4560),
    'n': (315, 1670, 2470, 3390, 4310),
    'm': (288, 969, 2190, 3400, 4530),
    'w': (338, 741, 2120, 3150, 4020),
}

# Burst length (ms), centre frequency, pressure, and articulator.
_ONSET = {
    'b': (32, 870, .14, 'm'), 'p': (39, 1190, .18, 'm'),
    'd': (29, 2290, .14, 'n'), 't': (41, 2920, .17, 'n'),
    'g': (34, 1120, .13, 'r'), 'k': (44, 2010, .19, 'r'),
    's': (61, 3220, .117, 'i'), 'f': (52, 2250, .102, 'u'),
}


def _curve(t, x, y):
    return PchipInterpolator(x, y)(t)


def _noise(rng, count, freq):
    band = signal.butter(2, [freq*.56, freq*1.47], fs=SR, btype='bandpass', output='sos')
    breath = signal.sosfilt(band, rng.normal(size=count))
    return breath / np.std(breath)


def _glottis(phase, opening, crest):
    # Differentiate a smooth rise and a faster closing stroke, followed
    # by silence until the next pulse. The opening changes with pressure.
    p = phase % 1
    top = opening * crest
    rise = .5*np.pi/top * np.sin(np.pi*p/top)
    fall = -.5*np.pi/(opening-top) * np.sin(.5*np.pi*(p-top)/(opening-top))
    return np.where(p < top, rise, np.where(p < opening, fall, 0.))


def _resonate(x, formant, width):
    # Track phase through each pitch slide, without block boundary clicks.
    # A rotating pole pair acts like a moving resonator with unit DC gain.
    r = np.exp(-np.pi*width/SR)
    omega = formant*(2*np.pi/SR)
    carrier = np.exp(1j*omega.cumsum())
    z = signal.lfilter([1.], [1., -r], x*carrier.conj())
    gain = ((1-r)**2 + 2*r*(1-np.cos(omega))) / (r*np.sin(omega))
    return (carrier*z).imag * gain


def _mouth(flow, formants, widths, size):
    for f, bw in zip(formants.T, widths, strict=True):
        flow = _resonate(flow, f, bw*size)
    voice = signal.sosfilt(signal.butter(2, 87, 'highpass', fs=SR, output='sos'), flow)
    # Ease the jumps in pressure as a harmonic crosses the first formant.
    energy = signal.sosfiltfilt(signal.butter(2, 19, fs=SR, output='sos'), voice**2)
    return voice / np.sqrt(np.maximum(energy, 0.) + .071*np.mean(voice**2))


def _speak(persona, rng, word, duration, entry, accent, exit_pitch):
    size, opening, breath, rough, speed = persona
    n = duration*MS
    t = np.linspace(0., 1., n)
    consonant, vowels = word[0], word[1:]
    dt, center, level, mouth = _ONSET.get(consonant, (43, 0, 0, consonant))
    stop = consonant in 'bpdtgk'
    onset = min(.33, dt*speed/duration)
    if consonant in 'fs':
        mouth = vowels[0]
    transition = min(.484, onset + 44./duration)
    end = .89 if vowels[-1] in 'mn' else .792
    vowel_times = np.linspace(transition, end, len(vowels))
    shapes = np.array([_TRACT[v] for v in mouth+vowels+vowels[-1]]) * size
    shapes *= rng.uniform(.952, 1.048, 5)
    formants = PchipInterpolator([0, *vowel_times, 1], shapes, axis=0)(t)

    def flutter(count):
        return _curve(t, np.linspace(0., 1., count), rng.normal(size=count))

    peak = np.clip(onset+.107+rng.uniform(-.071, .08), .167, .526)
    bend = .143 if exit_pitch > accent else .254
    tail = exit_pitch + (accent-exit_pitch)*bend
    pitch = _curve(t, [0, peak, .793, 1], [entry, accent, tail, exit_pitch*.909])
    pitch *= 1 + .019*flutter(max(5, duration//72)) + .007*flutter(max(12, duration//7))
    if size > 1.3:
        pitch *= 1 + .039*np.sin(t*duration*.068)*np.sin(np.pi*t)
    phase = (pitch/SR).cumsum()
    flow = _glottis(phase, opening, .712 + .015*flutter(6))
    flow *= 1 + .115*flutter(10) + rough*np.sin(np.pi*phase-.751)

    # A short passage of unvoiced air goes through the same mouth first.
    lag = .43 if consonant in 'bdg' else .86 if center else 0.
    attack = onset*lag
    voiced = np.clip((t-attack)*duration/39, 0., 1.) * np.clip((1-t)*duration/46, 0., 1.)
    pressure = breath*(.71+1.45*np.sin(np.pi*phase)**2) + (1.-voiced)*.693
    flow = flow*voiced + pressure*rng.normal(size=n)
    formants[:, 0] = np.maximum(formants[:, 0], 1.04*pitch)
    formants *= (1.+.011*flutter(9))[:, None]
    voice = _mouth(flow, formants, [149, 196, 271, 343, 478], size)
    if stop:
        envelope = _curve(t, [0, attack*.8, attack+.146, .562, .732, 1], [0., .053, .79, 1., .59, 0.])
    else:
        lift = .32 if consonant in 'mn' else .51
        tail = .438 if vowels[-1] in 'mn' else .546
        envelope = _curve(t, [0, .127, .421, .736, 1], [0., lift, 1., tail, 0.])
    if consonant == 'r':
        envelope *= 1.-.217*np.cos(t*duration*.145)*np.clip(1.21-t/onset, 0., 1.)
    if consonant in 'fs':
        envelope *= np.clip((t-attack)*duration/38., 0., 1.)
    envelope *= 1 + .054*flutter(9)
    voice += _noise(rng, n, 1490*size)*breath*.156*(1.7-voiced)
    if consonant in 'mn' or vowels[-1] in 'mn':
        # Closed lips take the edge off the high partials.
        amount = np.clip(1.-t/transition, 0., 1.) if consonant in 'mn' else 0.
        if vowels[-1] in 'mn':
            amount = np.minimum(1., amount+np.clip((t-.49)*2.8, 0., 1.))
        low = signal.sosfilt(signal.butter(2, 1130, fs=SR, output='sos'), voice)
        voice += amount*(low-voice)*.625
    voice *= envelope
    if center:
        puff = _noise(rng, n, center*size)
        at = [0., .272 if stop else .51, 1., 1.59]
        gate = _curve(np.minimum(t/onset, 1.59), at, [0, 1, .193, 0])
        voice += puff*gate*level
    return voice


def _laugh(persona, rng, pattern):
    # One continuous voiced exhale, including the gaps between chuckles.
    size, opening, breath, rough, _ = persona
    closed, opened, pulses = pattern
    ms = max(a+d for a, d, _, _ in pulses) + 81
    n = ms*MS
    t = np.arange(n)/MS

    def flutter(step):
        nodes = np.linspace(0, ms, ms//step+2)
        return _curve(t, nodes, rng.standard_normal(len(nodes)))

    amplitude, push, accent, air = np.zeros((4, n))
    for start, length, frequency, power in pulses:
        u = np.clip((t-start)/length, 0., 1.)
        pulse = power*(u/.344)**1.73*((1-u)/.656)**3.3
        amplitude += pulse
        push += np.sin(u*np.pi)**1.45*power
        accent += pulse*frequency*(1.166-.411*u+.078*np.sin(u*7.09))
        air += np.sin(np.pi*u)**.59*power
    pitch = (accent+.073*pulses[0][2]*.733)/(amplitude+.073)
    pitch *= 1 + .027*flutter(34) + .009*flutter(8)
    # The round-voiced character squeaks up, then opens the mouth on
    # the last chuckle. Other characters keep the same two vowel shapes.
    if opened == 'o':
        pitch *= 1.+.192*np.sin(np.pi*t/ms)
    phase = (pitch/SR).cumsum()
    flow = _glottis(phase, opening, .71+.026*flutter(30))
    flow *= 1+(.114+rough*.45)*np.sin(np.pi*phase-.4)+.12*flutter(11)
    flow *= np.clip(amplitude*2.36, 0., 1.)
    flow += (breath+.83-.421*amplitude)*rng.normal(size=n)
    aperture = np.clip(.311+.64*amplitude+.172*flutter(143), .05, 1)
    tract = np.array(_TRACT[closed])
    formants = tract + aperture[:, None]*(np.array(_TRACT[opened])-tract)
    if opened == 'o':
        formants += np.clip((t-253)/300,0.,1.)[:, None]*(np.array(_TRACT['a'])-np.array(_TRACT['o']))
    formants *= size*(1+.021*flutter(110))[:, None]
    formants[:, 0] = np.maximum(1.16*pitch, formants[:, 0])
    voice = _mouth(flow, formants, [183, 208, 284, 377, 461], size)
    voice *= .769*amplitude+.126*push
    exhale = _curve(t/ms, [0, .061, .21, .69, .875, 1], [0., .084, .036, .025, .061, 0.])
    voice += _noise(rng, n, 845*size)*(.118*air+exhale)
    voice += _noise(rng, n, 1930*size)*(.041*air+.29*exhale)
    return voice


def render():
    """Return 24 dry, mono, 48 kHz utterances as float32 arrays."""
    clips = {}
    for i, (persona, lines) in enumerate(zip(_VOICES, _LINES, strict=True)):
        for index, (name, phrase_data) in enumerate(lines.items()):
            rng = np.random.default_rng(71023+183*i+index)
            if name == 'laugh':
                phrase = _laugh(persona, rng, phrase_data)
            else:
                phrase = np.zeros(max(start+ms for start, ms, *_ in phrase_data)*MS)
                for start, ms, word, f0, f1, f2, volume in phrase_data:
                    y = _speak(persona, rng, word, ms, f0, f1, f2)
                    p = start*MS
                    phrase[p:p+len(y)] += volume*y
                # Soft air between the syllables, ending on a single breath.
                n = len(phrase)
                t = np.linspace(0., 1., n)
                hush = _curve(t, [0, .045, .214, .674, .91, 1], [0., .41, .216, .239, .632, 0.])
                phrase += hush*_noise(rng, n, 938*persona[0])*.087
            cutoff = 2580*persona[0] if name == 'laugh' else 2860*min(1.086, persona[0])
            phrase = np.tanh(.278*phrase)
            phrase = signal.sosfilt(signal.butter(2, cutoff, fs=SR, output='sos'), phrase)
            phrase[-MS*16:] *= np.cos(np.linspace(0., .5*np.pi, MS*16))**2
            clips[f'voice-{i+1}-{name}'] = (phrase*.75/np.max(abs(phrase))).astype('float32')
    return clips


# Each syllable lists start and length (ms), articulation, entry / accent /
# exit pitch (Hz), and pressure. A laugh gives the closed and open vowels,
# followed by its diaphragm pulses as (start, length, pitch, pressure).
_LINES = [
    dict(
        hello=[(0, 247, 'bi', 252, 304, 266, .74), (171, 421, 'leo', 269, 376, 259, 1)],
        ask=[(0, 225, 'ri', 271, 266, 211, .76), (173, 358, 'wou', 248, 319, 419, 1)],
        reply=[(0, 187, 'ne', 273, 319, 264, .699), (121, 309, 'pom', 276, 326, 191, 1)],
        joy=[(0, 171, 'ti', 276, 346, 291, .66), (148, 196, 'wa', 299, 387, 318, .74),
             (274, 442, 'lii', 326, 437, 293, 1)],
        laugh=('e', 'a', ((7, 137, 297, .567), (132, 201, 391, 1),
                           (273, 191, 361, .769), (411, 236, 313, .411))),
        think=[(0, 493, 'mm', 247, 273, 203, .76), (488, 223, 'mo', 214, 281, 259, .61)],
    ),
    dict(
        hello=[(0, 257, 'wa', 169, 241, 192, .84), (183, 382, 'bo', 195, 276, 163, 1)],
        ask=[(0, 171, 'no', 211, 224, 186, .67), (143, 163, 'bi', 181, 231, 201, .71),
             (267, 344, 'wu', 194, 244, 344, 1)],
        reply=[(0, 193, 'du', 202, 278, 235, .81), (134, 352, 'bam', 245, 251, 149, 1)],
        joy=[(0, 209, 'wu', 175, 201, 191, .57), (171, 310, 'wa', 202, 341, 309, 1),
             (412, 293, 'lu', 307, 372, 263, .86)],
        laugh=('u', 'o', ((7, 238, 235, .766), (178, 258, 302, 1), (363, 321, 224, .728))),
        think=[(0, 187, 'mo', 201, 189, 159, .567), (173, 549, 'wum', 174, 217, 147, 1)],
    ),
    dict(
        hello=[(0, 253, 'gro', 109, 145, 121, .88), (184, 388, 'mo', 131, 182, 113, 1)],
        ask=[(0, 243, 'mm', 137, 128, 125, .58), (225, 415, 'rao', 117, 144, 233, 1)],
        reply=[(0, 231, 'bo', 130, 164, 161, .818), (187, 356, 'gum', 149, 147, 97, .98)],
        joy=[(0, 213, 'gu', 133, 155, 128, .66), (166, 179, 'le', 151, 180, 192, .69),
             (307, 431, 'rao', 168, 235, 136, 1)],
        laugh=('r', 'a', ((11, 198, 122, .31), (217, 290, 184, 1),
                           (432, 328, 163, .813), (738, 249, 127, .355))),
        think=[(0, 451, 'rum', 126, 155, 91, .86), (368, 364, 'mm', 94, 131, 104, .78)],
    ),
    dict(
        hello=[(0, 152, 'si', 318, 406, 329, .72), (126, 159, 'wi', 371, 389, 329, .79),
               (236, 254, 'yo', 337, 448, 326, 1)],
        ask=[(0, 236, 'yin', 324, 372, 273, .657), (177, 302, 'fi', 296, 341, 456, 1)],
        reply=[(0, 153, 'ri', 335, 402, 365, .78), (105, 293, 'tu', 396, 362, 248, 1)],
        joy=[(0, 154, 'pi', 322, 411, 374, .596), (142, 156, 'se', 344, 429, 421, .7),
             (251, 392, 'wui', 376, 465, 327, 1)],
        laugh=('i', 'e', ((11, 188, 431, 1), (141, 123, 412, .714), (249, 146, 447, .913),
                           (350, 197, 401, .72), (533, 237, 369, .361))),
        think=[(0, 283, 'ni', 298, 342, 287, .71), (231, 421, 'yum', 306, 384, 269, .83)],
    ),
]
