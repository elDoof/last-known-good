"""THE COOLING CHAMBERS. A slow waltz in frost.

F sharp minor and A lydian colours, 3/4 at 112 bpm. Glass FM bells, breath-like choir, water,
a fan far away. In a fight a pump starts and the strings shiver in eighths.
The motif opens the second section in A, over D, like something seen through ice.
"""
from song import Song

A = 'F#m9 Dmaj9 Amaj9 E69 Bm9 F#m9 Dmaj7#11 C#m7'
B = 'Dmaj9 E69 F#m9 C#m7 Bm9 Amaj9/C# Dmaj9 C#7b9'
C = 'F#m9 F#m9 Dmaj7#11 Dmaj7#11 Bm9 Bm9 E9sus4 C#7b9'

BELLS_A = '''.:1 C#5:1 G#5:1 | A5:2! E5:1 | F#5:3 | .:1 E5:1 C#5:1 | B4:2 E5:1 | G#5:3! | F#5:2 C#5:1 | B4:3 |
 .:1 D5:1 F#5:1 | A5:2! C#6:1 | G#5:3 | .:1 A5:1 F#5:1 | G#5:2! E5:1 | C#5:3 | E5:1 G#5:1 B5:1 | G#5:2 .:1'''
MOTIF_B = '''A4:1! E5:.5 D5:.5 A5:1! F#5:3 | B4:1! F#5:.5 E5:.5 B5:1! G#5:3 | C#5:1! G#5:.5 F#5:.5 C#6:1! A5:3 |
 G#5:2 E5:1 B4:3 | D5:1 F#5:1 A5:1! C#6:2 B5:1 | A5:2 G#5:1 E5:3 | F#5:1 A5:1 C#6:1! E6:3 | D6:1 B5:1 G#5:1 F5:2 .:1'''
ICE_C = '''.:3 C#6:1? A5:1? G#5:1? | .:6 | .:3 F#6:1? E6:1? C#6:1? | .:6 | .:3 D6:1? C#6:1? B5:1? | .:6 | F#5:1 A5:1 B5:1 | E6:3 | G#5:1 B5:1 D6:1 | C#6:2 .:1'''


def _calm(s, a, b, c):
    s.track('pad', -25, rev=0.35, low_cut=110, chorus=0.3)
    s.track('bells', -22.5, pan=-0.1, rev=0.5, dly=0.22)
    s.track('ooh', -27, rev=0.5, low_cut=160)
    s.track('vibes', -28, pan=0.3, rev=0.4, dly=0.1)
    s.track('sub', -27, rev=0.05)
    s.track('water', -34, pan=0.5, rev=0.6, dly=0.4)
    s.track('fan', -45, rev=0.0)
    s.comp('pad', 'fm_pad', 0, a, [(0, 6.2, 1.0)], bars_each=2, vel=0.55, lo=54, hi=74)
    s.comp('pad', 'fm_pad', 16, b, [(0, 6.2, 1.0)], bars_each=2, vel=0.6, lo=54, hi=76)
    s.comp('pad', 'fm_pad', 32, c, [(0, 6.2, 0.9)], bars_each=2, vel=0.5, lo=52, hi=72)
    s.line('bells', 'dx_glass', 0, BELLS_A, vel=0.6)
    s.line('bells', 'dx_glass', 16, MOTIF_B, vel=0.68)
    s.line('bells', 'dx_glass', 32, ICE_C, vel=0.6)
    s.comp('ooh', 'choir', 16, b, [(0, 5.8, 1.0)], bars_each=2, vel=0.55, lo=57, hi=72, voices=3, vowel='ooh', attack=0.6)
    s.comp('ooh', 'choir', 32, c, [(0, 5.8, 1.0)], bars_each=2, vel=0.55, lo=57, hi=72, voices=3, vowel='mmh', attack=0.8)
    s.arp('vibes', 'vibes', 0, a + b, '0.2.1.3.2.1.', step=0.5, bars_each=2, vel=0.5, lo=61, hi=80, gate=1.6)
    s.bass('sub', 'sub_bass', 0, a + b + c, '1-----', step=1, bars_each=2, lo=30, vel=0.6)
    s.drums('water', 'drip', 0, '...x....x...' + '.....x......', bars=48, step=0.5, vel=0.6, prob=0.7)
    s.add_loop_noise('fan', 5, -3.5, 90, 2200)


def _combat(s, a, b, c):
    s.track('kick', -23.5, stem='combat', rev=0.06, human=2)
    s.track('snare', -26.5, stem='combat', rev=0.25, human=3)
    s.track('ride', -32, stem='combat', pan=0.3, rev=0.25, human=3)
    s.track('steam', -34, stem='combat', pan=-0.5, rev=0.35)
    s.track('pulse', -22.5, stem='combat', duck=5, rev=0.03, human=2)
    s.track('shiver', -25.5, stem='combat', pan=-0.2, duck=2, rev=0.28)
    s.track('frost', -29, stem='combat', pan=0.35, rev=0.35, dly=0.15)
    s.track('cellos', -25.5, stem='combat', duck=2, rev=0.3)
    s.drums('kick', 'pump', 0, 'X.....x.....', bars=16, vel=0.9)
    s.drums('kick', 'kick_round', 0, 'X.....x..o..', bars=16, vel=0.9)
    s.drums('kick', 'kick_round', 16, 'X..x..x.....X.....x..x..', bars=16, vel=0.92)
    s.drums('kick', 'pump', 32, 'X.....x.....', bars=12, vel=0.9)
    s.drums('kick', 'kick_round', 44, 'X...X...X.X.', bars=4, vel=0.92)
    s.drums('snare', 'snare_relay', 0, '........X...', bars=16, vel=0.75)
    s.drums('snare', 'snare_relay', 16, '......X....o......X...oo', bars=16, vel=0.85)
    s.drums('snare', 'snare_relay', 44, '......X..xXX', bars=4, vel=0.8)
    s.drums('ride', 'ride_glass', 0, 'x...o.x.o...', bars=16, vel=0.7)
    s.drums('ride', 'ride_glass', 16, 'x.o.x.o.x.o.', bars=16, vel=0.75)
    s.drums('ride', 'hat_noise', 16, 'o.xoo.xoo.xo', bars=32, vel=0.6)
    s.drums('steam', 'steam', 0, '......x.....' + '.' * 36, bars=48, vel=0.8)
    for bar in (0, 16, 32):
        s.once('steam', 'crash_glass', bar, 0, 0.9)
    s.bass('pulse', 'acid_bass', 0, a, '1.11.118.11.', bars_each=2, lo=30, vel=0.62, cut=600, q=1.6)
    s.bass('pulse', 'acid_bass', 16, b, '1.181.115.8a', bars_each=2, lo=30, vel=0.72, cut=800, q=1.8)
    s.bass('pulse', 'acid_bass', 32, c, '1.....1...1.', bars_each=2, lo=30, vel=0.62, cut=500, q=1.6)
    s.arp('shiver', 'bowed', 0, a, '021302130213', step=0.5, bars_each=2, vel=0.65, lo=61, hi=80, attack=0.015, gate=0.7)
    s.arp('shiver', 'bowed', 16, b, '0123A3210123', step=0.5, bars_each=2, vel=0.7, lo=61, hi=80, attack=0.015, gate=0.7)
    s.arp('frost', 'dx_glass', 32, c, '0213021A0213', step=0.5, bars_each=2, vel=0.55, lo=66, hi=85, tail=0.8)
    s.comp('cellos', 'bowed', 16, b + c, [(0, 5.6, 1.0)], bars_each=2, vel=0.62, lo=45, hi=62, voices=3, attack=0.25)


def build():
    s = Song('cooling', 112, 48, beats=3, seed=37, room='cold', wow=(3.5, 0.8), warmth=0.9, delay_beats=(1.0, 1.5), grid=0.5)
    parts = tuple(s.changes(bar, x, 2) for bar, x in ((0, A), (16, B), (32, C)))
    _calm(s, *parts)
    _combat(s, *parts)
    return s
