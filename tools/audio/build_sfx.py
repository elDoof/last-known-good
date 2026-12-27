"""Render sound effects, then write audio.json and the licence list.

    .tools/venv-audio/bin/python tools/audio/build_sfx.py
"""
import csv
import json
import zlib

import numpy as np

import samples
from build_music import CACHE, OUT as MUSIC, REGIONS, SINGLES, STINGS
from dsp import SR, db, edges, eq, hp, true_peak
from master import loudness, write_ogg
from samples import OGA, PACKS, ROOT
from sfx import combat, ui_cards, world  # noqa: F401  (importing registers the recipes)
from sfx.common import CATEGORIES, RECIPES

OUT = ROOT / 'assets' / 'audio' / 'sfx'
RES = 'res://assets/audio'
CEILING_DB = -1.6
MUSIC_UNDER_DB = -4.0  # files are mastered near -18 LUFS; the game plays them this far down so hits stay on top
QUALITY = 0.6


def peak_loudness(x):
    """Loudest 400 ms in LUFS. Short cues are padded, so length does not flatter them."""
    n = int(0.45 * SR)
    if len(x) <= n:
        return loudness(x)
    return max(loudness(x[i:i + n]) for i in range(0, len(x) - n + 1, SR // 10))


def soft_limit(x, ceiling):
    """Rounds off only what sticks out above 70% of the ceiling."""
    knee = 0.7 * ceiling
    a = np.abs(x)
    over = knee + (ceiling - knee) * np.tanh((a - knee) / (ceiling - knee))
    return np.where(a > knee, np.sign(x) * over, x)


def finish(y, target):
    """High-pass, trim the silent end, set loudness, keep the peak under the ceiling."""
    y = y if y.ndim > 1 else y[:, None]
    y = np.stack([hp(y[:, c], 32) for c in range(y.shape[1])], axis=1)
    level = np.abs(y).max(axis=1)
    last = np.nonzero(level > level.max() * 10 ** (-56 / 20))[0][-1]
    y = edges(y[: last + 1], 0.0008, 0.02)
    y = np.concatenate([y, np.zeros((int(0.004 * SR), y.shape[1]))])
    y = y * db(target - peak_loudness(y))
    y = soft_limit(y, db(CEILING_DB))
    peak = true_peak(y)
    return y * min(1.0, db(CEILING_DB) / peak)


def tame(y):
    """Small dip where phone and laptop speakers bite."""
    pad = np.concatenate([y, np.zeros((SR // 4,) + y.shape[1:])])
    return eq(pad, ('peak', 3600, -2.0, 0.9))[: len(y)]


def render_all():
    OUT.mkdir(parents=True, exist_ok=True)
    table, wanted = {}, set()
    for name, (fn, cat, count, pitch_var) in RECIPES.items():
        target, bus = CATEGORIES[cat]
        files = []
        for v in range(count):
            stem = f'{name}_{v + 1}' if count > 1 else name
            samples.track(f'sfx/{name}')
            y = finish(tame(fn(v, np.random.default_rng(zlib.crc32(stem.encode())))), target)
            write_ogg(OUT / f'{stem}.ogg', y, QUALITY)
            files.append(f'{RES}/sfx/{stem}.ogg')
            wanted.add(f'{stem}.ogg')
        table[name] = {'files': files, 'volume_db': 0.0, 'pitch_var': pitch_var, 'bus': bus}
    for stale in OUT.glob('*.ogg'):
        if stale.name not in wanted:
            stale.unlink()
    return table


def music_table():
    table = {}
    for name in (*REGIONS, *SINGLES, *STINGS):
        meta = json.loads((CACHE / f'{name}.json').read_text())
        stems = ('calm', 'combat') if name in REGIONS else (None,)
        files = {s: f'{RES}/music/{name}_{s}.ogg' if s else f'{RES}/music/{name}.ogg' for s in stems}
        entry = {'files': files} if name in REGIONS else {'file': files[None]}
        table[name] = {**entry, 'bpm': meta['bpm'], 'beats_per_bar': meta['beats'], 'bars': meta['bars'], 'loop': meta['loop'],
                       'volume_db': 0.0 if name in STINGS else MUSIC_UNDER_DB}
    return table


def write_licences():
    """One row per output that contains recordings, plus one for the synthesised rest."""
    rows = []
    uses = {k: v for k, v in samples.usage().items() if k.startswith('sfx/')}
    for name in (*REGIONS, *SINGLES, *STINGS):
        uses[f'music/{name}'] = json.loads((CACHE / f'{name}.json').read_text())['samples']
    for out, refs in sorted(uses.items()):
        by_pack = {}
        for r in refs:
            by_pack.setdefault(r.split('/')[0], []).append(r.split('/')[1])
        for pack, clips in sorted(by_pack.items()):
            title, author, page = PACKS[pack]
            part = 'percussion only; composition and all pitched parts are original' if out.startswith('music') else 'layered with original synthesis'
            rows.append([f'assets/audio/{out}*.ogg', title, author, OGA + page, 'CC0 1.0', f"clips: {' '.join(clips)}; trimmed, filtered, repitched, {part}"])
    pure = sorted(k for k, v in uses.items() if not v)
    rows.append(['assets/audio/** (everything not listed above, and all music compositions)', 'Original synthesis and composition', 'LAST KNOWN GOOD project',
                 'tools/audio/', 'Project original', 'rendered by the scripts in tools/audio; no third-party audio in: ' + ', '.join(pure)])
    with open(ROOT / 'docs' / 'licenses' / 'audio.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['file', 'title', 'author', 'source_url', 'license', 'changes'])
        w.writerows(rows)
    return len(rows)


def main():
    table = render_all()
    data = {'sfx': table, 'music': music_table()}
    (ROOT / 'assets' / 'audio' / 'audio.json').write_text(json.dumps(data, indent=1))
    print(len(table), 'sounds,', sum(len(t['files']) for t in table.values()), 'files,', len(data['music']), 'pieces of music,', write_licences(), 'licence rows')


if __name__ == '__main__':
    assert MUSIC.exists(), 'run build_music.py first'
    main()
