"""Render or verify Monster Office's original, sample-free game audio.

From android/ with Python 3.13 in a virtual environment:

    python -m pip install numpy==2.5.5 scipy==1.18.1 soundfile==0.14.0
    python sound/build.py
    python sound/build.py --check

The checked-in Ogg Vorbis assets play offline without Python. Every source
sound is made here, using seeded physical models and hand-written charts.
To hear a change in isolation use --only music-harbor voice-1-hello and
--out build/audition. Encoded bytes may vary with libsndfile versions.
"""
import argparse
import io
from pathlib import Path
from struct import pack_into, unpack_from
from zlib import crc32

import numpy as np
import soundfile as sf
from scipy import signal

import foley
import neon
import score
import signals
import voices
from ensemble import SR, band

DEST = Path(__file__).resolve().parents[1] / 'app/src/main/assets/audio'
MUSIC = {'music-' + name: fn for name, fn in score.TRACKS.items()}
VOICES = {f'voice-{i}-{reaction}' for i in range(1, 5)
          for reaction in ('hello', 'ask', 'reply', 'joy', 'laugh', 'think')}
FOLEY = set('paper back tick style craft floor lift tram applause party photo key pour bird water rain'.split())
GAME = set(('start win chapter postmark coins hop-call hop-board hop-away hop-bump hop-win hint '
            'arcade-hit arcade-score arcade-miss arcade-jump arcade-bonus arcade-launch arcade-goal').split())
GAME.update(f'arcade-note{i}' for i in range(4))
ALL = set(MUSIC) | VOICES | FOLEY | GAME

# Music is measured over the whole piece. One-shots use their loudest
# 150 ms. This keeps a short click from being boosted for its silent tail.
LEVELS = {
    'music-neon': -20.5, 'arcade-launch': -23, 'arcade-bonus': -22.5, 'arcade-goal': -21,
    **{f'arcade-note{i}': -22 for i in range(4)},
    'music-night': -22.9, 'music-garden': -21.9, 'music-harbor': -21.6,
    'music-party': -21.3, 'music-focus': -21.5, 'music-puddlehop': -21.3,
    'tick': -26, 'back': -25, 'paper': -25, 'photo': -24, 'key': -29, 'style': -24,
    'craft': -24, 'lift': -24.5, 'tram': -24, 'pour': -27, 'floor': -25,
    'water': -28, 'bird': -29, 'rain': -28, 'applause': -24, 'party': -23.5,
    'start': -22, 'coins': -24.5, 'postmark': -22.5, 'hint': -24.5, 'chapter': -20.5,
    'hop-bump': -24, 'hop-board': -25.5, 'hop-call': -23.5, 'hop-away': -23,
    'arcade-hit': -24, 'arcade-miss': -24, 'arcade-jump': -24, 'arcade-score': -23,
}


def loudness(x, music):
    # 48 kHz K-weighting, first shelf then rumble rejection.
    y = signal.lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285],
                       [1, -1.69065929318241, .73248077421585], x, axis=0)
    y = signal.lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], y, axis=0)
    total = np.cumsum(np.sum(y.reshape(len(y), -1) ** 2, axis=1))
    n = min(len(y), int(SR * (.4 if music else .15)))
    ends = np.arange(n - 1, len(y), SR // (10 if music else 120))
    watts = (total[ends] - np.r_[0., total[ends[1:] - n]]) / n
    if music:
        watts = watts[watts > 10 ** ((-70 + .691) / 10)]
        watts = watts[watts >= .1 * np.mean(watts)].mean()
    else:
        watts = np.max(watts)
    return -.691 + 10 * np.log10(max(watts, 1e-12))


def master(name, x):
    stereo = name in MUSIC
    if not np.isfinite(x).all() or np.max(np.abs(x)) <= 0:
        raise ValueError(f'{name}: no usable signal')
    if stereo:
        # Process the loop with pre-roll so the filters never start from silence.
        x = band(np.concatenate([x[-SR:], x]), 35, 12800)[SR:]
    elif name in VOICES:
        x = band(x, 88, 8430)
        # One small office, early reflections only. Dialogue stays up front.
        x = np.pad(x, (0, 3328))
        early = band(x, 230, 4080)
        for ms, gain in ((13, .084), (21, -.052), (36, .066), (52, .031), (67, -.019)):
            x[48*ms:] += gain * early[:-48*ms]
    elif name in GAME:
        x = band(x, 59, 10030)
    target = LEVELS.get(name, -20 if name in VOICES else -21)
    x *= 10 ** ((target - loudness(x, stereo)) / 20)
    # Smooth rare transients, preserve headroom for overlapping streams.
    x = np.tanh(x * .92) / .92
    x *= min(1, .68 / np.max(np.abs(x)))
    if not stereo:
        x[:24] *= np.linspace(0, 1, 24)
        x[-432:] *= np.linspace(1, 0, 432)
    return np.asarray(x, np.float32)


def ogg_crc_table():
    table = []
    for i in range(256):
        acc = i << 24
        for _ in range(8):
            acc = ((acc << 1) ^ (0x04c11db7 if acc & 0x80000000 else 0)) & 0xffffffff
        table.append(acc)
    return table


CRC = ogg_crc_table()


def vorbis(name, samples):
    # libsndfile picks random stream serials. Stabilize each Ogg page so
    # identical local rebuilds have an empty git diff.
    data = io.BytesIO()
    sf.write(data, samples, SR, format='OGG', subtype='VORBIS', compression_level=.42)
    blob = bytearray(data.getvalue())
    serial = crc32(name.encode('ascii'))
    pos = 0
    while pos < len(blob):
        if blob[pos:pos + 4] != b'OggS':
            raise ValueError(f'{name}: malformed page')
        start = pos + 27
        header = start + blob[pos+26]
        end = header + sum(blob[start:header])
        pack_into('<I', blob, pos + 14, serial)
        pack_into('<I', blob, pos + 22, 0)
        crc = 0
        for byte in memoryview(blob)[pos:end]:
            crc = ((crc << 8) & 0xffffffff) ^ CRC[(crc >> 24) ^ byte]
        pack_into('<I', blob, pos + 22, crc)
        pos = end
    return bytes(blob)


def verify(name, data, expected=None):
    stereo = name in MUSIC
    with sf.SoundFile(io.BytesIO(data)) as f:
        if (f.samplerate, f.channels, f.subtype) != (SR, 2 if stereo else 1, 'VORBIS'):
            raise ValueError(f'{name}: unexpected format')
        if expected is not None and len(f) != expected:
            raise ValueError(f'{name}: encoder changed loop length')
        x = f.read()
    if not np.isfinite(x).all() or abs(x).max() < .001 or abs(x).max() > .89:
        raise ValueError(f'{name}: unsafe peak or invalid samples')
    if unpack_from('<I', data, 14)[0] != crc32(name.encode('ascii')):
        raise ValueError(f'{name}: stale asset or incorrect name')
    sec = len(x) / SR
    level = loudness(x, stereo)
    if name == 'music-neon':
        chart = list(neon.hits())
        if (len(x) != 48 * SR or len(neon.CHART) != 24 or neon.STEP != SR//4 or
                any(len(bar) != 8 for bar in neon.CHART) or len(chart) != 93 or
                chart[0] != (2*SR, 0) or chart[-1] != (46*SR, 0)):
            raise ValueError('Neon Quartet clock disagrees with the game chart')
        for beat in range(4):
            start = beat * SR//2
            if np.max(abs(x[start:start+288])) < .04:
                raise ValueError('Neon Quartet count-in is late')
    if name.startswith('arcade-note'):
        if len(x) > neon.STEP or np.max(abs(x[:96])) < .03:
            raise ValueError(f'{name}: pad would be late or overlap another slot')
    if stereo:
        # The wrap is an ordinary sample transition, not a zero crossing.
        jump = np.max(abs(x[-1] - x[0]))
        limit = np.quantile(abs(np.diff(x, axis=0)), .999) * 1.6 + .0003
        if jump > limit or not 30 <= sec <= 60 or not -24.5 <= level <= -19:
            raise ValueError(f'{name}: loop check failed ({jump:.5f}, {limit:.5f}, {level:.1f})')
    elif not .05 <= sec <= 3.1 or not -32 <= level <= -18 or len(x) * 2 > 1_000_000:
        raise ValueError(f'{name}: unexpected one-shot length or level')
    return f'{name:18s} {sec:6.3f}s {level:5.1f} LU  {20*np.log10(abs(x).max()):5.1f} dBFS  {len(data)/1024:6.1f} KiB'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Only inspect existing Android files')
    parser.add_argument('--only', nargs='+', choices=sorted(ALL), help='Select named cues')
    parser.add_argument('--out', type=Path, default=DEST)
    args = parser.parse_args()
    names = set(args.only or ALL)
    assets = {}
    if not args.check:
        args.out.mkdir(parents=True, exist_ok=True)
        for group, generator in ((VOICES, voices), (FOLEY, foley), (GAME, signals)):
            if names & group:
                batch = generator.render()
                if batch.keys() != group:
                    raise ValueError(f'Unexpected keys: {batch.keys() ^ group}')
                assets.update(batch)
    total = 0
    for name in sorted(names):
        path = args.out / (name + '.ogg')
        if args.check:
            data = path.read_bytes()
            report = verify(name, data)
        else:
            x = master(name, MUSIC[name]() if name in MUSIC else assets[name])
            data = vorbis(name, x)
            report = verify(name, data, len(x))
            if not path.exists() or path.read_bytes() != data:
                path.write_bytes(data)
        print(report, flush=True)
        total += len(data)
    print(f'{len(names)} verified cues, {total / 1048576:.2f} MiB')


if __name__ == '__main__':
    main()
