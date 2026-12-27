"""CC0 recordings: loading, trimming, repitching, and a record of which ones were used.

Sources live outside the shipped project in .tools/dl/audio_<pack>/ (see PACKS for origin).
"""
import functools
import pathlib

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

from dsp import SR, bp, edges, hp, lp, secs

ROOT = pathlib.Path(__file__).resolve().parents[2]
DL = ROOT / '.tools' / 'dl'
OGA = 'https://opengameart.org/content/'

# pack folder -> (title, author, page). Every page states CC0 1.0 (checked 2026-12-24).
PACKS = {
    'amiga': ('Floppy drive sounds', 'asie', 'amiga-600-floppy-drive-sounds'),
    'keyboard': ('Keyboard Soundpack 1', 'unicaegames', 'keyboard-soundpack-1-typing-and-single-keystrokes'),
    'typewriter': ('Typewriter Sounds', 'Cassie-OrbitGames', 'typewriter-sounds'),
    'taperec': ('Tape Recorder Opening and Closing', 'Spring Spring', 'tape-recorder-opening-and-closing-sound-effects'),
    'equip': ('Equipment Clicks III', 'LFA', 'equipment-clicks-iii'),
    'clickety': ('87 Clickety Clips', 'OwlishMedia', '87-clickety-clips'),
    'breaker': ('Circuit Breaker', 'CleytonKauffman', 'sfx-circuit-breaker'),
    'plug': ('Plug In, Plug Out', 'CleytonKauffman', 'sfx-plug-in-plug-out'),
    'metalint': ('Metal Interactions', 'qubodup', 'metal-interactions'),
    'elevator': ('Old Elevator Door', 'sinny', 'old-elevator-door'),
    'poweroff': ('Machine Shutting Down', 'Cough-E', 'machine-shutting-down'),
    'elec': ('Electricity Game Sound Pack', 'faxcorp', 'electricity-game-sound-pack'),
    'steam': ('Steam Release Sounds', 'bart', 'steam-release-sounds'),
    'drill': ('Quick Drill Fix', 'qubodup', 'quick-drill-fix'),
    'cc100a': ('100 CC0 SFX', 'rubberduck', '100-cc0-sfx'),
    'cc100b': ('100 CC0 SFX #2', 'rubberduck', '100-cc0-sfx-2'),
    'metalwood': ('100 CC0 Metal and Wood SFX', 'rubberduck', '100-cc0-metal-and-wood-sfx'),
    'breaking': ('75 CC0 Breaking / Falling / Hit SFX', 'rubberduck', '75-cc0-breaking-falling-hit-sfx'),
    'scifi60': ('60 CC0 Sci-Fi SFX', 'rubberduck', '60-cc0-sci-fi-sfx'),
    'mech': ('Mechanical Sounds', 'BMacZero', 'mechanical-sounds'),
    'fan': ('Large Fan Loop', 'Kresiek The Furry', 'sound-effect-large-fan-loop'),
    'lightsw': ('Light Switch On and Off', 'FunnyDude', 'light-switch-turn-on-and-off-sfx-0'),
    'buzz': ('Electric Buzz', 'themightyglider', 'electric-buzz'),
    'retro': ('Retro Computer Noise', 'aquinn', 'retro-computer-noise'),
    'metalimp': ('Metal Impact Sounds', 'BMacZero', 'metal-impact-sounds'),
    'kcasino': ('Casino Audio', 'Kenney', '54-casino-sound-effects-cards-dice-chips'),
    'kiface': ('Interface Sounds', 'Kenney', 'interface-sounds'),
    'kui': ('UI SFX Set', 'Kenney', '51-ui-sound-effects-buttons-switches-and-clicks'),
    'kscifi': ('Sci-Fi Sounds', 'Kenney', 'sci-fi-sounds'),
}

_used = {}  # output file -> set of 'pack/file'
_current = [None]


def track(output):
    """All samples loaded from now on are credited to `output`."""
    _current[0] = output
    _used.setdefault(output, set())


def usage():
    return {k: sorted(v) for k, v in _used.items()}


@functools.lru_cache(maxsize=None)
def _find(pack, name):
    hits = [p for p in sorted((DL / f'audio_{pack}').rglob('*')) if p.is_file() and p.suffix != '.zip'
            and (p.stem == name or p.stem.endswith('__' + name))]
    if not hits:
        raise FileNotFoundError(f'{pack}/{name}')
    return hits[0]


@functools.lru_cache(maxsize=None)
def _load(pack, name):
    x, sr = sf.read(_find(pack, name), always_2d=True)
    x = x.mean(axis=1)
    if sr != SR:
        g = np.gcd(sr, SR)
        x = resample_poly(x, SR // g, sr // g)
    x = x - x.mean()
    x = x / (np.abs(x).max() + 1e-9)
    x.setflags(write=False)
    return x


def smp(ref, pitch=0.0, start=None, dur=None, fade=0.03, lo=None, hi=None, gain=1.0, thresh=0.06, rev=False):
    """'pack/name' -> peak-normalised mono clip, onset-aligned unless `start` is given."""
    pack, name = ref.split('/')
    if _current[0]:
        _used[_current[0]].add(ref)
    x = _load(pack, name)
    if start is None:
        start = max(0, int(np.argmax(np.abs(x) > thresh)) - secs(0.0015)) / SR
    x = x[int(start * SR):]
    if pitch:
        step = 2 ** (pitch / 12)
        if step > 1:
            x = lp(x, SR / 2 / step * 0.9)
        x = np.interp(np.arange(0, len(x) - 1, step), np.arange(len(x)), x)
    if dur:
        x = x[: secs(dur)]
    if lo:
        x = hp(x, lo)
    if hi:
        x = lp(x, hi)
    if rev:
        x = x[::-1]
    x = x / (np.abs(x).max() + 1e-9) * gain
    return edges(x, 0.0008, min(fade, len(x) / SR / 3))


def band(x, fc, q=2.0):
    return bp(x, fc, q)
