"""Original scores in eighth-note grids. An underscore holds, a dot rests."""
from math import cos, pi, sin

import numpy as np

from neon import neon
from ensemble import SR, beat, note, space


def key(name):
    if not isinstance(name, str):
        return name
    natural = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
    accidental = {'': 0, '#': 1, 'b': -1}
    return 12 * (int(name[-1]) + 1) + natural[name[0]] + accidental[name[1:-1]]


def changes(*lines):
    return [[key(k) for k in chord.split()] for line in lines for chord in line.split('|')]


class Band:
    """A little elastic time between players, with stable downbeats at the seam."""
    def __init__(self, seed, bars, bpm, meter=4, swing=0, room=1.12, wet=.14):
        self.rng = np.random.default_rng(seed)
        self.spb = 60 / bpm
        self.meter = meter
        self.swing = swing
        self.room = room
        self.wet = wet
        self.bars = bars
        self.audio = np.zeros((round(bars * meter * self.spb * SR), 2))

    def put(self, x, bar, at, level, pan, late=0):
        # Record into a circular buffer so ornaments, strums and tails carry.
        timing = (bar * self.meter + at + self.swing * (1 - cos(2 * pi * at)) / 2)
        start = round((timing * self.spb + self.rng.normal(late, .0074)) * SR) % len(self.audio)
        angle = (1 + pan + self.rng.uniform(-.023, .023)) * pi / 4
        x = x[:, None] * (level * self.rng.uniform(.904, 1.073) * np.array([cos(angle), sin(angle)]))
        n = min(len(x), len(self.audio) - start)
        self.audio[start:start+n] += x[:n]
        self.audio[:len(x)-n] += x[n:]

    def hit(self, kind, bar, at, level, pan=0., late=0.):
        self.put(beat(self.rng, kind), bar, at, level, pan, late)

    def play(self, instrument, bar, at, duration, tone, level=.2, pan=0., late=0.):
        voice = note(self.rng, instrument, key(tone), self.spb * duration,
                     min(level * 3.8, 1.12))
        # Four-bar phrasing. The backs of the last bars relax in advance
        # of the new phrase, especially the longer exposed notes.
        phrase = (bar % 4 + at / self.meter) / 4
        breath = .963 + .093*sin(2*pi*(phrase - .131))
        gain = {'felt': .932, 'celesta': .895, 'vibes': .926, 'nylon': .954}.get(instrument, 1.)
        self.put(voice, bar, at, level * gain * breath, pan, late + .0034 * sin(pi * bar / 2))

    def chord(self, instrument, bar, at, duration, tones, level, pan=0., roll=.012):
        if roll < 0:
            tones = tones[::-1]
        for j, tone in enumerate(tones):
            self.play(instrument, bar, at, max(.076, duration - j * abs(roll) / self.spb),
                      tone, level * (1.06 if j == len(tones) - 1 else .95),
                      pan + (j - 1.5) * .052, j * abs(roll))

    def lead(self, instrument, bar, line, level, pan=0., length=.84):
        # Phrase boundaries are explicit: rests are part of the arrangement.
        for index, phrase in enumerate(line.split('|')):
            fields = phrase.split()
            if not fields:
                continue
            if len(fields) != self.meter * 2 or bar + index >= self.bars:
                raise ValueError(f'Check bar {bar + index}, {phrase}')
            for i, name in enumerate(fields):
                if name in ('.', '_'):
                    continue
                j = i + 1
                while j < len(fields) and fields[j] == '_':
                    j += 1
                accent = (.96 if i % 2 else 1.047) * (.91 if name.endswith("'") else 1)
                self.play(instrument, bar + index, i / 2, (j-i) * length / 2, name.rstrip("'"),
                          level * accent, pan, .009)

    def mix(self):
        return space(self.audio, self.room, self.wet)


def studio():
    """Sun on the Keys — an easy pocket, little answers from across the desks."""
    a = changes(
        'Eb2 G3 Bb3 C4 F4 | G2 F3 Bb3 D4 G4 | C2 G3 Bb3 D4 Eb4 | Bb1 G3 A3 C4 Eb4',
        'Ab1 G3 C4 Eb4 Bb4 | G1 F3 Bb3 D4 F4 | F2 Ab3 C4 Eb4 G4 | Bb1 Ab3 C4 D4 G4',
        'Eb2 G3 Bb3 D4 F4 | F2 G3 Bb3 Eb4 G4 | G2 F3 Bb3 D4 A4 | C2 E3 Bb3 D4 A4',
        'F2 Ab3 C4 Eb4 G4 | Ab1 G3 C4 Eb4 Bb4 | Bb1 Ab3 C4 Eb4 G4 | Bb1 Ab3 C4 D4 F4')
    b = Band(870, len(a), 86, swing=.042)
    for i, (bass, *ch) in enumerate(a):
        fill = i % 4 == 3
        b.play('bass', i, 0, 1.44, bass, .274)
        b.play('bass', i, 2, .76 if fill else 1.29, bass + (12 if i in (1, 3, 5, 10) else 7), .213)
        if fill or i in (4, 9):
            b.play('bass', i, 3.48, .31, a[(i + 1) % len(a)][0] + (2 if i != 7 else -1), .151)
        rhythm = [(0, .69), (1.5, .36), (2.5, .91)] if i % 2 == 0 else [(.5, .58), (2, .62), (3.5, .29)]
        for j, (at, dur) in enumerate(rhythm[:-1] if i in (3, 7, 15) else rhythm):
            b.chord('nylon', i, at, dur, ch, .098 if j == 0 else .079, -.33, .010 if not j else -.008)
        if i in (2, 4, 6, 9, 10, 12, 13, 15):
            b.chord('reedkey', i, .5 if fill else 0, 2.27, ch[1:], .066, .34, .033)
        if i % 4 != 3:
            b.hit('heel', i, 0, .111)
        b.hit('brush', i, 1, .031, -.24)
        b.hit('rim', i, 3, .052, -.23)
        for j in range(8 if not fill else 6):
            b.hit('egg', i, .5*j, (.029 if j % 2 else .018), .39)
        if fill:
            b.hit('sweep', i, 2.88, .016, -.32)

    b.lead('felt', 0, '. . . G4 C5 _ Bb4 . | . F4 _ _ . . D4 F4 | G4 _ . . . . . .', .225, .13)
    b.lead('vibes', 3, '. . C5 . A4 . G4 _ | Eb4 _ _ . . . . .', .155, -.10)
    b.lead('felt', 5, 'F4 _ . Bb4 D5 _ F5 . | Eb5 _ C5 _ . G4 _ . | . F4 _ D4 . . . .', .21, .14)
    b.lead('felt', 8, '. . . G4 C5 _ Bb4 . | . G4 _ Eb4 F4 G4 Bb4 _ | A4 _ _ . . . . .', .224, .13)
    b.lead('vibes', 10, '. . . . . D5 F5 _ | E5 _ D5 . Bb4 _ G4 . | F4 _ _ . . . . .', .146, -.08)
    b.lead('felt', 13, '. C5 _ . Bb4 . G4 _ | F4 _ . Eb4 C4 _ Eb4 . | D4 _ _ . . . . .', .199, .14)
    return b.mix()


def focus():
    """In the Margins — interlocking wooden keys and a little sixteenth pickup."""
    a = changes(
        'D2 F3 A3 C4 E4 | D2 G3 A3 C4 E4 | G1 F3 A3 B3 E4 | A1 E3 G3 C4 E4',
        'B1 D3 A3 C4 E4 | Bb1 F3 A3 D4 F4 | G1 F3 A3 C4 D4 | A1 G3 B3 D4 E4',
        'D2 E3 A3 C4 F4 | F2 E3 G3 A3 C4 | G1 D3 F3 A3 B3 | C2 E3 G3 B3 D4',
        'A1 G3 C4 E4 G4 | G1 F3 A3 B3 E4 | E2 G3 A3 C4 E4 | A1 G3 B3 D4 E4')
    b = Band(944, len(a), 94, swing=.022, room=.91, wet=.13)
    for i, (bass, *ch) in enumerate(a):
        b.play('bass', i, 0, 1.16, bass, .236)
        if i % 4 != 3:
            b.play('bass', i, 2.5, .83, bass + (12 if i % 2 else 7), .157)
        b.chord('reedkey', i, .0 if i % 2 == 0 else .5, 1.95, ch, .091, .12)
        if i % 4 != 3:
            b.chord('reedkey', i, 3, .34, ch[-2:], .06, .16, -.014)
        pattern = [0, 2, 3, 1, 2] if i % 2 == 0 else [2, 1, 3, 2, 1]
        for t, idx in zip((.5, 1, 1.75, 2.5, 3.5), pattern):
            if i in (3, 7, 11, 15) and t > 1.75:
                continue
            b.play('marimba', i, t, .27, ch[idx] + 12, .080 if t == .5 else .055, -.39)
        for t in (1, 3):
            b.hit('rim', i, t, .052, .25)
        if i % 2:
            b.hit('tom', i, 3.75 if i != 15 else 3.5, .07, -.28)
        if i not in (3, 7, 15):
            b.hit('heel', i, 0, .104)
            for t in (.5, 1.5, 2.5, 3.5):
                b.hit('sand', i, t, .036, .29)
    b.lead('nylon', 0, '. . . . A4 _ E4 F4 | . G4 _ . . C5 B4 . | A4 _ _ . . . . .', .169, .2)
    b.lead('vibes', 3, '. . . C5 B4 _ G4 . | E4 _ . . . . . .', .127, .09)
    b.lead('nylon', 5, '. . D4 F4 A4 _ C5 . | . . A4 G4 . D4 _ . | E4 _ _ . . . . .', .155, .16)
    b.lead('nylon', 8, 'F4 . A4 _ . E4 F4 . | G4 _ _ . . C5 E5 . | D5 _ . B4 . A4 _ .', .169, .2)
    b.lead('vibes', 11, '. . B4 _ . G4 E4 . | C5 _ _ . . . . .', .122, .11)
    b.lead('nylon', 13, 'B4 . A4 . G4 _ E4 . | . C4 E4 G4 . A4 _ . | E4 _ . . . . . .', .158, .16)
    return b.mix()


def puddlehop():
    """The Window Seat — rounded bus wheels, a short reed call, and skipping toes."""
    a = changes(
        'G1 B3 D4 E4 A4 | B1 A3 D4 F#4 A4 | C2 G3 B3 D4 E4 | D2 A3 C4 E4 F#4',
        'G2 A3 B3 D4 G4 | E2 G3 B3 D4 F#4 | A1 G3 B3 C4 E4 | D2 F#3 C4 D4 A4',
        'B1 F#3 A3 D4 F#4 | E2 G#3 B3 D4 G#4 | A1 G3 B3 C4 E4 | C2 G3 A3 C4 E4',
        'G1 G3 B3 D4 F#4 | A1 G3 B3 C4 E4 | B1 A3 B3 D4 F#4 | D2 A3 C4 E4 F#4',
        'C2 G3 B3 D4 E4 | B1 A3 B3 D4 F#4 | A1 G3 B3 C4 E4 | D2 A3 C4 D4 F#4')
    b = Band(162, len(a), 108, swing=.101, room=.81, wet=.129)
    for i, (bass, *ch) in enumerate(a):
        fill = i % 4 == 3
        for t, delta in ((0, 0), (2, 12 if i in (1, 7, 13, 15, 19) else 7)):
            b.play('bass', i, t, .77, bass + delta, .264 if t == 0 else .219)
            b.hit('heel', i, t, .106)
        if fill:
            b.play('bass', i, 3, .52, a[(i+1) % len(a)][0] - 1, .15)
        for t in (1, 3):
            b.chord('mando', i, t, .236, ch, .109, -.29, .009)
            b.hit('brush', i, t, .036, .23)
            if t == 3 and fill:
                b.hit('bongo', i, t + .5, .104, -.28)
            else:
                b.hit('clave', i, t, .048, .24)
        if not fill:
            b.chord('mando', i, 1.5 if i % 2 else 2.5, .159, ch[:3], .055, -.29, -.007)
            for j in range(8):
                b.hit('egg', i, j * .5, .042 if j % 2 else .02, .37)
        if i % 4 in (1, 2):
            b.chord('felt', i, .5 if i % 2 else 0, 1.35, ch, .071, .29)
    b.lead('clarinet', 0, '. D4 G4 . B4 _ A4 G4 | . D4 . F#4 A4 _ . . | E4 _ . G4 C5 B4 A4 . | . F#4 _ . . . . .', .181, .075, .68)
    b.lead('marimba', 3, '. . . D5 A4 . F#4 . | G4 . B4 . D5 _ E5 D5 | . B4 . A4 F#4 . G4 _ | C5 _ . A4 E4 _ G4 . | F#4 _ . . . . . .', .222, .15)
    b.lead('clarinet', 8, 'D4 _ _ . F#4 _ . A4 | . B4 _ . G#4 _ E4 . | C4 E4 A4 _ . . G4 . | E4 _ _ . . . . .', .175, .08, .78)
    b.lead('marimba', 10, '. . . . . E5 . C5 | . . . A4 G4 . E4 .', .145, .31)
    b.lead('clarinet', 12, '. D4 G4 . B4 _ A4 G4 | . E4 . G4 C5 _ B4 . | A4 _ . F#4 D4 . B3 . | D4 _ . . . . . .', .179, .08, .7)
    b.lead('marimba', 15, '. . . . . F#4 A4 D5 | E5 . D5 _ B4 . G4 . | F#4 . A4 B4 . D5 _ . | C5 _ . G4 E4 . D4 . | A4 _ . F#4 . . . .', .195, .18)
    return b.mix()



def harbor():
    """Six Small Waves — a rocking six, answered by two distant flutes."""
    a = changes(
        'Bb1 F3 A3 D4 F4 | C2 Eb3 G3 Bb3 D4 | D2 F3 A3 C4 F4 | G1 F3 Bb3 D4 A4',
        'Eb2 G3 Bb3 D4 F4 | D2 F3 Bb3 D4 F4 | C2 Eb3 G3 Bb3 D4 | F2 Eb3 A3 C4 G4',
        'Bb1 F3 A3 C4 D4 | D2 F3 Bb3 C4 F4 | Eb2 G3 Bb3 D4 F4 | F2 A3 Bb3 C4 F4',
        'G1 G3 Bb3 D4 F4 | D2 F3 A3 C4 F4 | Eb2 G3 Bb3 D4 F4 | C2 G3 Bb3 D4 G4',
        'F2 Eb3 A3 C4 G4 | G1 F3 Bb3 D4 F4 | Eb2 G3 Bb3 D4 F4 | D2 F3 A3 D4 F4',
        'C2 Eb3 G3 Bb3 D4 | Eb2 G3 Bb3 C4 F4 | F2 F3 Bb3 C4 G4 | F2 Eb3 A3 C4 F4')
    b = Band(228, len(a), 94, 3, swing=.009, room=1.83, wet=.21)
    for i, (bass, *ch) in enumerate(a):
        # Finger-style. The two halves have gently different gravity.
        order = (0, 1, 3, 2, 1) if i % 2 else (1, 2, 3, 1, 2)
        b.play('nylon', i, 0, 1.82, bass + 12, .183, -.27)
        for j, n in enumerate(order[:3] if i % 4 == 3 else order):
            b.play('nylon', i, .5 + j * .5, 1.04 if j < 3 else .48, ch[n],
                   [.103, .081, .122, .091, .068][j], -.27)
        if i % 8 < 7:
            b.play('bass', i, 0, 1.73, bass, .202)
        if i in (4, 10, 12, 14, 18, 20, 22):
            b.chord('organ', i, .13, 1.77, ch[1:3], .042, .08, .082)
        if i % 4 in (1, 2):
            b.hit('sand', i, 1.45, .023, .33)
        if i % 4 == 3:
            b.hit('sweep', i, 1.88, .009, .3)
            b.play('vibes', i, 2.49, .97, ch[2] + 12, .074, .41)
    b.lead('flute', 1, '. . . D4 F4 G4 | A4 _ _ G4 F4 _ | D4 _ _ _ . .', .131, .12, .93)
    b.lead('felt', 4, 'G4 _ F4 . D4 Eb4 | . . D4 F4 _ A4 | G4 _ . Eb4 _ . | C4 _ _ . . .', .151, .29)
    b.lead('flute', 8, '. D4 _ F4 _ Bb4 | A4 _ _ F4 _ . | G4 _ . D5 C5 Bb4 | F4 _ _ . . .', .124, .12, .97)
    b.lead('felt', 12, '. Bb4 A4 G4 D4 _ | F4 . D4 A3 _ . | . Bb3 D4 Eb4 _ F4 | G4 _ _ . . .', .146, .29)
    b.lead('flute', 16, 'C5 _ . A4 _ G4 | Bb4 _ _ _ . . | G4 _ . F4 _ Eb4 | D4 _ _ _ . .', .127, .1, .91)
    b.lead('felt', 20, '. . Bb3 Eb4 _ G4 | Bb4 _ F4 C4 . . | . Bb3 F4 _ G4 _ | A4 _ . . . .', .156, .25)
    return b.mix()


def party():
    """Pocket Parade — softly stepping clave and a hand-to-hand marimba riff."""
    a = changes(
        'E2 G#3 B3 C#4 F#4 | C#2 E3 B3 D#4 G#4 | F#2 E3 A3 C#4 F#4 | B1 A3 C#4 D#4 F#4',
        'E2 G#3 B3 D#4 F#4 | G#1 F#3 B3 D#4 G#4 | A1 G#3 B3 C#4 E4 | B1 A3 C#4 E4 F#4',
        'C#2 G#3 B3 E4 G#4 | F#2 A#3 C#4 E4 G#4 | A1 A3 B3 C#4 E4 | G#1 G#3 B3 D#4 F#4',
        'A1 G#3 B3 C#4 E4 | G#1 F#3 B3 D#4 G#4 | F#2 A3 C#4 E4 G#4 | B1 A3 B3 D#4 F#4',
        'E2 G#3 B3 D#4 F#4 | C#2 E3 B3 D#4 G#4 | A1 G#3 B3 C#4 E4 | B1 A3 C#4 D#4 F#4')
    b = Band(88, len(a), 112, swing=.035, room=1, wet=.155)
    for i, (bass, *ch) in enumerate(a):
        rest = i in (7, 11, 15, 19)
        for t, dur, level, n in [(0, .82, .242, bass), (1.5, .57, .174, bass + 7),
                                 (2.75, .76, .221, bass + (0 if i % 2 == 1 else 12))]:
            if not rest or t < 2:
                b.play('bass', i, t, dur, n, level)
        for t in ((.5, 2.5) if i % 2 else (.5, 2, 3.5)):
            if not rest or t < 2:
                b.chord('reedkey', i, t, .41, ch, .089, -.27, .008)
                b.chord('mando', i, t + .025, .19, ch[1:], .057, .28, -.011)
        for t in ((1, 2) if i % 2 else (0, 1.5, 3)):
            b.hit('rim', i, t, .067, -.3)
        for t in (0, 2):
            b.hit('heel', i, t, .149)
            b.hit('tom', i, t + .75, .091 if rest else .049, .23)
        for j in range(6 if rest else 8):
            b.hit('egg', i, j/2, .054 if j % 2 else .023, .43)
        if i % 2:
            b.hit('bongo', i, 3.25, .089, .32)
            b.hit('bongo', i, 3.5, .108, .32)
    b.lead('marimba', 0, 'G#4 . B4 C#5 . B4 _ . | . G#4 . E4 . . D#4 E4 | F#4 . C#5 _ . A4 F#4 . | . D#4 _ . . . . .', .248, .09)
    b.lead('clarinet', 3, '. . . F#4 A4 . B4 . | G#4 . E4 _ . . B3 E4 | F#4 _ . D#4 . B3 _ . | E4 . C#4 E4 . F#4 G#4 . | F#4 _ . . . . . .', .149, -.05, .71)
    b.lead('vibes', 8, '. G#4 . E5 _ D#5 C#5 . | . A#4 _ C#5 . . E5 . | B4 _ . C#5 . G#4 E4 . | D#4 _ . . . . . .', .173, .07)
    b.lead('marimba', 12, '. C#5 B4 . G#4 _ F#4 E4 | . B3 D#4 _ . B4 _ . | A4 . F#4 _ . C#5 _ A4 | F#4 _ D#4 . . . . .', .219, .13)
    b.lead('clarinet', 16, 'G#4 . B4 C#5 . B4 _ . | . G#4 . E4 . . D#4 E4 | C#4 . G#4 _ . E4 C#4 . | D#4 _ . . . . . .', .15, -.04, .7)
    return b.mix()


def night():
    """Blue Hour — the downstairs windows reflect in an almost still canal."""
    a = changes(
        'F#2 A3 C#4 E4 G#4 | E2 G#3 B3 D#4 F#4 | D2 F#3 A3 C#4 E4 | A1 E3 G#3 C#4 B4',
        'B1 F#3 A3 C#4 D4 | A1 E3 A3 C#4 E4 | D2 E3 A3 C#4 F#4 | E2 G#3 B3 C#4 F#4',
        'F#2 A3 C#4 E4 A4 | G#1 F#3 B3 D#4 F#4 | A1 G#3 B3 C#4 E4 | E2 G#3 B3 D#4 G#4',
        'B1 D3 A3 C#4 F#4 | D2 F#3 A3 C#4 E4 | E2 F#3 A3 B3 E4 | E2 G#3 B3 C#4 E4')
    b = Band(654, len(a), 68, room=2.53, wet=.236)
    for i, (bass, *ch) in enumerate(a):
        b.play('felt', i, 0, 2.73, bass, .156)
        b.chord('reedkey', i, .23 if i % 2 else .06, 2.7, ch[:3], .074, -.27, .058)
        if i % 4 != 3:
            b.chord('organ', i, .21, 2.6 if i % 2 else 2.99, [bass + 12, ch[1]], .038, .19)
        if i in (2, 6, 9, 11, 13, 15):
            b.play('glass', i, 2.5, 1.86, ch[3] + (12 if i % 2 == 0 else 0), .059, .36)
        if i in (2, 3, 5, 8, 10, 14):
            b.play('nylon', i, 3, .73, ch[1], .066, -.4)
    b.lead('felt', 0, '. . . . E4 _ A4 _ | G#4 _ _ . . F#4 D#4 . | E4 _ _ _ . . . .', .134, .13)
    b.lead('vibes', 4, 'C#5 _ F#4 _ . . . . | . E4 _ _ C#4 _ . .', .085, .06)
    b.lead('felt', 6, '. . . C#4 E4 _ . A4 | G#4 _ _ B4 _ G#4 _ . | C#5 _ _ _ . . . .', .113, .17)
    b.lead('glass', 9, '. . B4 _ _ . D#5 _ | E5 _ _ _ . . . .', .077, -.14)
    b.lead('felt', 11, '. . . B3 D#4 G#4 _ . | F#4 _ D4 _ . C#4 _ . | . . A3 . E4 _ . F#4 | B4 _ _ . A4 _ E4 _ | G#4 _ _ . . . . .', .115, .18)
    return b.mix()


def cafe():
    """Pastry for Two — a brush waltz. The low piano answers the upper hand."""
    a = changes(
        'F2 A3 C4 E4 G4 | E2 G3 Bb3 C4 E4 | D2 F3 A3 C4 E4 | G1 F3 B3 D4 A4',
        'G1 F3 A3 Bb3 D4 | C2 E3 A3 Bb3 D4 | A1 G3 C4 E4 A4 | C2 G3 Bb3 D4 F4',
        'F2 A3 C4 D4 F4 | A1 G3 C4 E4 G4 | Bb1 F3 A3 C4 D4 | B1 F3 Ab3 C4 D4',
        'C2 G3 A3 C4 E4 | D2 F#3 A3 C4 E4 | G1 F3 A3 Bb3 D4 | C2 E3 Bb3 C4 G4',
        'A1 G3 C4 E4 G4 | D2 F3 A3 C4 F4 | G1 F3 A3 Bb3 D4 | C2 E3 G3 Bb3 D4',
        'F2 A3 C4 E4 G4 | Bb1 F3 A3 C4 D4 | G1 F3 A3 Bb3 D4 | C2 E3 A3 Bb3 D4')
    b = Band(57, len(a), 101, 3, swing=.112, room=.96, wet=.148)
    for i, (bass, *ch) in enumerate(a):
        b.play('bass', i, 0, 1.31, bass, .242)
        if i % 4 == 3:
            b.play('bass', i, 2, .53, a[(i+1) % len(a)][0]+2, .158)
        b.chord('felt', i, 1, .38 if i % 2 else .65, ch[:3], .094, -.21)
        if i % 4 != 3:
            b.chord('felt', i, 2, .42, ch[1:], .061, -.18, -.017)
        else:
            b.play('nylon', i, 2.5, .42, ch[1], .113, -.29)
        if 7 < i < 16:
            b.play('mando', i, .5, .31, ch[3], .098, -.35)
            b.play('mando', i, 2.5, .29, ch[1], .077, -.35)
        if i % 8 < 7:
            b.hit('sweep', i, .58, .008 if i % 2 else .013, .31)
            b.hit('brush', i, 2, .033, .32)
        if i % 2 == 0:
            b.hit('heel', i, 0, .097)
    b.lead('felt', 0, '. . C5 . G4 A4 | Bb4 _ . G4 E4 . | F4 E4 D4 . C4 _ | . . . . . .', .174, .13)
    b.lead('clarinet', 3, '. . B3 D4 F4 . | . G4 A4 Bb4 _ . | A4 _ E4 _ . G4 | E4 _ . C4 _ . | . . . . . .', .126, .28, .85)
    b.lead('felt', 8, '. . C5 . G4 A4 | C5 _ E5 _ G5 . | F5 . D5 C5 . Bb4 | Ab4 _ . F4 _ .', .167, .11)
    b.lead('clarinet', 12, 'G4 _ A4 . E4 . | F#4 . D4 _ A3 . | Bb3 _ . F4 D4 G4 | E4 _ . . . .', .136, .3, .87)
    b.lead('vibes', 16, '. . E5 _ C5 . | . A4 _ F4 . . | . . D5 _ Bb4 . | . G4 _ E4 . .', .123, .14)
    b.lead('felt', 20, 'C5 _ . G4 A4 C5 | . D5 C5 Bb4 A4 . | G4 . F4 D4 . . | E4 _ . . . .', .152, .14)
    return b.mix()


def garden():
    """Paper Kites — a small music box and fluttering replies in the canopy."""
    a = changes(
        'A1 E3 G#3 B3 C#4 | B1 F#3 A3 C#4 D#4 | C#2 G#3 B3 E4 F#4 | E2 F#3 G#3 B3 E4',
        'A1 G#3 B3 C#4 E4 | E2 F#3 G#3 B3 D#4 | F#2 A3 C#4 E4 G#4 | B1 A3 B3 C#4 F#4',
        'C#2 E3 G#3 B3 E4 | B1 D#3 A3 C#4 F#4 | A1 E3 G#3 B3 E4 | G#1 F#3 B3 D#4 F#4',
        'F#2 E3 A3 C#4 E4 | A1 E3 G#3 B3 C#4 | B1 D#3 A3 C#4 F#4 | E2 G#3 B3 C#4 F#4')
    b = Band(823, len(a), 78, swing=.024, room=1.93, wet=.197)
    for i, (bass, *ch) in enumerate(a):
        b.play('reedkey', i, 0, 2.22, bass + 12, .157, -.09)
        if i % 4 != 3:
            b.play('bass', i, 1.5 if i % 2 else 0, 1.28, bass, .139)
        b.chord('organ', i, 0, 2.61, ch[:3], .042, -.23, .088)
        order = [0, 2, 1, 3, 1] if i % 2 == 0 else [2, 1, 3, 0, 1]
        for j, t in enumerate([.5, 1, 1.5, 2.75, 3.5]):
            if t > 2 and i % 4 == 3:
                continue
            b.play('marimba', i, t, .52, ch[order[j]] + 12, .105 if j == 0 else .079, -.36)
        if i % 4 == 1:
            b.play('glass', i, 2.25, 1.15, ch[3] + 12, .062, .31)
        if 3 < i < 12:
            b.hit('sand', i, 1.5, .038, .33)
            b.hit('sand', i, 3, .025, .33)
            b.hit('tom', i, 0, .068, -.12)
    b.lead('celesta', 0, 'E5 _ C#5 . B4 . G#4 . | A4 _ . . . . D#5 . | E5 _ B4 G#4 _ . F#4 . | E4 _ _ . . . . .', .142, .13)
    b.lead('flute', 4, '. . E4 _ . C#5 B4 . | G#4 _ _ F#4 E4 _ B3 . | C#4 _ E4 _ G#4 . A4 _ | F#4 _ _ . . . . .', .127, .19, .92)
    b.lead('celesta', 8, '. G#4 . E5 _ B4 _ . | . F#4 A4 _ D#5 _ C#5 . | B4 _ . G#4 E4 . B4 . | F#4 _ _ . . . . .', .126, .16)
    b.lead('flute', 12, '. . G#4 A4 C#5 _ . E5 | B4 _ G#4 . E4 _ C#4 _ | . . F#4 _ . D#4 C#4 . | B3 _ _ . . . . .', .115, .21, .94)
    return b.mix()


TRACKS = {fn.__name__: fn for fn in (studio, focus, puddlehop, harbor, party, night, cafe, garden, neon)}
