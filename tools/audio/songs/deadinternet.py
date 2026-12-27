"""THE DEAD INTERNET. Hold music for a call that nobody will ever answer.

E flat major, 78 bpm, heavily tape-worn, everything through a tired sound card. Cheerful
turnarounds, slightly out of tune. In a fight a broken drum loop runs at double speed
underneath it and the hold music does not notice. Motif in E flat, over A flat.
"""
from song import Song

A = 'Ebmaj9 Cm9 Fm9 Bb13 Gm7 C7b9 Fm9 Bb9sus4'
B = 'Abmaj9 Bb7/Ab Gm7 Cm9 Fm9 Dbmaj7#11 Ebmaj9 Ebmaj9'
C = 'Cm9 Abmaj9 Ebmaj9 Gm7 Fm9 Fm9 Bb13 Bb9sus4'

FLUTE_A = '''.:.5 Bb4:.5 Eb5:.5 F5:.5 G5:1.5! F5:.5 | Eb5:1.5 D5:.5 Bb4:1.5 .:.5 | .:.5 C5:.5 Eb5:.5 G5:.5 Ab5:1! G5:.5 F5:.5 |
 G5:1 F5:1 D5:1.5 .:.5 | .:.5 D5:.5 F5:.5 G5:.5 Bb5:1! G5:1 | Bb4:1 Db5:1 E5:1 G5:1 | Ab5:1.5! G5:.5 F5:1 C5:1 | Eb5:1 F5:1 C5:1.5 .:.5'''
MOTIF_B = '''Eb4:1! Bb4:.5 Ab4:.5 Eb5:1! C5:3 .:2 | G4:1! D5:.5 C5:.5 G5:1! Eb5:3 .:1 D5:1 |
 C5:1 Eb5:1 G5:1 Ab5:1 | G5:2 F5:1 Db5:1 | Bb4:3 F5:1 | G5:3 .:1'''
KEYS_C = '''.:1 G5:.5 Eb5:.5 D5:1 Bb4:1 | C5:2 .:1 Eb5:1 | .:1 Bb5:.5 G5:.5 F5:1 D5:1 | Bb4:2 .:2 |
 .:1 Ab5:.5 G5:.5 Eb5:1 C5:1 | Ab4:2 C5:1 Eb5:1 | G5:1.5 F5:.5 D5:1 C5:1 | F5:2 C5:1 Bb4:1'''


def _calm(s, a, b, c):
    s.track('ep', -24, rev=0.25, chorus=0.5, crush=(9, 18000), high_cut=6500)
    s.track('flute', -22.5, pan=-0.1, rev=0.35, dly=0.2, chorus=0.3)
    s.track('box', -26, pan=0.25, rev=0.4, dly=0.25, crush=(8, 14700), high_cut=6000)
    s.track('strings', -29, rev=0.4, low_cut=200, high_cut=5000, chorus=0.3)
    s.track('bass_soft', -25, rev=0.03, high_cut=1500)
    s.track('kit', -32, pan=0.15, rev=0.15, crush=(8, 16000))
    s.track('line_noise', -48, rev=0.0)
    s.track('modem', -40, pan=-0.6, rev=0.5, dly=0.4)
    lazy = [(0, 1.3, 1.0), (1.5, 0.45, 0.6), (2.5, 1.3, 0.85)]
    s.comp('ep', 'ep', 0, a, lazy, vel=0.5, lo=53, hi=73, strum=0.015)
    s.comp('ep', 'ep', 8, b, [(0, 1.8, 1.0), (2, 1.8, 0.8)], vel=0.52, lo=53, hi=73, strum=0.02)
    s.comp('ep', 'ep', 16, c, lazy, vel=0.46, lo=53, hi=73, strum=0.015)
    s.line('flute', 'reed', 0, FLUTE_A, vel=0.6)
    s.line('box', 'music_box', 8, MOTIF_B, vel=0.72, up=12)
    s.line('flute', 'reed', 8, MOTIF_B, vel=0.45)
    s.line('box', 'music_box', 16, KEYS_C, vel=0.66)
    s.comp('strings', 'bowed', 8, b + c, [(0, 3.9, 1.0)], vel=0.5, lo=60, hi=79, voices=3, attack=0.35)
    s.bass('bass_soft', 'round_bass', 0, a, '1--55-1a', lo=32, vel=0.6)
    s.bass('bass_soft', 'round_bass', 8, b, '1--15---', lo=32, vel=0.6)
    s.bass('bass_soft', 'round_bass', 16, c, '1--55-1a', lo=32, vel=0.6)
    s.drums('kit', 'rim_key', 0, '....x.......x...', bars=24, vel=0.6)
    s.drums('kit', 'hat_key', 0, 'x.o.x.o.x.o.x.oo', bars=24, vel=0.5)
    s.drums('modem', 'zap_mod', 0, '.' * 55 + 'xx.x.....', bars=24, step=0.25, vel=0.7)
    s.add_loop_noise('line_noise', 9, -2.0, 250, 5000)


def _combat(s, a, b, c):
    s.track('kick', -23, stem='combat', rev=0.04, human=2)
    s.track('snare', -24.5, stem='combat', rev=0.14, human=2.5)
    s.track('hats', -30, stem='combat', pan=0.2, rev=0.05, human=2)
    s.track('reese', -22, stem='combat', duck=5, rev=0.03, chorus=0.25, high_cut=2600, human=2)
    s.track('rave', -27, stem='combat', pan=0.25, duck=2, rev=0.25, dly=0.2, crush=(7, 13000))
    s.track('spam', -29.5, stem='combat', pan=-0.35, duck=2, rev=0.2, dly=0.25, high_cut=7000)
    breaks = (('X.x.......xx....', '....X..o.o..X..o'), ('X.x.......x..x..', '....X..o.o....X.'))
    fast = 0.125  # sixteenths at 156 bpm
    for bar in range(0, 24):
        sparse = 16 <= bar < 20
        k, sn = breaks[bar % 2]
        s.drums('kick', 'break_kick', bar, 'X.......x.......' if sparse else k + breaks[0][0], bars=1, step=fast, vel=0.9)
        s.drums('snare', 'break_snare', bar, '....X.......X...' if sparse else breaks[0][1] + sn, bars=1, step=fast, vel=0.85)
    s.drums('hats', 'break_hat', 0, 'x.x.x.x.x.xox.x.', bars=16, step=fast, vel=0.6)
    s.drums('hats', 'break_hat', 16, 'x...x...x...x...', bars=4, step=fast, vel=0.6)
    s.drums('hats', 'break_hat', 20, 'xoxoxoxoxoxoxrxo', bars=4, step=fast, vel=0.6)
    s.drums('snare', 'break_snare', 7, 'o.x.o.x.xxxxXXXX', bars=0.5, step=fast, vel=0.8)
    s.drums('hats', 'crash_junk', 8, 'x', bars=0.25, step=1, vel=0.9)
    long_bass = [(0, 1.4, 1.0), (1.5, 0.45, 0.9), (2.25, 1.0, 1.0), (3.5, 0.4, 0.9)]
    for i, sym in enumerate(a + b + c):
        from theory import bass_note
        root = bass_note(sym, 31)
        for k, (pos, dur, acc) in enumerate(long_bass if not 16 <= i < 20 else long_bass[:1]):
            m = root + (12 if k == 3 and i % 2 else 0)
            s.note('reese', 'lead_saw', i * 4 + pos, m, dur, 0.7 * acc, detune=17, cut=900)
            s.note('reese', 'sub_bass', i * 4 + pos, m, dur, 0.8 * acc)
    s.comp('rave', 'organ', 0, a, [(0.75, 0.2, 1.0), (1.5, 0.2, 0.8), (3.25, 0.2, 0.9)], vel=0.6, lo=58, hi=77)
    s.comp('rave', 'organ', 8, b, [(0, 0.3, 1.0), (0.75, 0.2, 0.8), (2.75, 0.3, 1.0)], vel=0.62, lo=58, hi=77)
    s.comp('rave', 'bowed', 16, c, [(0, 3.8, 1.0)], vel=0.6, lo=58, hi=77)
    s.arp('spam', 'chip', 8, b, '0.1.2.3.A.3.2.1.', step=0.125, vel=0.5, lo=65, hi=82, gate=0.8)
    s.arp('spam', 'chip', 20, c[4:], '0123A3210123ABA3', step=0.125, vel=0.5, lo=65, hi=82, gate=0.8)


def build():
    s = Song('deadinternet', 78, 24, swing=0.12, grid=0.5, seed=53, room='web', wow=(15, 3.5), warmth=1.6, delay_beats=(0.75, 1.0), hiss=-60)
    parts = (s.changes(0, A), s.changes(8, B), s.changes(16, C))
    _calm(s, *parts)
    _combat(s, *parts)
    return s
