"""Measure the shipped audio, because nobody in the build chain can hear it.

    .tools/venv-audio/bin/python tools/audio/check_audio.py [--plots DIR]
Checks the decoded OGG files, not the buffers they came from. Exit code 1 on any failure.
"""
import argparse
import json
import pathlib
import sys

import numpy as np
import soundfile as sf

from dsp import SR, true_peak
from master import TARGET_DB, TARGET_HZ, loudness, third_octaves
from samples import ROOT
from theory import chord_pcs

AUDIO = ROOT / 'assets' / 'audio'
CACHE = ROOT / '.tools' / 'audio_cache'
MAX_MB = 60


def db10(x):
    return 20 * np.log10(np.abs(x) + 1e-12)


def load(path):
    x, sr = sf.read(path, always_2d=True)
    assert sr == SR, f'{path} is {sr} Hz'
    return x


def seam(x, bar):
    """How the join compares with ordinary moments of the same track. Values near 1 are inaudible.

    step: largest second difference at the join / 99.9th percentile elsewhere.
    flux: spectral change across the join / the largest such change at any other bar line.
    """
    y = x.mean(axis=1)
    d2 = np.abs(np.diff(np.concatenate([y[-2000:], y[:2000]]), 2))
    ref = np.percentile(np.abs(np.diff(y, 2)), 99.9)
    w = 2048
    win = np.hanning(w)
    spec = lambda s: np.log10(np.abs(np.fft.rfft(s * win))[2:400] + 1e-3)
    joined = np.concatenate([y[-w:], y[:w]])
    here = np.abs(spec(joined[w // 2: w // 2 + w]) - spec(joined[:w])).mean()
    lines = np.arange(bar, len(y) - 2 * w, bar).astype(int)
    usual = [np.abs(spec(y[i - w // 2:i + w // 2]) - spec(y[i - w:i])).mean() for i in lines]
    return round(float(d2[1990:2008].max() / ref), 2), round(float(here / max(usual)), 2)


def longest_gap(x, floor=-60):
    win = SR // 20
    y = np.abs(x).max(axis=1)
    lev = db10(np.maximum.reduceat(y, np.arange(0, len(y), win)))
    best = run = 0
    for quiet in lev < floor:
        run = run + 1 if quiet else 0
        best = max(best, run)
    return best / 20


def spikes(x):
    """dB by which the loudest half-second stands above the median one: catches fills that jump out."""
    w = SR // 2
    y = x[: len(x) // w * w].reshape(-1, w, x.shape[1])
    lev = 10 * np.log10((y ** 2).mean(axis=(1, 2)) + 1e-9)
    return round(float(lev.max() - np.median(lev)), 1)


def tonal(x):
    """(mud, harsh): dB by which 200-400 Hz and 3-5 kHz stand above the neighbours expected of them."""
    d = third_octaves(x) - TARGET_DB
    d = d - np.median(d[2:11])
    pick = lambda lo, hi: float(np.mean([v for f, v in zip(TARGET_HZ, d) if lo <= f <= hi]))
    return round(pick(200, 420), 1), round(pick(2400, 5000), 1)


def chroma_match(x, meta):
    """Share of tonal energy (110-2000 Hz) that lands on notes of the written chord."""
    y = x.mean(axis=1)
    spb = 60 / meta['bpm']
    scores = []
    for beat, length, sym in meta['harmony']:
        a, b = int(beat * spb * SR), int((beat + length) * spb * SR)
        seg = y[a:b] * np.hanning(max(b - a, 1))[: len(y[a:b])]
        p = np.abs(np.fft.rfft(seg)) ** 2
        f = np.fft.rfftfreq(len(seg), 1 / SR)
        ok = (f > 110) & (f < 2000)
        pc = np.round(69 + 12 * np.log2(f[ok] / 440)).astype(int) % 12
        pcs = chord_pcs(sym)
        scores.append(p[ok][np.isin(pc, list(pcs))].sum() / (p[ok].sum() + 1e-12))
    return round(float(np.mean(scores)), 2), round(float(np.min(scores)), 2)


def clashes(meta):
    """Written notes that sit a semitone above a chord tone for a beat or more: likely wrong notes."""
    found = []
    for beat, dur, midi, track, _stem, _v in meta['score']:
        if dur < 0.85:
            continue
        chord = next((s for b, n, s in meta['harmony'] if b <= beat < b + n), None)
        pcs = chord_pcs(chord) if chord else set()
        pc = midi % 12
        if chord and pc not in pcs and (pc - 1) % 12 in pcs:
            bar = int(beat // meta['beats'])
            found.append((track, bar, round(beat - bar * meta['beats'], 2), int(midi), chord))
    return sorted(set(found))


def check_music(fail):
    rows = {}
    paths = {p.stem: p for p in sorted((AUDIO / 'music').glob('*.ogg'))}
    for stem, path in paths.items():
        x = load(path)
        base = stem.removesuffix('_calm').removesuffix('_combat')
        meta = json.loads((CACHE / f'{base}.json').read_text())
        row = {'sec': round(len(x) / SR, 2), 'lufs': round(loudness(x), 1), 'tp': round(float(db10(true_peak(x))), 1),
               'dc': float(f'{np.abs(x.mean(axis=0)).max():.1e}'), 'gap': longest_gap(x), 'mb': round(path.stat().st_size / 1e6, 2)}
        row['mud'], row['harsh'] = tonal(x)
        row['spike'] = spikes(x)
        fail(row['spike'] > 6.5 and meta['loop'], stem, f"a moment is {row['spike']} dB over the median")
        if meta['loop']:
            row['seam_step'], row['seam_flux'] = seam(x, meta['beats'] * 60 / meta['bpm'] * SR)
            expected = round(meta['bars'] * meta['beats'] * 60 / meta['bpm'] * SR)
            fail(len(x) != expected, stem, f'length {len(x)} != {expected}')
            fail(row['seam_step'] > 1.5 or row['seam_flux'] > 1.15, stem, f"seam {row['seam_step']} {row['seam_flux']}")
            fail(row['gap'] > 0.6, stem, f"silent for {row['gap']} s")
            fail(not 60 <= row['sec'] <= 120, stem, f"{row['sec']} s")
        if not stem.endswith('_combat'):
            row['chroma'] = chroma_match(x, meta)
        fail(row['tp'] > -0.9, stem, f"true peak {row['tp']}")
        fail(row['dc'] > 1e-3, stem, f"DC {row['dc']}")
        fail(row['mud'] > 4.5 or row['harsh'] > 4.5, stem, f"tone mud {row['mud']} harsh {row['harsh']}")
        rows[stem] = row
        if stem.endswith('_combat'):
            calm = load(paths[f'{base}_calm'])
            fail(len(calm) != len(x), stem, 'stem lengths differ')
            both = calm + x
            rows[f'{base}_SUM'] = {'lufs': round(loudness(both), 1), 'tp': round(float(db10(true_peak(both))), 1),
                                   'tone': tonal(both), 'chroma': chroma_match(both, meta)}
            fail(rows[f'{base}_SUM']['tp'] > -0.5, base, f"sum peaks at {rows[f'{base}_SUM']['tp']}")
    return rows


def check_sfx(fail):
    rows = {}
    for path in sorted((AUDIO / 'sfx').glob('*.ogg')):
        x = load(path)
        y = np.abs(x).max(axis=1)
        rows[path.stem] = {'sec': round(len(x) / SR, 2), 'lufs': round(loudness(x), 1), 'peak': round(float(db10(true_peak(x))), 1),
                           'start': round(float(db10(y[:8].max())), 0), 'end': round(float(db10(y[-32:].max())), 0),
                           'onset_ms': round(float(np.argmax(y > y.max() * 0.1)) / SR * 1000, 1)}
        r = rows[path.stem]
        fail(r['peak'] > -0.95, path.stem, f"peak {r['peak']}")
        fail(r['start'] > -30 or r['end'] > -45, path.stem, f"edge click start {r['start']} end {r['end']}")
        fail(np.abs(x.mean(axis=0)).max() > 3e-3, path.stem, 'DC offset')
    return rows


def plot(out, names):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    out.mkdir(parents=True, exist_ok=True)
    for name in names:
        path = AUDIO / 'music' / f'{name}.ogg'
        x = load(path).mean(axis=1)
        fig, ax = plt.subplots(2, 1, figsize=(15, 8), height_ratios=[3, 1])
        ax[0].specgram(x, NFFT=4096, Fs=SR, noverlap=2048, cmap='magma', vmin=-140, vmax=-40)
        ax[0].set_yscale('symlog', linthresh=200)
        ax[0].set_ylim(30, 18000)
        ax[0].set_title(name)
        env = np.abs(x[: len(x) // 1000 * 1000]).reshape(-1, 1000).max(axis=1)
        ax[1].fill_between(np.arange(len(env)) * 1000 / SR, env, -env)
        ax[1].set_xlim(0, len(x) / SR)
        fig.tight_layout()
        fig.savefig(out / f'{name}.png', dpi=60)
        plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--plots', type=pathlib.Path)
    ap.add_argument('--notes', action='store_true', help='list written notes that rub against the chord')
    args = ap.parse_args()
    problems = []
    fail = lambda bad, who, what: problems.append(f'{who}: {what}') if bad else None
    music, sfx = check_music(fail), check_sfx(fail)
    for table in (music, sfx):
        for name, row in table.items():
            print(f'{name:22}', ' '.join(f'{k}={v}' for k, v in row.items()))
    if args.notes:
        for p in sorted(CACHE.glob('*.json')):
            for c in clashes(json.loads(p.read_text())):
                print('rub', p.stem, *c)
    if args.plots:
        plot(args.plots, [n for n in music if not n.endswith('_SUM')])
    total = sum(p.stat().st_size for p in AUDIO.rglob('*.ogg')) / 1e6
    fail(total > MAX_MB, 'total', f'{total:.1f} MB')
    print(f'\ntotal {total:.1f} MB, {len(problems)} problem(s)')
    print('\n'.join(problems))
    sys.exit(bool(problems))


if __name__ == '__main__':
    main()
