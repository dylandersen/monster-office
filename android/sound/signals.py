"""Game sounds that belong to the same little world as the score."""
import numpy as np
from scipy import signal

from neon import pad
from ensemble import SR, TAU, band, beat, clock, grain, modes, note, pitch, ramp, release


class Cue:
    def __init__(self, seconds, seed):
        self.buf = clock(seconds) * 0
        self.rng = np.random.default_rng(seed)

    def mix(self, at, x, gain=1):
        start = round(at * SR)
        n = min(len(self.buf) - start, len(x))
        self.buf[start:start+n] += gain * x[:n]

    def play(self, when, instrument, key, length, gain):
        self.mix(when, note(self.rng, instrument, key, length, .8), gain)

    def noise(self, when, length, lo, hi, gain, attack):
        t = clock(length)
        env = ramp(t, attack) * release(t, attack, length - attack)
        self.mix(when, grain(self.rng, t, lo, hi) * env, gain)

    def block(self, when, hz, weight, decay):
        t = clock(decay * 5)
        f = hz * (t + .003 * (1 - np.exp(-t / .015)))
        x = modes(t, f, [1, 1.72, 2.45, 4.81], [1, .58, .36, .21],
                  [decay, decay * .67, decay * .46, decay * .25])
        self.mix(when, x * ramp(t, .001), weight)
        self.noise(when, .036, 370, 2830, weight * .34, .0017)

    def finish(self):
        dry = self.buf
        for ms, gain in [(14, .072), (23, -.049), (39, .036), (58, .026), (77, -.011)]:
            shift = ms * 48
            dry[shift:] += gain * band(dry[:-shift], 140, 5400)
        dry[:48] *= np.linspace(0, 1, 48)
        fade = min(1920, len(dry)//7)
        dry[-fade:] *= np.linspace(1, 0, fade) ** 2
        return dry


def awards():
    # The three-note figure that starts the studio tune reappears on the
    # little music-box lid. A completed chapter gets the longer reply.
    start = Cue(.736, 71)
    start.block(.001, 264, .39, .021)
    for i, n in enumerate([67, 72, 70]):
        start.play(i * .082, 'marimba', n, .13, .48)
        start.play(i * .082 + .011, 'celesta', n + 12, .19, .14)

    win = Cue(1.244, 78)
    for i, n in enumerate([63, 70, 75, 79]):
        win.play(i * .091, 'nylon', n, .384, .53)
        win.play(i * .091 + .009, 'vibes', n, .412, .27)
    win.play(.36, 'glass', 82, .343, .195)
    win.noise(.025, .472, 4200, 10200, .029, .23)

    chapter = Cue(1.872, 81)
    for when, n in [(0, 51), (.026, 58), (.046, 67), (.186, 72), (.326, 70), (.588, 75)]:
        chapter.play(when, 'felt', n, .694, .38)
        if n > 60:
            chapter.play(when + .018, 'celesta', n + 12, .364, .093)
    for j, n in enumerate([55, 60, 65, 70]):
        chapter.play(.58 + j * .023, 'reedkey', n, .689, .176)
    chapter.play(.628, 'glass', 79, .521, .118)
    chapter.noise(.36, .73, 2040, 8240, .019, .23)

    hint = Cue(.673, 194)
    hint.noise(0, .133, 1130, 6220, .022, .035)
    hint.play(.021, 'vibes', 74, .108, .227)
    hint.play(.152, 'celesta', 79, .173, .284)

    stamp = Cue(.48, 434)
    stamp.noise(.001, .071, 520, 2960, .12, .047)
    stamp.block(.039, 142, .74, .038)
    stamp.block(.047, 308, .42, .031)
    stamp.noise(.043, .068, 1200, 5500, .274, .004)
    stamp.noise(.126, .084, 1700, 4120, .061, .018)
    stamp.block(.174, 465, .24, .014)
    stamp.play(.185, 'marimba', 70, .072, .243)

    coins = Cue(.69, 198)
    # Three brass tokens bouncing, each a tilted disc with inharmonic
    # partials and a short final contact. Avoid a strident cash register.
    for j, freq in enumerate((1058, 1350, 1502)):
        t = clock(.433)
        x = modes(t, freq, (1, 1.207, 2.357, 3.16, 4.05), (.615, .17, .172, .111, .053),
                  (.081, .056, .044, .034, .021))
        at = j * .073
        coins.mix(at, x * ramp(t, .0014))
        coins.block(at + .008, 632 + 86 * j, .326, .012)
        coins.mix(at + .196 - .013 * j, x * ramp(t, .0024), .13)
    return {'start': start, 'win': win, 'chapter': chapter, 'hint': hint,
            'postmark': stamp, 'coins': coins}


def buses():
    # The bus uses a tiny pair of rubber horns. A seat catches with two
    # wooden taps, then gives slightly under the weight of the passenger.
    call = Cue(.529, 202)
    for i, (at, freq) in enumerate([(0, 389), (.152, 493)]):
        t = clock(.311)
        f = freq * np.interp(t, [0, .017, .07, .13, .24], [.903, 1.009, 1, .992, .89])
        phase = TAU * np.cumsum(f) / SR
        x = sum(level * np.sin(phase * r) for r, level in
                [(1, 1), (1.25, .43), (2, .287), (3, .154), (4, .055)])
        call.mix(at, x * ramp(t, .018) * release(t, .052 + .036 * i, .082))
        call.noise(at, .094, 200, 2300, .083, .011)
    board = Cue(.281, 184)
    board.block(.002, 288, .555, .022)
    board.block(.069, 418, .502, .029)
    board.play(.072, 'marimba', 76, .091, .258)
    board.noise(.021, .101, 254, 1284, .122, .026)
    bump = Cue(.346, 1120)
    bump.block(.006, 147, .698, .031)
    bump.block(.109, 119, .301, .023)
    t = clock(.313)
    f = np.interp(t, [0, .027, .093, .186, .313], [358, 258, 176, 241, 214])
    bump.mix(.006, np.sin(TAU * np.cumsum(f) / SR) * ramp(t, .006) * np.exp(-t / .069), .53)

    leave = Cue(1.152, 992)
    leave.block(0, 219, .349, .018)
    leave.block(.094, 151, .414, .027)
    leave.noise(.016, .257, 1344, 5100, .112, .062)
    leave.noise(.157, .93, 190, 1400, .085, .228)
    t = clock(.996)
    f = np.interp(t, [0, .19, .488, .68, .996], [77, 132, 207, 184, 121])
    p = TAU * np.cumsum(f) / SR
    x = np.sin(p) + .37 * np.sin(2.03 * p) + .16 * np.sin(4.08 * p)
    leave.mix(.115, x * (.85 + .15 * np.sin(.11 * p)) * ramp(t, .252)
              * release(t, .264, .71), .349)
    leave.play(.198, 'marimba', 67, .192, .354)
    leave.play(.298, 'marimba', 71, .182, .304)

    win = Cue(1.366, 130)
    for t, key in [(0, 62), (.086, 67), (.19, 71), (.353, 74), (.526, 76), (.626, 79)]:
        win.play(t, 'marimba', key, .152, .462)
        win.play(t + .007, 'mando', key, .189, .31)
    for j, key in enumerate([55, 62, 71, 74]):
        win.play(.662 + j * .017, 'reedkey', key, .319, .222)
    win.mix(.48, beat(win.rng, 'sand'), .109)
    return {'hop-call': call, 'hop-board': board, 'hop-bump': bump,
            'hop-away': leave, 'hop-win': win}


def arcade():
    # A softer take on the cabinet's small speaker. The upper partials
    # roll off quickly, so fast inputs never build up a bed of treble.
    def led(cue, when, length, steps, gain):
        t = clock(length)
        key = np.interp(t, np.linspace(0, length, len(steps)), steps)
        phase = TAU * np.cumsum(pitch(key)) / SR
        x = np.sin(phase) + .239*np.sin(phase*3) + .074*np.sin(phase*5)
        cue.mix(when, x * ramp(t, .004) * release(t, length*.36, length*.64), gain)

    hit = Cue(.13, 32)
    hit.block(0, 334, .592, .018)
    led(hit, .003, .107, [80, 70, 61, 63], .38)
    score = Cue(.334, 65)
    for i, k in enumerate([76, 83]):
        led(score, i * .074, .129 + i*.054, [k, k, k], .41)
    score.play(.085, 'vibes', 71, .053, .39)
    miss = Cue(.42, 118)
    led(miss, 0, .173, [65, 64.6, 62], .464)
    led(miss, .12, .263, [58, 56, 54, 53], .36)
    miss.block(0, 197, .199, .017)
    jump = Cue(.226, 132)
    jump.block(0, 204, .34, .016)
    led(jump, .006, .194, [56, 60, 71, 79, 80], .493)
    return {'arcade-hit': hit, 'arcade-score': score, 'arcade-miss': miss, 'arcade-jump': jump}


def comet():
    """A taut slingshot, a collected star and a goal across the night sky."""
    launch = Cue(.654, 5122)
    t = clock(.49)
    hz = np.interp(t,[0,.014,.059,.145,.32,.49], [510,325,154,455,981,1531])
    cycles = np.cumsum(hz) / SR
    elastic = np.sin(TAU*cycles) + .32*np.sin(TAU*cycles*2.001)
    launch.mix(.001, elastic * ramp(t,.002) * np.exp(-t/.139) * release(t,.37,.11), .58)
    launch.block(.002, 272, .399, .032)
    launch.noise(.032, .456, 1000, 6150, .081, .122)
    for j in range(4):
        launch.play(.153 + j*.047, 'marimba', (69,74,77,81)[j], .072, .139-j*.021)

    bonus = Cue(.569, 5077)
    bonus.block(.001, 495, .198, .022)
    for j, key in enumerate((69, 74, 81)):
        bonus.play(.049*j, 'celesta', key, .112, .167+j*.049)
        bonus.play(.049*j, 'marimba', key-12, .132, .127)

    goal = Cue(1.17, 5277)
    goal.noise(.017, .387, 3320, 9350, .036, .102)
    for j, (at, key) in enumerate(((0,62),(.071,65),(.138,69),(.242,72),(.386,77))):
        goal.play(at, 'marimba', key, .21, .383)
        goal.play(at+.005, 'celesta', key+12 if j<3 else key, .174, .163)
    for j, key in enumerate([50,57,65,69,72]):
        goal.play(.397 + j*.009, 'reedkey', key, .28, .177)
    goal.mix(.407, beat(goal.rng,'heel'), .38)
    return {'arcade-launch': launch, 'arcade-bonus': bonus, 'arcade-goal': goal}


def render():
    gestures = awards() | buses() | arcade() | comet()
    effects = {name: cue.finish() for name, cue in gestures.items()}
    return effects | {f'arcade-note{i}': pad(i) for i in range(4)}
