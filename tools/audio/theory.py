"""Notes, chords and voice leading."""
import re
from itertools import combinations

STEP = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}

# The five-note startup sound that belongs to the whole game: root, fifth, fourth, octave, sixth.
# It ends on the sixth, so it always sounds like a question. Only `ending` answers it.
MOTIF = (0, 7, 5, 12, 9)
MOTIF_MINOR = (0, 7, 5, 12, 8)
MOTIF_BEATS = (1.0, 0.5, 0.5, 1.0, 3.0)

CHORDS = {
    '': (0, 4, 7), 'm': (0, 3, 7), '5': (0, 7), 'dim': (0, 3, 6), 'aug': (0, 4, 8),
    'sus4': (0, 5, 7), 'sus2': (0, 2, 7), '6': (0, 4, 7, 9), 'm6': (0, 3, 7, 9),
    '7': (0, 4, 7, 10), 'maj7': (0, 4, 7, 11), 'm7': (0, 3, 7, 10), 'mM7': (0, 3, 7, 11),
    'm7b5': (0, 3, 6, 10), 'dim7': (0, 3, 6, 9), '7sus4': (0, 5, 7, 10),
    'add9': (0, 4, 7, 14), 'madd9': (0, 3, 7, 14), '69': (0, 4, 7, 9, 14), 'm69': (0, 3, 7, 9, 14),
    '9': (0, 4, 7, 10, 14), 'maj9': (0, 4, 7, 11, 14), 'm9': (0, 3, 7, 10, 14),
    '9sus4': (0, 5, 7, 10, 14), '7b9': (0, 4, 7, 10, 13), '7#9': (0, 4, 7, 10, 15),
    '7#5': (0, 4, 8, 10), '13': (0, 4, 10, 14, 21), 'm11': (0, 3, 7, 10, 17),
    'maj7#11': (0, 4, 7, 11, 18), 'maj13': (0, 4, 11, 14, 21), '7b13': (0, 4, 10, 20),
    '7susb9': (0, 5, 7, 10, 13), 'maj7#5': (0, 4, 8, 11),
}


def note(name):
    """'C#4' -> 61."""
    m = re.fullmatch(r'([A-G])([#b]*)(-?\d)', name)
    if not m:
        raise ValueError(f'bad note {name!r}')
    return STEP[m[1]] + m[2].count('#') - m[2].count('b') + 12 * (int(m[3]) + 1)


def parse_chord(symbol):
    """'Bbmaj7/D' -> (root pc, intervals, bass pc)."""
    body, _, bass = symbol.partition('/')
    m = re.match(r'([A-G][#b]?)(.*)', body)
    root = (note(m[1] + '4')) % 12
    if m[2] not in CHORDS:
        raise ValueError(f'unknown chord {symbol!r}')
    return root, CHORDS[m[2]], (note(bass + '4') % 12 if bass else root)


def chord_pcs(symbol):
    root, iv, bass = parse_chord(symbol)
    return {(root + i) % 12 for i in iv} | {bass}


def bass_note(symbol, lo=28):
    """Lowest bass pitch at or above `lo`."""
    pc = parse_chord(symbol)[2]
    return lo + (pc - lo) % 12


def _essential(symbol, voices):
    """Pitch classes to keep: third, seventh and tensions before fifth and root."""
    root, iv, _ = parse_chord(symbol)
    order = sorted(iv, key=lambda i: (i == 0, i % 12 == 7, i))
    keep = order[:voices] if len(order) > voices else order
    return [(root + i) % 12 for i in keep]


def voicing(symbol, prev=None, lo=52, hi=74, voices=4):
    """Closest voicing to `prev` inside lo..hi with no semitone rubs at the bottom."""
    pcs = _essential(symbol, voices)
    pool = [m for m in range(lo, hi + 1) if m % 12 in pcs]
    size = min(voices, len(pool))
    best, best_cost = None, 1e9
    centre = (lo + hi) / 2
    for combo in combinations(pool, size):
        if len({m % 12 for m in combo}) < min(size, len(pcs)):
            continue
        gaps = [b - a for a, b in zip(combo, combo[1:])]
        cost = sum(4 for g in gaps if g == 1) + sum(3 for g in gaps if g > 9) + (3 if gaps and gaps[0] < 3 else 0)
        cost += abs(sum(combo) / size - centre) * 0.35
        if prev:
            cost += sum(min(abs(m - p) for p in prev) for m in combo) + abs(max(combo) - max(prev)) * 0.5
        if cost < best_cost:
            best, best_cost = combo, cost
    return list(best)


def voice_lead(symbols, lo=52, hi=74, voices=4):
    out, prev = [], None
    for s in symbols:
        prev = voicing(s, prev, lo, hi, voices)
        out.append(prev)
    return out


def parse_line(text):
    """'C4:1 E4,G4:.5! .:2 | A4:1?' -> [(offset, [midi], duration, accent)].

    '.' is a rest, '!' accents, '?' softens, '|' is decoration, '_' as suffix ties long (legato).
    """
    events, pos = [], 0.0
    for tok in text.split():
        if tok == '|':
            continue
        accent = 1.18 if tok.endswith('!') else 0.72 if tok.endswith('?') else 1.0
        name, _, length = tok.rstrip('!?').partition(':')
        length = float(length or 1)
        if name != '.':
            events.append((pos, [note(p) for p in name.split(',')], length, accent))
        pos += length
    return events, pos
