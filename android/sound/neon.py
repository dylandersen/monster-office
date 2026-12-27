"""Afterglow Arcade. The live player is the fourth voice of Neon Quartet.

One bar per string, one eighth per character. All hit positions are integer
sample offsets. There is no swing, rate adjustment or preroll on this track.
"""
import numpy as np

from ensemble import SR, TAU, beat, clock, grain, modes, note, pitch, ramp, release, space

BPM = 120
STEP = SR * 30 // BPM
CHART = (
    '........', '0...2...', '1...3...', '0.1.2.3.',
    '3.2.1.0.', '0..1.2..', '3..2.1..', '0.20.3..',
    '1.31.0..', '0.2.1.3.', '2.0.3.1.', '0..12.3.',
    '3..21.0.', '0.121.3.', '3.212.0.', '01.2.3.2',
    '32.1.0.1', '0.231.2.', '1.320.1.', '02.13.0.',
    '31.20.3.', '0.123.2.', '31.20.1.', '0.......',
)
PADS = (62, 65, 69, 72)
FRAMES = 8 * len(CHART) * STEP


def hits():
    for bar, slots in enumerate(CHART):
        for slot, lane in enumerate(slots):
            if lane != '.':
                yield (bar * 8 + slot) * STEP, int(lane)


def pad(lane):
    """Rubber, polished wood, celesta and glass. Keep the contact at frame 0."""
    rng = np.random.default_rng(224 + lane)
    f = pitch(PADS[lane])
    t = clock([.236, .199, .215, .232][lane])
    ratios, a, d = [
        ((1, 2, 3.016, 4.01), (1, .48, .21, .061), (.071, .051, .033, .026)),
        ((1, 2, 4.021, 6.79), (1, .31, .286, .095), (.069, .055, .026, .013)),
        ((1, 1.995, 3.014, 5.3), (1, .343, .155, .084), (.082, .056, .033, .013)),
        ((1, 1.006, 2.66, 4.2), (.74, .32, .17, .098), (.096, .082, .034, .025)),
    ][lane]
    cycles = f * (t + (.00111 - lane*.000224) * (1-np.exp(-t/.009)))
    x = modes(t, cycles, ratios, a, d)
    # The same switch under each glass cap, with a slightly different shell.
    x += .104 * grain(rng, t, 616 + lane*210, 5354) * np.exp(-t/.009)
    x += .182 * np.sin(TAU*f*.503*t) * np.exp(-t/.035)
    return x * ramp(t, .00094) * release(t, t[-1]-.047, .047)


def _kick(rng):
    t = clock(.262)
    phase = TAU * (58*t + 2.17*(1-np.exp(-t/.018)))
    x = np.tanh(1.37*np.sin(phase) + .271*np.sin(2*phase))
    x += .186 * grain(rng, t, 460, 3800) * np.exp(-t/.005)
    return x * np.exp(-t/.063) * ramp(t, .00097) * release(t, .21, .05)


def _snap(rng):
    t = clock(.176)
    x = .63 * np.sin(TAU*(192*t+.564*(1-np.exp(-t/.013))))*np.exp(-t/.037)
    for offset, amp in [(0,.49),(.007,.335),(.013,.28)]:
        x += amp * grain(rng, t, 920, 6420) * ramp(t-offset,.001) * np.exp(-(t-offset)/.032)
    return x * ramp(t, .00091) * release(t,.133,.039)


def _bass(key, length):
    t = clock(length)
    f = pitch(key)
    phase = TAU*f*(t+.0013*(1-np.exp(-t/.038)))
    body = np.sin(phase)+.238*np.sin(phase*2)+.213*np.sin(phase*3.005)
    snap = (.349*np.sin(phase*2)+.104*np.sin(phase*5))*np.exp(-t/.044)
    return np.tanh(body+snap) * ramp(t,.006) * release(t,length-.071,.068) * np.exp(-t/.442)


def _light(key, length):
    t = clock(length)
    f = pitch(key)
    phase = TAU*f*t
    # A luminous pluck behind the beat with a hollow, detuning tail.
    x = .55*np.sin(phase+.537*np.sin(phase*2)*np.exp(-t/.049))
    x += .221*np.sin(phase*1.004)+.21*np.sin(phase*.996)
    x += (.33*np.sin(phase*2.001)+.171*np.sin(phase*3))*np.exp(-t/.123)
    return x * np.exp(-t/.421) * ramp(t,.007) * release(t,length*.67,length*.32)


def _halo(key, duration):
    """An airy synth voice for the long notes behind the call and response."""
    t = clock(duration)
    f = pitch(key) * (1 + .0025*np.sin(TAU*4.22*t)*ramp(t,.54))
    phase = TAU*np.cumsum(f)/SR
    x = .582*np.sin(phase)+.244*np.sin(phase*1.004)+.234*np.sin(phase*.997)
    x += .14*np.sin(phase*2.002)+.093*np.sin(phase*3)*np.exp(-t/.46)
    env = ramp(t, .138)*release(t,duration*.58,duration*.412)
    return x * env


def neon():
    rng = np.random.default_rng(905)
    dry = np.zeros((FRAMES, 2))
    keys = np.zeros_like(dry)

    def place(offset, wave, level, pan=0., music=False):
        n = min(len(wave), FRAMES-offset)
        target = keys if music else dry
        target[offset:offset+n] += (wave[:n,None] *
                                   (level * np.sqrt([1-pan, 1+pan]) * .707107))

    # Count in with four small lamp switches, no target until the next bar.
    for j in range(4):
        offset = j*2*STEP
        place(offset, beat(rng, 'clave'), .124 if j == 0 else .098)
        place(offset, note(rng,'marimba', 74 if j==0 else 69,.104,.52), .107)
    t = clock(.755)
    place(5*STEP, grain(rng,t,425,3750)*ramp(t,.681)*release(t,.679,.071), .023, .18)

    # The four pad notes D F A C are common tones or colors of every chord.
    # A shaded middle eight, then the opening colors return on a brighter bass.
    harmony = [
        (38,53,57,60,64), (38,53,57,60,64), (34,53,57,60,62), (36,52,55,57,62),
        (38,53,57,60,64), (33,52,55,60,64), (34,53,57,60,62), (36,53,55,57,62),
        (41,53,57,60,67), (36,52,55,57,62), (38,53,57,60,65), (34,53,57,60,62),
        (31,53,58,62,69), (33,52,55,60,64), (34,53,57,62,65), (36,53,55,57,62),
        (38,53,57,60,64), (41,53,57,60,67), (34,53,57,60,62), (36,52,55,57,62),
        (31,53,57,58,62), (33,52,55,60,64), (38,53,57,60,64),
    ]
    for bar, (root,*chord) in enumerate(harmony, 1):
        zero = bar*8*STEP
        last = bar == len(CHART)-1
        quiet = bar in (1,2,13,14)
        # Rhythmic anchor, laid right on the quarter grid.
        for q in range(1 if last else 4):
            at = zero + 2*q*STEP
            if q%2==0 or (bar>=15 and not quiet):
                place(at, _kick(rng), .34 if q==0 else .243)
            if q%2:
                place(at, _snap(rng), .112 if not quiet else .088, -.11)
            if not last:
                place(at+STEP,beat(rng,'egg'),.044 if quiet else .061,.32)
                if bar >= 7 and not quiet:
                    place(at,beat(rng,'sand'),.029,-.29)
        if bar in (4,8,12,16,20,22):
            for j, gain in enumerate((.072,.09,.121)):
                place(zero+6*STEP+(j+1)*STEP//2,beat(rng,'tom' if j!=1 else 'bongo'),gain,.26-j*.21)
        # Leave holes for fast sequences of taps. The synth bass and chord
        # stabs move in the spaces between the regular drum accents.
        bass = [(0,0,.411),(3,12,.175),(4,0,.274),(6,7,.235)]
        if last:
            bass = [(0,0,1.42)]
        elif quiet:
            bass = [(0,0,.542),(4,7,.363)]
        elif bar%2:
            bass = [(0,0,.312),(2,7,.158),(3,12,.206),(5,0,.411)]
        for step, delta, length in bass:
            place(zero+step*STEP, _bass(root+delta,length), .246 if step==0 else .184, music=True)
        pulse = [(0,1.71)] if last else ([(0,.84),(5,.39)] if quiet else
                                       [(0,.293),(3,.29),(6,.367)] if bar%2 else
                                       [(1,.286),(4,.448),(7,.224)])
        for step, length in pulse:
            for j, key in enumerate(chord):
                place(zero + step*STEP + j*111, _light(key,length), .109 if not last else .137,
                      (j-1.5)*.243, music=True)
        if bar in (3,7,9,11,15,17,19,21,23):
            for j, key in enumerate((chord[1],chord[-1])):
                place(zero, note(rng, 'organ', key, 1.33, .6), .054, -.44+j*.88, music=True)
    # Short answers between the slower patterns and a final chiming cadence.
    for bar, slot, key in [(1,5,77),(1,6,76),(2,5,72),(2,7,69),(5,6,76),(5,7,77),
                           (6,6,72),(6,7,67),(8,6,74),(8,7,72),(12,7,69),(16,7,67),
                           (20,7,69),(22,7,72),(23,0,74),(23,1,77),(23,2,81)]:
        pos = (bar*8+slot)*STEP
        place(pos, note(rng, 'vibes', key, .149 if bar != 23 else .54, .601),
              .095 if bar<23 else .087, .25, True)

    # A second color arrives in the busier middle and leans into the finish.
    # Long held notes sit behind, never competing with the player's rhythm.
    for bar, slot, key, steps in [
            (7,2,74,4),(7,6,72,3),(8,1,69,6),(9,0,65,5),(9,5,69,3),
            (10,1,67,4),(10,5,64,3),(11,0,65,6),(11,6,69,2),(12,0,62,7),
            (15,0,65,5),(15,5,69,3),(16,1,67,7),(17,0,69,5),(17,5,72,3),
            (18,0,76,3),(18,3,72,4),(19,0,74,6),(20,0,69,4),(20,4,67,4),
            (21,0,65,7),(22,0,64,5),(22,5,67,3),(23,0,65,5)]:
        onset = (bar*8 + slot)*STEP
        voice = _halo(key, steps*.25)
        place(onset, voice, .103, -.28, True)
        place(onset+STEP*3//2, voice, .018, .56, True)

    # Shallow sidechain on the harmonic bed. Pad attacks remain independent.
    side = clock(.5)
    curve = 1-.265*np.exp(-side/.087)*release(side,.412,.087)
    dry += keys * np.tile(curve, len(CHART)*4)[:,None]
    for frame,lane in hits():
        # A soft ghost of the lit panel, separate from the player's dry,
        # percussive hit. The short lead-in comes after the fourth count.
        t = clock(.266)
        f = pitch(PADS[lane])
        guide = np.sin(TAU*f*t) + .129*np.sin(TAU*f*t*2)
        guide *= ramp(t, .057)*release(t,.066,.199)
        place(frame - round(.054*SR), guide, .058, -.155+lane*.103)
    # Keep the count and ending clean, without carrying reverb across the wrap.
    tail = SR
    mix = space(np.pad(dry,((0,tail),(0,0))),.781,.118)[:FRAMES]
    mix[-SR//2:] *= release(clock(.5), 0, .482)[:,None]
    return mix
