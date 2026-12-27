"""Close-up foley for Monster Office. Render offline to 48 kHz mono float PCM.

Every gesture has its own random stream. A change to the tram bell, for
example, need not move a single raindrop or finger in the applause.
"""
import numpy as np
from scipy import signal

RATE = 48000
TAU = 2 * np.pi


def _time(seconds):
    return np.arange(round(RATE * seconds)) / RATE


def _put(track, when, sound, gain=1.):
    start = round(when * RATE)
    n = min(len(sound), len(track) - start)
    if n > 0:
        track[start:start+n] += gain * sound[:n]


def _pulse(t, center, width):
    return np.exp(-.5 * ((t - center) / width)**2)


def _decay(t, ring, attack=.0008):
    return -np.expm1(-t / attack) * np.exp(-t / ring)


def _phase(hz):
    return TAU / RATE * np.cumsum(hz)


def _texture(rng, t, low, high):
    """Unit RMS in a particular band. All cutoffs are in Hz."""
    sos = signal.butter(2, (low, high), 'bandpass', fs=RATE, output='sos')
    x = signal.sosfilt(sos, rng.standard_normal(len(t)))
    return x / np.sqrt(np.mean(x*x) + 1e-12)


def _grain(rng, t, speed, amount):
    """Uneven pressure over time, with no audible repeating modulation."""
    knots = np.arange(int(t[-1]*speed)+2)
    return np.interp(t, knots/speed, rng.uniform(1-amount, 1+amount, len(knots)))


def _room(rng, sound, wet, tail):
    # Sparse direct reflections followed by a diffuse, darker wash.
    t = _time(tail)
    ir = _texture(rng, t, 155, 4900) * _decay(t, tail*.204, .017)
    ir /= np.linalg.norm(ir)
    for dt, level in ((.009, .42), (.016, -.32), (.025, .31), (.038, .26)):
        ir[round(RATE*dt*rng.uniform(.89, 1.11))] += level
    return sound + wet * signal.fftconvolve(sound, ir)[:len(sound)]


def _strike(rng, track, at, hz, decay, gain, edge=.31):
    """A short impact. The cavity, shell and surface decay independently."""
    t = _time(6*decay + .006)
    knock = np.zeros_like(t)
    for ratio, level, ring in ((1, 1, 1), (1.61, .57, .73), (2.76, .39, .56), (4.43, .22, .36)):
        pitch = hz * ratio * rng.uniform(.974, 1.026)
        phase = TAU*pitch*t + .69 * -np.expm1(-t/.0027)
        knock += level * _decay(t, decay*ring, .00034) * np.sin(phase)
    knock += edge * _texture(rng, t, 900, 6500) * _decay(t, .0031, .00014)
    _put(track, at, knock, gain)


def _rub(rng, track, at, length, gain, low, high):
    # Two pressure peaks slide across the contact patch.
    t = _time(length)
    u = t / length
    body = _texture(rng, t, low, high) * _pulse(u, .39, .21)
    nap = _texture(rng, t, high*.77, min(10500, high*3.3)) * _pulse(u, .61, .175)
    _put(track, at, (body + .38*nap) * _grain(rng, t, 152, .65) * np.sin(np.pi*u), gain)


def _paper(rng):
    # A corner caught by a fingertip, a sheet buckling and then fluttering flat.
    t = _time(.324)
    page = np.zeros_like(t)
    _rub(rng, page, 0, .063, .133, 1880, 4370)
    _rub(rng, page, .024, .163, .196, 670, 2940)
    _rub(rng, page, .109, .138, .119, 318, 1340)
    for i, at in enumerate((.009, .027, .043, .048, .062, .081, .096, .121, .162, .17, .194)):
        w = _time(.036)
        flutter = _texture(rng, w, 1360, 5400)*_decay(w, rng.uniform(.0016, .0064))
        _put(page, at, flutter, rng.uniform(.027, .123))
        if i in (2, 5, 8):
            _strike(rng, page, at, 236+i*17, .009, .11, .68)
    _strike(rng, page, .173, 204, .014, .286, .69)
    _strike(rng, page, .202, 317, .011, .083)
    _rub(rng, page, .184, .092, .054, 925, 3760)
    return _room(rng, page, .135, .085)


def _back(rng):
    t = _time(.205)
    motion = _texture(rng, t, 210, 931) * _pulse(t, .068, .031) * .138
    motion += _texture(rng, t, 870, 2990) * _pulse(t, .031, .017) * .065
    _strike(rng, motion, 0, 484, .009, .26)
    _strike(rng, motion, .083, 239, .016, .5, .13)
    _strike(rng, motion, .101, 414, .007, .086)
    return motion


def _tick(rng):
    t = _time(.082)
    key = np.zeros_like(t)
    _strike(rng, key, 0, 646, .0082, .62, .48)
    _strike(rng, key, .004, 367, .0095, .5, .27)
    _strike(rng, key, .019, 906, .005, .148)
    return key


def _style(rng):
    t = _time(.434)
    fabric = np.zeros_like(t)
    _rub(rng, fabric, 0, .157, .233, 486, 2210)
    _rub(rng, fabric, .064, .218, .156, 233, 1070)
    _rub(rng, fabric, .139, .141, .087, 1304, 3660)
    for at in (.062, .081, .096, .122, .166):
        _rub(rng, fabric, at, .041, .075, 730, 1840)
    _strike(rng, fabric, .24, 499, .0094, .427, .58)
    _strike(rng, fabric, .257, 827, .015, .393, .33)
    _strike(rng, fabric, .267, 346, .01, .203)
    return _room(rng, fabric, .112, .1)


def _craft(rng):
    # A sliding wooden joint, two mallet strokes, and the catch seating.
    t = _time(.671)
    pieces = np.zeros_like(t)
    _strike(rng, pieces, 0, 412, .012, .358)
    _rub(rng, pieces, .006, .165, .19, 354, 1857)
    for at, hz, force in ((.124, 293, .588), (.324, 334, .717)):
        _strike(rng, pieces, at, hz, .028, force, .5)
        _strike(rng, pieces, at+.004, hz*2.9, .01, force*.458)
        _strike(rng, pieces, at+.041, hz*1.04, .012, force*.118)
    _rub(rng, pieces, .363, .105, .069, 190, 1414)
    for at, hz, force in ((.441, 765, .283), (.467, 1171, .258), (.481, 518, .225)):
        _strike(rng, pieces, at, hz, .017, force)
    return _room(rng, pieces, .198, .176)


def _floor(rng):
    t = _time(.42)
    # Rollers engage as the panel glides into place.
    slide = (_texture(rng, t, 149, 540) * _pulse(t, .101, .059) * .117 +
             _texture(rng, t, 424, 1638) * _pulse(t, .153, .052) * .073 +
             _texture(rng, t, 1021, 3016) * _pulse(t, .198, .042) * .029)
    for i, at in enumerate((.001, .067, .113, .149, .177, .201)):
        _strike(rng, slide, at, 244+23*i, .013, .229 if not i else .097, .124)
    _strike(rng, slide, .235, 252, .026, .427, .19)
    _strike(rng, slide, .248, 576, .014, .203, .234)
    return _room(rng, slide, .163, .132)


def _bell(rng, track, at, hz, modes, gain):
    """A cast bell, with pairs of slightly split modes and a felt striker."""
    t = _time(len(track)/RATE-at)
    bell = np.zeros_like(t)
    for ratio, amplitude, decay, beats in modes:
        phase = TAU*hz*ratio*t + rng.uniform(-.21, .21)
        pair = .674*np.sin(phase) + .326*np.sin(phase+TAU*beats*t)
        bell += amplitude*pair*_decay(t, decay, .0016)
    _put(track, at, bell, gain)
    _strike(rng, track, at, hz*.628, .014, gain*.52, .768)


def _lift(rng):
    t = _time(1.376)
    doors = np.zeros_like(t)
    _bell(rng, doors, .009, 998, (
        (.497, .146, .181, 2.74), (1, .938, .287, 2.18),
        (2.032, .34, .153, 4.33), (2.814, .261, .09, 5.19),
        (4.268, .117, .057, 6.28)), .644)
    _strike(rng, doors, .174, 184, .027, .254)
    _strike(rng, doors, .205, 415, .021, .144)
    # Gliding door seals, belt motor and the rubber stop at full travel.
    speed = .5*(np.tanh((t-.277)/.088) - np.tanh((t-.888)/.124))
    motor = _phase(65 + 28*speed + 1.23*np.sin(TAU*7.37*t))
    doors += speed * (.079*_texture(rng, t, 105, 463) + .03*_texture(rng, t, 511, 2430)
                      + .057*np.sin(motor) + .028*np.sin(2* motor))
    _strike(rng, doors, .937, 139, .038, .294, .128)
    _strike(rng, doors, .954, 287, .021, .162)
    return _room(rng, doors, .193, .307)


def _tram(rng):
    t = _time(1.413)
    car = np.zeros_like(t)
    modes = ((.604, .427, .271, .94), (1, .892, .298, 3.59),
             (1.554, .556, .222, 6.173), (2.269, .432, .206, 4.62),
             (3.054, .306, .128, 5.367), (4.536, .231, .094, 7.78))
    _bell(rng, car, .016, 723, modes, .716)
    _bell(rng, car, .242, 723, modes, .78)
    for i, at in enumerate((.003, .09, .416, .49, .786, .859)):
        _strike(rng, car, at, 148+18*(i%2), .036, .221 if i%2 else .318, .261)
    car += _texture(rng, t, 94, 490)*_pulse(t, .574, .331)*.088
    car += _texture(rng, t, 775, 3480)*_pulse(t, .8, .222)*.022
    return _room(rng, car, .258, .412)


def _photo(rng):
    # Loaded spring, shutter curtains, mirror return and film advance.
    t = _time(.355)
    camera = np.zeros_like(t)
    for at, pitch, force in ((0, 1168,.43), (.009, 434,.68), (.015, 196,.37),
                             (.039, 648,.14), (.096, 1574,.31), (.099, 586,.79),
                             (.109, 321,.41), (.131, 754,.14)):
        _strike(rng, camera, at, pitch, .011, force, .833)
    _rub(rng, camera, .009, .068, .27, 710, 3375)
    _rub(rng, camera, .093, .069, .238, 921, 4563)
    _rub(rng, camera, .128, .173, .083, 429, 1465)
    for i in range(9):
        _strike(rng, camera, .134+.008*i+.00057*i*i, 785-37*i, .0035, .085)
    return _room(rng, camera, .168, .084)


def _key(rng):
    t = _time(.136)
    switch = np.zeros_like(t)
    for at, pitch, force in ((0, 991,.24), (.006, 359,.609), (.009, 746,.337),
                             (.054, 1312,.24), (.06, 808,.419), (.069, 476,.125)):
        _strike(rng, switch, at, pitch, .0084, force, .588)
    _rub(rng, switch, .02, .043, .047, 1381, 4269)
    return _room(rng, switch, .095, .07)


def _air(rng, pitch, bandwidth):
    """A turbulent resonance moving continuously with the size of a cavity."""
    phase = _phase(pitch)
    sos = signal.butter(2, bandwidth, fs=RATE, output='sos')
    noise = signal.sosfilt(sos, rng.standard_normal((2, len(pitch))))
    tone = noise[0]*np.cos(phase) + noise[1]*np.sin(phase)
    return tone / np.sqrt(np.mean(tone**2))


def _bubble(rng, track, at, hz, gain, rise):
    # A forming bubble shrinks as it surfaces. Larger bubbles ring longer.
    lifetime = rng.uniform(3.4, 8.5) / (hz + 140)
    t = _time(lifetime * 6)
    pitch = hz * (1 + rise * -np.expm1(-t/(1.95*lifetime)))
    impulse = np.sin(_phase(pitch)) * _decay(t, lifetime, .137*lifetime)
    _put(track, at, impulse, gain)


def _pour(rng):
    t = _time(1.617)
    level = np.clip((t-.09)/1.11, 0, 1)
    stream = .5*(np.tanh((t-.112)/.064)-np.tanh((t-1.146)/.092))
    # The air column grows shorter as the mug fills. Water damps the
    # ceramic ring, while the stream makes a narrower, rising resonance.
    cavity = 398 + 538*level**2.07
    mug = .111*_air(rng, cavity, 104) + .051*_air(rng, 1.83*cavity, 251)
    mug += .058*_texture(rng, t, 322, 1918)
    mug += (.049+.021*level)*_texture(rng, t, 1346, 4938)
    mug += .022*_texture(rng, t, 3830, 8110)
    mug *= stream * _grain(rng, t, 63, .28)
    for at in rng.uniform(.065, 1.237, 457):
        i = round(at*RATE)
        hz = cavity[i]*np.exp(rng.uniform(-.36, 1.77))
        strength = (.124+.302*rng.random()**2)*stream[i]
        _bubble(rng, mug, at, hz, strength, rng.uniform(.082, .276))
    for at, hz, strength in ((.071,553,.305), (.142,381,.271), (.359,477,.216),
                             (1.166,846,.238), (1.236,1442,.241), (1.392,1277,.229)):
        _bubble(rng, mug, at, hz, strength, .47)
    _bell(rng, mug, .008, 1288, ((1,.905,.085,6.7),(2.415,.336,.044,8.4)), .121)
    _strike(rng, mug, .004, 343, .019, .134)
    return _room(rng, mug, .153, .154)


def _water(rng):
    # Small swells pushing under the pier. Separate the moving mass of the
    # water from the spray and fine fizz as the crest recedes.
    t = _time(2.933)
    crest = .113+.731*_pulse(t, .542, .348) + .683*_pulse(t, 1.995, .356)
    foam = .626*_pulse(t, .71, .263) + .546*_pulse(t, 2.289, .314)
    body = .101*_texture(rng, t, 120, 448) + .077*_texture(rng, t, 336, 797)
    spray = .08*_texture(rng, t, 654, 1667) + .044*_texture(rng, t, 1897, 4438)
    sea = (crest*body + foam*spray)*_grain(rng, t, 20, .247)
    for when in rng.uniform(.023, 2.856, 263):
        i = round(when*RATE)
        hz = np.exp(rng.uniform(5.87, 8.23))
        gain = (.043+.229*rng.random()**2) * (.18+crest[i]+foam[i])
        _bubble(rng, sea, when, hz, gain, rng.uniform(.064, .365))
    for when in (.129, .289, .377, .451, .69, .957, 1.13, 1.714, 1.854, 2.163, 2.362, 2.5):
        n = _time(.189)
        tap = _texture(rng, n, 264, 1846)*_decay(n, .029, .003)
        splash = _texture(rng, n, 1152, 4983)*_decay(n, .04, .011)
        _put(sea, when, tap+.363*splash, rng.uniform(.053, .15))
        _bubble(rng, sea, when+.005, rng.uniform(324,803), .201, .398)
    sea *= np.minimum(1., np.minimum(t, t[-1]-t)/.175)
    return _room(rng, sea, .167, .253)


def _rain(rng):
    t = _time(2.94)
    shower = (.084*_texture(rng,t,187,597) + .073*_texture(rng,t,545,1667)
              + .082*_texture(rng,t,1478,4823) + .032*_texture(rng,t,3917,7598))
    shower *= _grain(rng,t,4.,.113)
    shower += .051*_texture(rng,t,94,363) * (.24+_pulse(t,.97,.422)+.53*_pulse(t,2.034,.274))
    # Many tiny droplets make the rustle. A few land in a puddle close by.
    for lo,hi,count,width in ((1947,6746,652,.00136), (1084,4327,311,.0027), (485,2121,87,.0043)):
        rain = _texture(rng,t,lo,hi)
        for at in rng.uniform(.035,2.856,count):
            n = _time(width*8)
            i = round(at*RATE)
            impact = _decay(n,width*rng.uniform(.687,1.713),width*.1)*rain[i:i+len(n)]
            _put(shower, at, impact, rng.uniform(.061,.165))
    for at in rng.uniform(.058,2.81,116):
        hz = np.exp(rng.uniform(6.94,8.37))
        _bubble(rng, shower, at, hz, rng.uniform(.091,.299), .26)
    for at in rng.uniform(.081,2.828,22):
        n = _time(.065)
        drop = _texture(rng,n,513,1871)*_decay(n,.009,.002)
        _put(shower, at, drop, rng.uniform(.051,.249))
    shower *= np.minimum(1., np.minimum(t,t[-1]-t)/.211)
    return _room(rng,shower,.21,.244)


def _bird(rng):
    """A small gull calling, with a quieter answer over the water."""
    t = _time(2.597)
    field = .017*_texture(rng,t,270,1726) * _grain(rng,t,4,.76)

    def call(at, length, pitches, volume, roughness):
        n = _time(length)
        u = n/n[-1]
        hz = np.interp(u,np.linspace(0,1,len(pitches)),pitches)
        hz += .038*hz*np.sin(TAU*(11+3*u)*n) + 26*_grain(rng,n,124,.811)
        phase = _phase(hz)
        sound = np.sin(phase) + .174*np.sin(phase*2+.626) + .056*np.sin(phase*3+.516)
        sound += .166*_air(rng,hz,294) + .05*_texture(rng,n,749,3841)
        sound *= np.sin(np.pi*u)**.778 * _grain(rng,n,139,.274)
        sound *= 1-roughness*np.sin(_phase(hz*.064))**2
        _put(field,at,sound,volume)
        _put(field,at+.16,sound,.079*volume)

    call(.024,.219,[934,1241,1389,1522,1311,1021],.614,.247)
    call(.301,.474,[1176,1330,1470,1293,1163,1239,911,704],.556,.511)
    call(1.04,.179,[1261,1429,1331,1016],.393,.227)
    call(1.43,.185,[1408,1662,1557,1135],.221,.079)
    call(1.663,.387,[1150,1354,1247,1095,1137,863],.247,.353)
    field *= np.minimum(1., np.minimum(t,t[-1]-t)/.131)
    return _room(rng,field,.437,.466)


def _clapping(rng, t, people):
    """Small group of hands, each with a different size, pace and start."""
    hands = np.zeros_like(t)
    n = _time(.183)
    for person in range(people):
        beat = rng.uniform(.226,.387)
        hand = rng.uniform(.766,1.25)
        at = .003 if not person else rng.uniform(.048,.297)
        level = rng.uniform(.68,1)
        while at < 1.469:
            size = hand*rng.uniform(.86,1.154)
            pressure = rng.uniform(.56,1.42)
            stretch = rng.uniform(.66,1.48)
            # Three close, irregular finger contacts follow the first palm.
            spread = rng.uniform(.0034,.0102)
            contact = _decay(n,.00379*stretch,.000164)
            for j in (1,2,3):
                d = np.maximum(0,n-j*spread*rng.uniform(.87,1.17)/3)
                contact += _decay(d,rng.uniform(.0011,.0062)*stretch,.000112)*rng.uniform(.464,1.142)
            noise = _texture(rng,n,661,5832)
            white = rng.standard_normal(len(n))
            snap = _texture(rng,n,682*size,2281*size)
            slap = (.533*noise+.319*white+.577*snap)*contact
            # Broadband resonances shift as the palms change shape. The
            # little pressure puff outlasts the direct impact.
            skin = _texture(rng,n,373*size,1797*size)*_decay(n,.0178*stretch,.000473)
            cup = _texture(rng,n,469*size,918*size)*_decay(n,.012*stretch,.000087)
            air = _texture(rng,n,835*size,7350*size)*_decay(n,.046*stretch,.0033)
            clap = np.tanh(.348*(.969*slap+.76*skin+.911*cup+.229*air))
            swell = .339+.653*np.sin(at/1.547*np.pi)**.69
            _put(hands,at,clap,pressure*level*swell)
            at += beat*rng.uniform(.729,1.32)
    return hands


def _applause(rng):
    t = _time(1.799)
    hands = _clapping(rng,t,6)
    # Diffuse indoor reflections, no distinct slapback on top of the flams.
    rt = _time(.401)
    ir = _texture(rng,rt,313,5934)*_decay(rt,.071,.015)
    ir /= np.linalg.norm(ir)
    return hands+.719*signal.fftconvolve(hands,ir)[:len(hands)]


def _party(rng):
    t = _time(1.795)
    party = _clapping(rng,t,5)*.545
    # Pressure pop, then individual fluttering scraps of party paper.
    _strike(rng, party, .006, 183, .028, 1.156, .76)
    party += _texture(rng, t, 344, 4928) * _decay(t, .079, .005)*.588
    for at in rng.uniform(.014, 1.498, 212):
        n = _time(.041)
        rustle = _texture(rng, n, 1936, 8468) * _decay(n, .004, .00046)
        _put(party, at, rustle, rng.uniform(.091,.373)*(1-at/1.62))
    # Brief, wordless cheers with independently varying breath and vowels.
    for i in range(10):
        n = _time(rng.uniform(.336, 1.035))
        u = n / n[-1]
        pitch = rng.uniform(209,387)*(1+rng.uniform(.36,.827)*np.sin(u**rng.uniform(.44,.98)*np.pi))
        pitch *= _grain(rng, n, 84, .033)
        phase = _phase(pitch)
        voice = sum(np.sin(h*phase+rng.uniform(-.45,.45))/h for h in range(1,10))
        voice += rng.normal(0,.393,len(n))
        vowel = signal.lfilter(*signal.iirpeak(rng.uniform(559,822), 2.74, fs=RATE),voice)
        vowel += .72*signal.lfilter(*signal.iirpeak(rng.uniform(1028,1600), 3.54, fs=RATE),voice)
        vowel *= np.sin(u*np.pi)**.58 * _grain(rng,n,19,.381)
        _put(party,rng.uniform(.034,.614),vowel,rng.uniform(.112,.238))
    w = _time(.719)
    scale = np.interp(w,[0,.079,.175,.369,.532,.719],[974,1359,1530,1444,1576,948])
    scale += np.sin(TAU*13.5*w)*31
    whistle = .129*np.sin(_phase(scale)) + .045*_air(rng,scale,125)
    whistle *= np.sin(w/.719*np.pi)**.76*(1.-.933*_pulse(w,.317,.023))
    _put(party,.354,whistle)
    # The last handful of paper flutters past after the whistle.
    for at, length in ((.119,.152),(.891,.294),(1.184,.222),(1.321,.217)):
        n = _time(length)
        flutter = _texture(rng,n,1546,6214)*np.sin(np.pi*n/length)
        flutter *= .5+.5*np.sin(TAU*(23*n+38*n*n))
        _put(party,at,flutter,.096)
    return _room(rng, party, .73, .491)


def render():
    """Return independent mono clips. Loudness balancing is done by the mixer."""
    builders = dict(paper=_paper, back=_back, tick=_tick, style=_style, craft=_craft,
                    floor=_floor, lift=_lift, tram=_tram, applause=_applause, party=_party,
                    photo=_photo, key=_key, pour=_pour, bird=_bird, water=_water, rain=_rain)
    sounds = {}
    for name, build in builders.items():
        rng = np.random.default_rng(int.from_bytes(name.encode('ascii'), 'little'))
        x = build(rng)
        x = signal.sosfilt(signal.butter(2, 56, 'highpass', fs=RATE, output='sos'), x)
        x = signal.sosfilt(signal.butter(3, 9040, fs=RATE, output='sos'), x)
        x[:28] *= np.linspace(0, 1, 28)
        fade = min(round(.024 * RATE), len(x)//8)
        x[-fade:] *= np.linspace(1, 0, fade)**2
        sounds[name] = x * (.84 / np.max(np.abs(x)))
    return sounds
