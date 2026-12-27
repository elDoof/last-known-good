"""Boss themes. boss_a: a press line in D minor. boss_b: seven-eight in B minor, always one step
short. final_boss: C minor, organ against machine, and in the middle everything stops while
somebody asks whether you are still there."""
from song import Song

# ---------------------------------------------------------------- boss_a, act 1: 132 bpm, 40 bars
A_RIFF = 'Dm Dm Bb C Dm Dm Gm A7b9'
A_RISE = 'Gm9 Bbmaj7 F C/E Gm9 Bbmaj7 A7sus4 A7'
A_GRIND = 'Dm Eb Dm Eb Dm Eb A7b9 A7b9'

RIFF_LEAD = '''D5:.75! F5:.25 E5:.5 D5:.5 A4:1 D5:.5 E5:.5 | F5:1! E5:.5 D5:.5 A4:1.5 .:.5 | D5:.75! F5:.25 G5:.5 F5:.5 D5:1 Bb4:1 | E5:1 G5:.5 E5:.5 C5:1.5 .:.5 |
 D5:.75! F5:.25 E5:.5 D5:.5 A5:1 F5:.5 E5:.5 | D5:1! F5:.5 A5:.5 D6:1.5 .:.5 | Bb5:1! A5:.5 G5:.5 D5:1 G5:1 | C#5:1 E5:1 G5:.5 Bb5:.5 A5:1'''
RISE_MOTIF = '''D4:1! A4:.5 G4:.5 D5:1! Bb4:3 .:1 A4:1 | F4:1! C5:.5 Bb4:.5 F5:1! E5:3 .:1 C5:1 |
 G4:1! D5:.5 C5:.5 G5:1! F5:3 D5:1 F5:1 | E5:2 D5:1 E5:1 | C#5:2 E5:1 A5:1'''


def boss_a():
    s = Song('boss_a', 132, 40, seed=71, room='arena', wow=(3, 1), warmth=1.6, delay_beats=(0.75, 1.0), hiss=-70, fight=True)
    r1, r2 = s.changes(0, A_RIFF), s.changes(8, A_RIFF)
    rise, grind, back = s.changes(16, A_RISE), s.changes(24, A_GRIND), s.changes(32, A_RIFF)
    s.track('kick', -21.5, rev=0.04, human=1)
    s.track('snare', -23, rev=0.2, human=2)
    s.track('hats', -30, pan=0.3, rev=0.06, human=2)
    s.track('press', -28, pan=-0.35, rev=0.3)
    s.track('engine', -20.5, duck=6, rev=0.02, drive=1.6, human=1)
    s.track('guitarish', -24, duck=2.5, rev=0.12, drive=2.0, high_cut=5500)
    s.track('lead', -22, pan=0.08, rev=0.25, dly=0.2)
    s.track('horns', -23.5, pan=-0.12, duck=2, rev=0.3)
    s.track('strings', -26, duck=2, rev=0.35)
    s.track('chatter', -29, pan=0.4, duck=2, rev=0.15, dly=0.15)
    s.drums('kick', 'kick_hard', 0, 'X...X...X...X...', bars=16, vel=0.92)
    s.drums('kick', 'kick_hard', 16, 'X.....x...X.....', bars=8, vel=0.92)
    s.drums('kick', 'kick_hard', 24, 'X..X..X...X.X...', bars=8, vel=0.92)
    s.drums('kick', 'kick_hard', 32, 'X...X...X...X.x.', bars=8, vel=0.95)
    s.drums('snare', 'snare_sheet', 0, '....X.......X...' * 3 + '....X.......X.oo', bars=24, vel=0.88)
    s.drums('snare', 'snare_sheet', 24, '........X.......' * 3 + '........X...xxXX', bars=8, vel=0.9)
    s.drums('snare', 'snare_fat', 32, '....X.......X..o', bars=8, vel=0.9)
    s.drums('hats', 'hat_noise', 0, '..X.xoX.xoX.x.Xo', bars=16, vel=0.65)
    s.drums('hats', 'typewriter', 24, 'xxxxxxxxxxxxxxrx', bars=8, vel=0.8)
    s.drums('hats', 'hat_noise', 32, 'xoXoxoXoxoXoxoXo', bars=8, vel=0.68)
    s.drums('press', 'barrel', 0, 'x...............', bars=40, vel=0.8, every=2)
    s.drums('press', 'clank', 0, '......x.......x.', bars=40, vel=0.7)
    for bar in (0, 8, 16, 24, 32):
        s.once('press', 'crash_junk', bar, 0, 1.0)
    s.bass('engine', 'acid_bass', 0, r1, '1111811111118151', step=0.25, lo=26, vel=0.72, cut=700, q=2, gate=0.7)
    s.bass('engine', 'acid_bass', 8, r2, '1181181111818151', step=0.25, lo=26, vel=0.78, cut=1000, q=2.4, gate=0.7)
    s.bass('engine', 'acid_bass', 16, rise, '1.111.811.111.5a', step=0.25, lo=26, vel=0.74, cut=900, q=2, gate=0.75)
    s.bass('engine', 'acid_bass', 24, grind, 'R--R--R---R-1-a-', step=0.25, lo=26, vel=0.8, cut=1300, q=2.8, gate=0.9)
    s.bass('engine', 'acid_bass', 32, back, '1181181111818151', step=0.25, lo=26, vel=0.82, cut=1300, q=2.6, gate=0.7)
    chug = [(0, 0.2, 1.0), (0.75, 0.2, 0.8), (1.5, 0.4, 1.0), (2.5, 0.2, 0.8), (3.25, 0.2, 0.7), (3.5, 0.4, 0.9)]
    for bar, ch in ((0, r1), (8, r2), (32, back)):
        s.comp('guitarish', 'lead_saw', bar, ch, chug, vel=0.65, lo=45, hi=60, voices=2)
    s.comp('guitarish', 'lead_saw', 24, grind, [(0, 0.6, 1), (0.75, 0.6, 1), (1.5, 0.9, 1), (2.5, 0.4, .9), (3, 0.9, 1)], vel=0.7, lo=45, hi=60, voices=2)
    s.line('lead', 'lead_saw', 8, RIFF_LEAD, vel=0.72)
    s.line('horns', 'fm_brass', 16, RISE_MOTIF, vel=0.78, up=0)
    s.line('lead', 'lead_saw', 32, RIFF_LEAD, vel=0.75)
    s.line('horns', 'fm_brass', 32, RIFF_LEAD, vel=0.6, up=-12)
    s.comp('strings', 'bowed', 16, rise, [(0, 3.8, 1.0)], vel=0.7, lo=57, hi=78, attack=0.08)
    s.comp('strings', 'choir', 24, grind, [(0, 3.8, 1.0)], vel=0.6, lo=55, hi=74, voices=3)
    s.comp('strings', 'bowed', 32, back, [(0, 3.8, 1.0)], vel=0.6, lo=60, hi=80, voices=3, attack=0.05)
    s.arp('chatter', 'chip', 16, rise, '0A1B2A1B', vel=0.55, lo=62, hi=80, gate=0.7)
    return s


# ---------------------------------------------------------------- boss_b, act 2: 7/8, 148 bpm, 48 bars
B_LOOP = 'Bm9 Bm9 Gmaj7 Gmaj7 Em9 Em9 F#7sus4 F#7'
B_LIFT = 'Gmaj7 Gmaj7 A6 A6 Bm9 Bm9 F#m7 F#m7'
B_HOLD = 'Em9 Em9 Em9 Em9 Cmaj7#11 Cmaj7#11 F#7b9 F#7b9'

B_TUNE = '''F#5:1! E5:.5 D5:1 C#5:1 | B4:2.5 .:1 | D5:1! C#5:.5 B4:1 F#5:1 | G5:2.5 .:1 |
 E5:1! F#5:.5 G5:1 B5:1 | A5:1.5 G5:1 F#5:1 | E5:1 F#5:.5 B5:2 | A#5:1.5 F#5:1 .:1'''
B_MOTIF = '''D5:1! A5:.5 G5:.5 D6:1.5! | B5:2.5 A5:1 | E5:1! B5:.5 A5:.5 E6:1.5! | C#6:2.5 B5:1 |
 F#5:1! C#6:.5 B5:.5 F#6:1.5! | D6:2.5 C#6:1 | A5:1.5 C#6:1 E6:1 | C#6:2.5 .:1'''


def boss_b():
    s = Song('boss_b', 148, 48, beats=3.5, seed=83, room='arena', wow=(4, 1.2), warmth=1.4, delay_beats=(0.5, 1.0), hiss=-70, fight=True)
    c = [s.changes(b, x) for b, x in ((0, B_LOOP), (8, B_LOOP), (16, B_LIFT), (24, B_HOLD), (32, B_LIFT), (40, B_LOOP))]
    s.track('kick', -21.5, rev=0.04, human=1.5)
    s.track('snare', -23, rev=0.18, human=2)
    s.track('hats', -30, pan=0.25, rev=0.06, human=2)
    s.track('shards', -29, pan=-0.35, rev=0.4)
    s.track('engine', -20.5, duck=5.5, rev=0.02, drive=1.2, human=1)
    s.track('shiver', -23.5, pan=-0.2, duck=2.5, rev=0.25)
    s.track('glass', -26, pan=0.3, rev=0.35, dly=0.2)
    s.track('lead', -21.5, rev=0.3, dly=0.2)
    s.track('ooh', -25, duck=2, rev=0.4)
    s.track('low', -24, duck=3, rev=0.2)
    grooves = ((0, 16, 'X.....x..x....', '....X.....X..o'), (16, 8, 'X...x.x...x...', '....X.......X.'),
               (24, 8, 'X.............', '..........X...'), (32, 16, 'X..x..x.X..x..', '....X..o..X.oo'))
    for bar, bars, kick, snare in grooves:
        s.drums('kick', 'kick_hard', bar, kick, bars=bars, vel=0.9)
        s.drums('snare', 'snare_relay', bar, snare, bars=bars, vel=0.9)
        s.once('shards', 'crash_glass', bar, 0, 1.0)
    s.drums('hats', 'hat_noise', 0, 'x.xox.xox.x.xo', bars=24, vel=0.62)
    s.drums('hats', 'ride_glass', 24, 'x...x...x.x...', bars=8, vel=0.7)
    s.drums('hats', 'hat_noise', 32, 'xoxoxoxoxoxoXo', bars=16, vel=0.65)
    s.drums('snare', 'tom', 31, 'x.x.x.xxxxXXXX', bars=1, vel=0.9)
    s.drums('snare', 'tom_hi', 15, '......xxx.xxXX', bars=1, vel=0.85)
    s.drums('shards', 'steam', 0, 'x.............', bars=48, every=4, vel=0.9)
    for i, pat in enumerate(('1.11.118.11.5.', '1.18.11811.15a', '1.1.8.1.1.8.5a', '1-----1---8---', '1.1181.1.8115a', '1.18.11811.15a')):
        s.bass('engine', 'acid_bass', i * 8, c[i], pat, step=0.25, lo=28, vel=0.7 + 0.03 * (i % 3), cut=800 + 100 * i, q=2, gate=0.8)
    s.arp('shiver', 'bowed', 0, c[0], '0213A2.0213A21', vel=0.7, lo=59, hi=78, attack=0.008, gate=0.7)
    s.arp('shiver', 'bowed', 8, c[1], '0213A2.0213A21', vel=0.7, lo=59, hi=78, attack=0.008, gate=0.7)
    s.arp('shiver', 'bowed', 32, c[4], 'A2A1A0A3A2A1A0', vel=0.72, lo=59, hi=78, attack=0.008, gate=0.7)
    s.arp('shiver', 'bowed', 40, c[5], '0213A2.0213A21', vel=0.74, lo=59, hi=78, attack=0.008, gate=0.7)
    s.arp('glass', 'dx_glass', 24, c[3], '0..2..1..A3...', vel=0.6, lo=66, hi=86, tail=1.2)
    s.arp('glass', 'chip', 16, c[2], '0A1B2A1B0A1B2A', vel=0.5, lo=62, hi=80, gate=0.7)
    s.line('lead', 'lead_saw', 8, B_TUNE, vel=0.72)
    s.line('lead', 'theremin', 24, '''G5:3.5 | F#5:3.5 | E5:3.5 | B5:3.5 | G5:3.5 | F#5:3.5 | E5:3.5 | C#5:3.5''', vel=0.6)
    s.line('lead', 'fm_brass', 16, B_MOTIF, vel=0.7, up=-12)
    s.line('lead', 'fm_brass', 32, B_MOTIF, vel=0.78, up=-12)
    s.line('lead', 'lead_saw', 40, B_TUNE, vel=0.75)
    s.comp('ooh', 'choir', 16, c[2] + c[3] + c[4], [(0, 3.4, 1.0)], vel=0.7, lo=57, hi=76, voices=4, attack=0.12)
    s.comp('low', 'fm_brass', 0, c[0] + c[1], [(0, 0.8, 1.0), (1.5, 0.4, 0.8), (2.5, 0.4, 0.9)], vel=0.62, lo=47, hi=63, voices=3)
    s.comp('low', 'fm_brass', 40, c[5], [(0, 0.8, 1.0), (1.5, 0.4, 0.8), (2.5, 0.4, 0.9)], vel=0.66, lo=47, hi=63, voices=3)
    return s


# ---------------------------------------------------------------- final boss: 150 bpm, 52 bars
F_RIFF = 'Cm Cm Abmaj7 Abmaj7 Fm9 Fm9 G7sus4 G7b9'
F_BATTLE = 'Cm Ab Eb Bb Fm Cm/Eb Dbmaj7 G7'
F_ASK = 'Abmaj7 Abmaj7 Fm9 Fm9'
F_LIFT = 'Ebm Cb Gb Db Abm Ebm/Gb Emaj7 Bb7'.replace('Cb', 'B')
F_TURN = 'Fm9 Abmaj7 G7sus4 G7b9'

F_LEAD = '''C5:1! G5:.5 F5:.5 C6:1! Ab5:1 | Ab5:1.5 G5:.5 Eb5:2 | Eb5:1! Bb5:.5 Ab5:.5 Eb6:1! C6:1 | D6:1.5 C6:.5 Bb5:2 |
 F5:1! C6:.5 Bb5:.5 F6:1! C6:1 | Eb6:1.5 D6:.5 C6:2 | F5:1 Ab5:1 C6:1 Db6:1 | D6:2 B5:1 G5:1'''


def final_boss():
    s = Song('final_boss', 150, 48, seed=97, room='cathedral', wow=(3, 1), warmth=1.5, delay_beats=(0.75, 1.0), hiss=-70, fight=True)
    r1, r2 = s.changes(0, F_RIFF), s.changes(8, F_RIFF)
    battle, ask = s.changes(16, F_BATTLE), s.changes(24, F_ASK, 2)
    lift, last = s.changes(32, F_LIFT), s.changes(40, F_BATTLE)
    still = ((0, 0), (23.9, 0), (24.1, -30), (31.9, -30), (32, 0), (48, 0))
    s.track('kick', -21.5, rev=0.04, human=1)
    s.track('snare', -23, rev=0.16, human=1.5)
    s.track('hats', -30, pan=0.3, rev=0.05, human=2)
    s.track('metal', -27, pan=-0.3, rev=0.3)
    s.track('engine', -20.5, duck=6, rev=0.02, drive=1.5, human=1)
    s.track('toccata', -23, pan=0.12, duck=2, rev=0.16)
    s.track('verdict', -23.5, duck=2, rev=0.25)
    s.track('lead', -21.5, rev=0.2, dly=0.12)
    s.track('crowd', -25, duck=2, rev=0.3)
    s.track('strings', -25, pan=-0.2, duck=2, rev=0.2)
    s.track('box', -25, rev=0.5, dly=0.3)
    s.track('hum', -30, rev=0.4, auto=tuple((b, -30 - d) for b, d in still))
    for bar, bars, kick, snare in ((0, 8, 'X...X...X...X...', '............X...'), (8, 8, 'X..x..X.X..x..X.', '....X.......X..o'),
                                   (16, 8, 'X..x..X.X..x..X.', '....X..o....X.oo'), (32, 16, 'X.xx..X.X.xx..X.', '....X..o....X.oo')):
        s.drums('kick', 'kick_hard', bar, kick, bars=bars, vel=0.93)
        s.drums('snare', 'snare_fat', bar, snare, bars=bars, vel=0.88)
        s.once('metal', 'crash_junk', bar, 0, 1.0)
    s.once('metal', 'gong', 24, 0, 1.0)
    s.drums('kick', 'pump', 24, 'x..x............', bars=8, vel=0.8)
    s.drums('snare', 'snare_fat', 31, 'o.o.x.x.xxxxXXXX', bars=1, vel=0.85)
    s.drums('snare', 'tom', 15, '........x.xxXxXX', bars=1, vel=0.9)
    s.drums('hats', 'hat_noise', 0, 'x.o.x.o.x.o.x.oo', bars=8, vel=0.6)
    s.drums('hats', 'hat_noise', 8, 'xoXoxoXoxoXoxoXo', bars=16, vel=0.65)
    s.drums('hats', 'hat_noise', 32, 'xoXoxoXoxoXoxoXx', bars=16, vel=0.68)
    s.drums('metal', 'anvil', 0, 'x...............', bars=24, every=2, vel=0.8)
    s.drums('metal', 'anvil', 32, 'x.......x.......', bars=16, vel=0.8)
    for bar, ch, pat, cut in ((0, r1, 'R.11R.11R.11R.5a', 700), (8, r2, '11811181118118a1', 1000), (16, battle, '1181181111818151', 1200),
                              (32, lift, '1181181111818151', 1400), (40, last, '1181181811818158', 1500)):
        s.bass('engine', 'acid_bass', bar, ch, pat, step=0.25, lo=27, vel=0.78, cut=cut, q=2.3, gate=0.75)
    s.arp('toccata', 'organ', 0, r1, '0123A3210123A321', vel=0.6, lo=60, hi=79, gate=0.85)
    s.arp('toccata', 'organ', 8, r2, 'A2A1A0A1A2A3A2A1', vel=0.62, lo=60, hi=79, gate=0.85)
    s.arp('toccata', 'organ', 40, last, 'A2A1A0A1ABACABA2', vel=0.62, lo=60, hi=79, gate=0.85)
    s.comp('verdict', 'fm_brass', 0, r1, [(0, 3.0, 1.0)], vel=0.7, lo=48, hi=65, voices=3)
    s.comp('verdict', 'fm_brass', 8, r2, [(0, 0.4, 1.0), (0.75, 0.4, 0.9), (1.5, 0.8, 1.0), (3, 0.6, 0.9)], vel=0.72, lo=48, hi=65, voices=3)
    s.comp('verdict', 'pipe_organ', 16, battle, [(0, 3.8, 1.0)], vel=0.7, lo=48, hi=68)
    s.comp('verdict', 'pipe_organ', 32, lift + last, [(0, 3.8, 1.0)], vel=0.72, lo=48, hi=70)
    s.line('lead', 'fm_brass', 16, F_LEAD, vel=0.8, up=-12)
    s.line('lead', 'lead_saw', 16, F_LEAD, vel=0.55)
    s.line('lead', 'lead_saw', 32, F_LEAD, vel=0.62, up=3)
    s.line('lead', 'fm_brass', 32, F_LEAD, vel=0.8, up=-9)
    s.line('lead', 'fm_brass', 40, F_LEAD, vel=0.82, up=-12)
    s.comp('crowd', 'choir', 0, r1, [(0, 3.7, 1.0)], vel=0.6, lo=55, hi=74, voices=3, vowel='ooh')
    s.comp('crowd', 'choir', 16, battle, [(0, 1.8, 1.0), (2, 1.7, 0.9)], vel=0.72, lo=57, hi=77, attack=0.06)
    s.comp('crowd', 'choir', 32, lift + last, [(0, 1.8, 1.0), (2, 1.7, 0.9)], vel=0.75, lo=57, hi=78, attack=0.06)
    s.arp('strings', 'bowed', 16, battle, '0123A3210123A321', vel=0.7, lo=59, hi=78, attack=0.006, gate=0.75)
    s.arp('strings', 'bowed', 32, lift, '0123A3210123A321', vel=0.72, lo=59, hi=78, attack=0.006, gate=0.75)
    # Are you still there?
    s.line('box', 'music_box', 24, 'C5:2! G5:1 F5:1 | C6:2! Ab5:2 | .:4 | .:4 | C5:2! G5:1 F5:1 | C6:2! Ab5:2 | .:4 | .:2 Ab5:1? G5:1?', vel=0.75)
    s.comp('hum', 'choir', 24, ask, [(0, 7.6, 1.0)], bars_each=2, vel=0.6, lo=53, hi=70, voices=3, vowel='mmh', attack=1.0)
    return s
