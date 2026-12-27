"""Quiet rooms and bookends: menu, shop, event, victory, defeat, ending."""
from dsp import SR
from song import Song, tail_fade

# ---------------------------------------------------------------- menu: 80 bpm, F major
M_A = 'Bbmaj9 Bbmaj9 Fmaj9 Dm9 Gm9 Gm9 C9sus4 C9'
M_B = 'Bbmaj9 Am7 Dm9 Dm9 Gm9 Bbm6 Fmaj9 Fmaj9'
M_C = 'Dm9 Dbmaj7#11 Fmaj9/C G7 Gm9 Bbm6 C9sus4 C9sus4'

M_MOTIF = '''F4:1! C5:.5 Bb4:.5 F5:1! D5:3 .:2 | .:4 | .:2 A4:1? C5:1? | G4:1! D5:.5 C5:.5 G5:1! F5:3 .:2 | .:4 | .:2 E5:1? D5:1?'''
M_SONG = '''D5:1.5! F5:.5 A5:1 F5:1 | E5:1.5 G5:.5 C5:2 | F5:1.5! E5:.5 D5:1 A4:1 | C5:3 .:1 | Bb4:1.5! D5:.5 F5:1 A5:1 | G5:1.5 F5:.5 Db5:2 | C5:3 A4:1 | F4:2.5 .:1.5'''
M_DEEP = '''A5:2? E5:2? | F5:2? Ab5:2? | G5:2? C5:2? | B4:3? .:1 | F4:1! C5:.5 Bb4:.5 F5:1! D5:1 | Db5:2 G5:2 | F5:2 D5:1 C5:1 | D5:3 .:1'''


def menu():
    s = Song('menu', 80, 24, swing=0.1, grid=0.5, seed=5, room='plate', wow=(8, 2), warmth=1.2, delay_beats=(0.75, 1.5), hiss=-58)
    a, b, c = s.changes(0, M_A), s.changes(8, M_B), s.changes(16, M_C)
    s.track('pad', -25, rev=0.35, low_cut=120, chorus=0.3)
    s.track('ep', -23, rev=0.28, chorus=0.3, dly=0.08)
    s.track('box', -23, pan=0.2, rev=0.45, dly=0.3)
    s.track('horn', -24.5, pan=-0.15, rev=0.4)
    s.track('bass_soft', -24, rev=0.03, high_cut=1500)
    s.track('kit', -31, rev=0.2, pan=0.1)
    s.track('drive', -35, pan=-0.5, rev=0.4)
    s.track('hum', -46, rev=0)
    s.comp('pad', 'fm_pad', 0, a + b + c, [(0, 4.1, 1.0)], vel=0.5, lo=53, hi=72)
    s.comp('ep', 'ep', 0, a, [(0, 3.5, 1.0)], vel=0.45, lo=55, hi=74, strum=0.05)
    s.comp('ep', 'ep', 8, b, [(0, 1.4, 1.0), (1.5, 1.0, 0.6), (3, 0.9, 0.75)], vel=0.5, lo=53, hi=72, strum=0.02)
    s.comp('ep', 'ep', 16, c, [(0, 1.9, 1.0), (2.5, 1.3, 0.7)], vel=0.46, lo=53, hi=72, strum=0.03)
    s.line('box', 'music_box', 0, M_MOTIF, vel=0.75, up=12)
    s.line('ep', 'ep', 0, M_MOTIF, vel=0.6)
    s.line('box', 'music_box', 16, M_DEEP, vel=0.62)
    s.line('horn', 'fm_brass', 8, M_SONG, vel=0.42, bite=0.6)
    s.bass('bass_soft', 'round_bass', 4, a[4:], '1-------', lo=33, vel=0.55)
    s.bass('bass_soft', 'round_bass', 8, b, '1--15-8a', lo=33, vel=0.62)
    s.bass('bass_soft', 'round_bass', 16, c, '1--1--5-', lo=33, vel=0.6)
    s.drums('kit', 'kick_round', 8, 'x.....x.x.......', bars=16, vel=0.7)
    s.drums('kit', 'rim_key', 8, '....x.......x..o', bars=16, vel=0.7)
    s.drums('kit', 'hat_key', 8, 'x.o.x.o.x.o.x.o.', bars=16, vel=0.5)
    s.drums('drive', 'floppy', 0, '.' * 24 + 'x.......', bars=24, step=0.5, vel=0.7)
    s.add_loop_noise('hum', 7, -4, 50, 1200)
    return s


# ---------------------------------------------------------------- shop: 104 bpm bossa, G major
S_A = 'Gmaj9 Gmaj9 Bm7 E7b9 Am9 D13 Gmaj9 D7#9'
S_B = 'Cmaj9 Cm6 Bm7 E7b9 Am9 A7 D9sus4 D7b9'

VIBES_A = '''.:1 D5:.5 G5:.5 F#5:1.5! D5:.5 | B4:1.5 A4:.5 D5:1.5 .:.5 | .:.5 F#5:.5 A5:.5 F#5:.5 D5:1! B4:1 | G#4:1 B4:.5 D5:.5 F5:1! E5:1 |
 C5:1.5! E5:.5 G5:1 B5:1 | A5:.5 F#5:.5 E5:1 B4:1.5 .:.5 | D5:1 B4:.5 A4:.5 G4:1.5 .:.5 | F#4:.5 A4:.5 C5:.5 F5:.5 E5:1 .:1'''
VIBES_B = '''G4:1! D5:.5 C5:.5 G5:1! E5:1 | Eb5:1.5 C5:.5 A4:1.5 .:.5 | .:.5 D5:.5 F#5:.5 A5:.5 B5:1! A5:1 | G#5:1 F5:.5 D5:.5 B4:1.5 .:.5 |
 C5:.5 E5:.5 G5:.5 B5:.5 A5:1! G5:1 | E5:1 C#5:1 G5:1.5 .:.5 | E5:1.5! D5:.5 C5:1 A4:1 | F#4:.5 A4:.5 Eb5:.5 C5:.5 A4:1 .:1'''


def shop():
    s = Song('shop', 104, 32, swing=0.14, grid=0.5, seed=19, room='office', wow=(6, 2), warmth=1.2, delay_beats=(0.75, 1.5))
    a, b, a2, b2 = s.changes(0, S_A), s.changes(8, S_B), s.changes(16, S_A), s.changes(24, S_B)
    s.track('vibes', -22, pan=0.12, rev=0.3, dly=0.08)
    s.track('comp', -25, pan=-0.2, rev=0.2, chorus=0.2)
    s.track('upright', -23, rev=0.06, high_cut=2500)
    s.track('brush', -32, pan=0.3, rev=0.15, human=6)
    s.track('rim', -31, pan=-0.3, rev=0.2)
    s.track('till', -34, pan=0.5, rev=0.3)
    s.track('reed', -24, pan=-0.1, rev=0.3, dly=0.1)
    bossa = [(0, 0.9, 1.0), (1.5, 0.45, 0.75), (2.5, 1.2, 0.9)]
    s.comp('comp', 'ep', 0, a + b, bossa, vel=0.48, lo=53, hi=71)
    s.comp('comp', 'pluck', 16, a2 + b2, [(0, 0.9, 1.0), (1.5, 0.45, 0.8), (2.5, 0.45, 0.9), (3.5, 0.45, 0.7)], vel=0.6, lo=53, hi=71, damp=0.45, strum=0.015)
    s.bass('upright', 'round_bass', 0, a + b, '1--55--1', lo=31, vel=0.68)
    s.bass('upright', 'round_bass', 16, a2 + b2, '1--55-1a', lo=31, vel=0.7)
    s.line('vibes', 'vibes', 0, VIBES_A, vel=0.66)
    s.line('vibes', 'vibes', 8, VIBES_B, vel=0.68)
    s.line('reed', 'reed', 16, VIBES_A, vel=0.52)
    s.arp('vibes', 'vibes', 16, a2, '..0.1.2.', step=0.5, vel=0.45, lo=64, hi=81, gate=1.4)
    s.line('vibes', 'vibes', 24, VIBES_B, vel=0.66)
    s.line('reed', 'reed', 24, '''E5:4 | Eb5:4 | D5:4 | F5:2 E5:2 | E5:4 | G5:2 E5:2 | E5:2 D5:2 | C5:3 .:1''', vel=0.4)
    s.drums('brush', 'brush', 0, 'x.oxx.ox', step=0.5, bars=32, vel=0.6)
    s.drums('rim', 'rim_key', 0, 'x..x..x...x..x..', step=0.5, bars=32, vel=0.6)
    s.drums('brush', 'kick_round', 0, 'x..xx..x', step=0.5, bars=32, vel=0.35)
    s.once('till', 'ring_bell', 15, 2, 0.9)
    s.once('till', 'ring_bell', 31, 2, 0.9)
    s.drums('till', 'chain', 0, '.' * 30 + 'xx', step=0.5, bars=32, vel=0.6)
    return s


# ---------------------------------------------------------------- event: 66 bpm, unresolved lydian
E_A = 'Dmaj7#11 Dmaj7#11 Bbmaj7#11 Bbmaj7#11 Gm9 Gm9 Ebmaj7#11 A7sus4'
E_B = 'F#m9 F#m9 Dmaj7#11 Dmaj7#11 Bm9 Gmaj7#11 Em9 A7b9 Dmaj9 Dmaj9 Bbmaj7#11 A7sus4'

WIRE = '''.:2 A5:2 | G#5:3 E5:1 | D5:4 | .:2 E5:2 | F5:3 D5:1 | Bb4:4 | .:1 G5:3 | E5:3 .:1'''
BOX_E = '''A4:1! E5:.5 D5:.5 A5:1! F#5:3 .:2 | .:4 | .:1 G#5:1? E5:1? C#5:1? | D5:1! A5:.5 G5:.5 D6:1! B5:3 .:2 | .:2 G5:1? E5:1? | C#5:2 Bb4:2 |
 A5:1? F#5:1? E5:2? | .:4 | D5:1? E5:1? A5:2? | G5:3? .:1'''


def event():
    s = Song('event', 66, 20, seed=29, room='web', wow=(10, 2), warmth=1.0, delay_beats=(1.0, 1.5), hiss=-57)
    a, b = s.changes(0, E_A), s.changes(8, E_B)
    s.track('pad', -23.5, rev=0.4, low_cut=110, chorus=0.3)
    s.track('wire', -23.5, pan=-0.2, rev=0.45, dly=0.25)
    s.track('box', -23.5, pan=0.25, rev=0.5, dly=0.35)
    s.track('sub', -26, rev=0.05)
    s.track('relay', -34, pan=0.45, rev=0.5, dly=0.3)
    s.track('plucks', -28, pan=-0.35, rev=0.4, dly=0.3)
    s.track('air', -44, rev=0)
    s.comp('pad', 'fm_pad', 0, a + b, [(0, 4.2, 1.0)], vel=0.55, lo=52, hi=72, ratio=3.0)
    s.comp('pad', 'choir', 8, b, [(0, 4.0, 1.0)], vel=0.4, lo=54, hi=70, voices=3, vowel='mmh', attack=0.9)
    s.line('wire', 'theremin', 0, WIRE, vel=0.6, start=-1.5, glide=0.16)
    s.line('box', 'music_box', 8, BOX_E, vel=0.72)
    s.bass('sub', 'sub_bass', 0, a + b, '1---', step=1, lo=32, vel=0.6)
    s.arp('plucks', 'pluck', 0, a, '0...2...1.....3.', vel=0.55, lo=57, hi=76, damp=0.5, gate=3)
    s.arp('plucks', 'pluck', 8, b, '0.....2...1.....', vel=0.5, lo=57, hi=76, damp=0.5, gate=3)
    s.drums('relay', 'tick_relay', 0, 'x.......x.o.....' + 'x.........x.....', bars=20, vel=0.7)
    s.drums('relay', 'drip', 0, '.....x..........' + '.............x..', bars=20, vel=0.6)
    s.add_loop_noise('air', 31, -3.5, 80, 1800)
    return s


# ---------------------------------------------------------------- stings and ending
def victory():
    """The motif in brass, landing on the sixth of the home key: won, but not explained."""
    s = Song('victory', 104, 4, seed=8, room='plate', wow=(3, 1), loop=False, tail=2.4, hiss=-62)
    ch = s.changes(0, 'Bbmaj9 C9sus4 Dm9 Fmaj9')
    s.track('horns', -20, rev=0.3)
    s.track('keys', -24, rev=0.3, chorus=0.2)
    s.track('low', -24, rev=0.05)
    s.track('kit', -25, rev=0.2)
    s.track('box', -26, rev=0.4, dly=0.2, pan=0.2)
    s.line('horns', 'fm_brass', 0, 'F4:1! C5:.5 Bb4:.5 F5:1! D5:1 | E5:1 F5:.5 G5:.5 C5:2 | F4,F5:1! E5:.5 D5:.5 A5:2 | C5,F5,A5:4', vel=0.72)
    s.comp('keys', 'ep', 0, ch, [(0, 3.8, 1.0)], vel=0.6, lo=53, hi=72, strum=0.03)
    s.bass('low', 'round_bass', 0, ch, '1-----5-', lo=33, vel=0.7)
    s.arp('box', 'music_box', 2, ch[2:], '0123ABCB', vel=0.55, lo=65, hi=82)
    s.drums('kit', 'kick_round', 0, 'X.....x.x.......', bars=3, vel=0.8)
    s.drums('kit', 'snare_relay', 0, '....x.......x.oo', bars=2, vel=0.7)
    s.once('kit', 'crash_glass', 3, 0, 0.8)
    return s


def defeat():
    """The motif winds down like a drive losing power and stops before its last note."""
    s = Song('defeat', 66, 3, seed=9, room='web', wow=(22, 4), warmth=1.6, loop=False, tail=2.6, hiss=-56)
    ch = s.changes(0, 'Dm9 Bbm6 Dbmaj7#11')
    s.track('ep', -21, rev=0.35, chorus=0.4)
    s.track('pad', -25, rev=0.35)
    s.track('low', -24, rev=0.1)
    s.track('drive', -30, rev=0.4, pan=-0.3)
    s.line('ep', 'ep', 0, 'F4,F5:1! C5:1 Bb4:1 F5:1 | Db5:1.5 C5:.5 G4:2 | F4:1 C5:1 .:2', vel=0.6)
    s.comp('pad', 'fm_pad', 0, ch, [(0, 4.0, 1.0)], vel=0.55, lo=50, hi=69)
    s.bass('low', 'sub_bass', 0, ch, '1---', step=1, lo=32, vel=0.6)
    s.once('drive', 'floppy', 0, 2.0, 0.8)
    s.once('drive', 'floppy', 1, 3.0, 0.7)
    s.once('drive', 'tick_relay', 2, 2.0, 0.9)
    return s


END_1 = 'Fmaj9 Dm9 Bbmaj9 C9sus4 Fmaj9 Am7 Bbmaj9 C9sus4'
END_2 = 'Bbmaj9 C9 F/A Dm9 Gm9 C9sus4 Fmaj9 Fmaj9'
END_3 = 'Bbmaj9 C9 Dm9 Am7 Bbmaj9 C9sus4 F F'
END_4 = 'Bbmaj9 Bbm6 Fmaj9 Fmaj9'

# Question, then for the first time an answer: E F C A F.
QA = '''F4:1! C5:.5 Bb4:.5 F5:1! D5:1 | E5:3 .:1 | E5:1! F5:.5 C5:.5 A4:1 F4:1 | A4:3 .:1 |
 F4:1! C5:.5 Bb4:.5 F5:1! D5:1 | G5:2 E5:1 D5:1 | E5:1! F5:.5 C5:.5 A4:1! F4:1 | F4:3 .:1'''
VERSE = '''.:1 A4:1 C5:1 E5:1 | F5:2 D5:1 A4:1 | D5:2 C5:1 Bb4:1 | G4:3 .:1 | .:1 A4:1 C5:1 G5:1 | E5:2 C5:1 G4:1 | F5:2 D5:1 Bb4:1 | D5:1 C5:2 .:1'''


def ending():
    s = Song('ending', 76, 28, swing=0.06, grid=0.5, seed=77, room='plate', wow=(5, 1.5), warmth=1.1, delay_beats=(0.75, 1.5), hiss=-62)
    v, q, big, out = s.changes(0, END_1), s.changes(8, END_2), s.changes(16, END_3), s.changes(24, END_4)
    s.track('piano', -22.5, rev=0.3)
    s.track('pad', -25, rev=0.35, low_cut=120)
    s.track('strings', -23.5, rev=0.35, auto=((0, -20), (8, -4), (16, 0), (24, -1), (27.9, -20)))
    s.track('tune', -21.5, rev=0.35, dly=0.1)
    s.track('low', -23.5, rev=0.05)
    s.track('kit', -27, rev=0.18)
    s.track('ooh', -25, rev=0.4)
    s.track('box', -26, pan=0.25, rev=0.45, dly=0.25)
    s.comp('piano', 'ep', 0, v, [(0, 1.9, 1.0), (2, 1.9, 0.75)], vel=0.5, lo=53, hi=72, strum=0.03)
    s.arp('piano', 'ep', 8, q, '02132A32', step=0.5, vel=0.5, lo=55, hi=74, gate=1.8)
    s.arp('piano', 'ep', 16, big, '02132A32', step=0.5, vel=0.58, lo=55, hi=74, gate=1.8)
    s.comp('piano', 'ep', 24, out, [(0, 3.8, 1.0)], vel=0.45, lo=53, hi=72, strum=0.06)
    s.line('tune', 'reed', 0, VERSE, vel=0.55)
    s.line('tune', 'vibes', 8, QA, vel=0.7)
    s.line('tune', 'fm_brass', 16, QA, vel=0.62, bite=0.8)
    s.line('box', 'music_box', 16, QA, vel=0.6, up=12)
    s.line('box', 'music_box', 24, 'F4:1! C5:.5 Bb4:.5 F5:1! D5:1 | .:4 | E5:1! F5:.5 C5:.5 A4:1 F4:1 | .:4', vel=0.7, up=12)
    s.comp('strings', 'bowed', 0, v + q + big + out, [(0, 3.95, 1.0)], vel=0.62, lo=57, hi=77, attack=0.2)
    s.comp('ooh', 'choir', 16, big, [(0, 3.9, 1.0)], vel=0.6, lo=57, hi=74, voices=3)
    s.comp('pad', 'fm_pad', 0, v + q + big + out, [(0, 4.1, 1.0)], vel=0.5, lo=50, hi=69)
    s.bass('low', 'round_bass', 4, v[4:], '1-------', lo=31, vel=0.55)
    s.bass('low', 'round_bass', 8, q, '1---5-8a', lo=31, vel=0.65)
    s.bass('low', 'round_bass', 16, big, '1--15-8a', lo=31, vel=0.72)
    s.bass('low', 'round_bass', 24, out, '1-------', lo=31, vel=0.55)
    s.drums('kit', 'kick_round', 8, 'x.....x.x.......', bars=8, vel=0.7)
    s.drums('kit', 'kick_round', 16, 'X.....x.X.....x.', bars=8, vel=0.8)
    s.drums('kit', 'rim_key', 8, '....x.......x...', bars=8, vel=0.8)
    s.drums('kit', 'snare_relay', 16, '....x.......x..o', bars=8, vel=0.7)
    s.drums('kit', 'hat_key', 8, 'x.o.x.o.x.o.x.oo', bars=16, vel=0.45)
    s.once('kit', 'crash_glass', 16, 0, 0.8)
    return s


def finish_sting(x, length):
    """Fade a non-looping cue to true silence."""
    return tail_fade(x, length - 1.6, min(length, len(x) / SR))
