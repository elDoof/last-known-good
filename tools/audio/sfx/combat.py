"""Combat sounds: impacts, defence, statuses, heat, processes, glitches, enemies."""
from sfx.common import *  # noqa: F403
from sfx.common import np


# ---------------------------------------------------------------- impacts
@sfx('hit', 4, 0.06)
def hit_light(v, rng):
    plate = ('metalimp/clink1_0', 'metalimp/clink2', 'breaking/bfh1_metal_hit_03', 'metalwood/metal_hit_01')[v]
    return room(layers((smp(plate, dur=0.2, lo=200), 0, 0.65), (thump((240, 300, 205, 270)[v], (85, 104, 72, 94)[v], 0.014, (0.05, 0.038, 0.062, 0.045)[v], 0.2, 1.5), 0, 0.7), (burst(rng, 0.08, 0.018, 900, 7000), 0, 0.6)), 0.08, 0.3)


@sfx('heavy', 3, 0.05)
def hit_heavy(v, rng):
    slam = ('cc100a/slam_02', 'metalwood/metal_slam_01', 'cc100a/slam_03')[v]
    junk = ('metalwood/metal_falling_02', 'breaking/bfh1_metal_falling_02', 'metalwood/metal_sheet_06')[v]
    return room(layers((thump((260, 320, 225)[v], (42, 50, 37)[v], (0.03, 0.022, 0.038)[v], (0.17, 0.14, 0.2)[v], 0.6, 2.2), 0, 0.9), (smp(slam, dur=0.4), 0, 0.85), (burst(rng, 0.2, 0.05, 300, 6000), 0, 0.7),
                       (smp(junk, dur=0.5, lo=500, fade=0.2), 0.05, 0.28)), 0.14, 0.5)


@sfx('guard', 3, 0.05)
def hit_blocked(v, rng):
    """Damage met by Firewall: a dull shutter, no low end, no reward."""
    sheet = ('metalwood/metal_sheet_01', 'metalwood/metal_sheet_02', 'metalwood/metal_sheet_05')[v]
    return room(layers((smp(sheet, dur=0.25, lo=250, hi=5000), 0, 0.7), (thump(190, 130, 0.01, 0.035, 0.14), 0, 0.5), (bell(62 + v, 0.09, 1.41, 1.0, 0.3), 0, 0.22)), 0.1, 0.3, 4000)


@sfx('hit', 3, 0.05)
def hit_pierce(v, rng):
    """Straight through: thin crack, zip, small thud behind it."""
    return room(layers((smp(('breaking/bfh1_hit_05', 'metalwood/hammer_02', 'metalwood/hammer_03')[v], dur=0.12, lo=700), 0, 0.6),
                       (sweep((3200, 3900, 2600)[v], (380, 300, 460)[v], 0.11, 0.05, 0.6), 0, 0.42), (thump((170, 210, 145)[v], (70, 84, 60)[v], 0.02, 0.06, 0.25, 1.2), (0.035, 0.028, 0.042)[v], 0.7)), 0.12, 0.35)


@sfx('status', 3, 0.06)
def dodge(v, rng):
    """Phase: air where the target was, with a faint after-image."""
    w = whoosh(rng, 0.3, 700, 3800 + 400 * v, 1.6, 0.35)
    ghost = np.concatenate([np.zeros(secs(0.09)), w]) * 0.4
    return widen(layers((w, 0, 1.0), (ghost, 0, 0.8), (sweep(520, 1040, 0.16, 0.06), 0.02, 0.1)), 14, 0.7)


@sfx('guard', 3, 0.04)
def firewall_up(v, rng):
    """Shutters drop into place, one after another, and power on."""
    step = lambda k: smp(('metalwood/metal_close_01', 'cc100b/sfx100v2_door_04', 'mech/lightclunk2')[k], dur=0.16, lo=120)
    t = tvec(secs(0.35))
    field = (np.sin(TAU * 196 * t) + 0.5 * np.sin(TAU * 294 * t)) * np.sin(np.pi * t / 0.35) ** 2
    return room(layers((step((0 + v) % 3), 0, 0.5), (step((1 + v) % 3), 0.06, 0.6), (thump(170, 90, 0.02, 0.06, 0.2), 0.06, 0.6), (field, 0.05, 0.22)), 0.12, 0.35)


@sfx('heavy', 2, 0.03)
def firewall_break(v, rng):
    glass = ('breaking/bfh1_glass_breaking_03', 'breaking/bfh1_glass_breaking_06')[v]
    return room(layers((smp(glass, lo=400, fade=0.2), 0.02, 0.6), (thump((300, 250)[v], (60, 50)[v], 0.03, 0.12, 0.45, 1.6), 0, 0.8), (smp('metalwood/metal_falling_01', dur=0.7, fade=0.3, lo=600), 0.06, 0.25),
                       (sweep(900, 120, 0.4, 0.15), 0.02, 0.3)), 0.18, 0.6)


@sfx('status', 2, 0.02)
def heal(v, rng):
    """Repair: three soft tones climbing out of a capacitor charge."""
    notes = (65, 72, 77) if v == 0 else (65, 70, 77)
    return room(layers((motif(notes, 0.085, lambda m: bell(m, 0.32, 2.0, 0.7)), 0, 0.5), (whoosh(rng, 0.45, 400, 2200, 1.0, 0.6), 0, 0.12)), 0.25, 0.8)


# ---------------------------------------------------------------- statuses
@sfx('status', 2, 0.03)
def status_buff(v, rng):
    return room(layers((beep(70 + 2 * v, 0.07, 'fm', 0.06), 0, 0.5), (beep(77 + 2 * v, 0.16, 'fm', 0.09), 0.065, 0.55), (smp('breaker/switch_on', dur=0.08), 0, 0.3)), 0.18, 0.45)


@sfx('status', 2, 0.03)
def status_debuff(v, rng):
    return room(layers((beep(63 - v, 0.09, 'fm', 0.07), 0, 0.5), (beep(57 - v, 0.22, 'fm', 0.11), 0.075, 0.6), (crush(sweep(240, 110, 0.25, 0.1, shape='saw'), 5, 8000), 0.02, 0.14)), 0.15, 0.4)


@sfx('status', 3, 0.05)
def infection(v, rng):
    """Wet growth: bubbles in a warm tube."""
    pops = [(sweep(rng.uniform(180, 420), rng.uniform(600, 1100), 0.05, 0.02), rng.uniform(0, 0.28), rng.uniform(0.3, 0.8)) for _ in range(9)]
    return room(layers((smp('kscifi/slime_000', pitch=-3 + v), 0, 0.4), (bp(rng.standard_normal(secs(0.35)), 320, 3) * np.hanning(secs(0.35)), 0, 0.35), *pops), 0.15, 0.4, 3500)


@sfx('status', 2, 0.02)
def lag(v, rng):
    """A tone that stutters, slows and drops."""
    s = stutter(beep(74 - 2 * v, 0.06, 'square', bits=5), 0.055, 5, 0.92)
    return layers((tape(s, 1.15, 0.35), 0, 0.5), (smp('clickety/click63'), 0, 0.2))


@sfx('status', 3, 0.05)
def voltage(v, rng):
    t = tvec(secs(0.4))
    arc = bp(rng.standard_normal(len(t)), 2400, 0.8) * (np.sin(TAU * 100 * t + 2 * np.sin(TAU * 13 * t)) > 0.3) * np.exp(-t / 0.13)
    return room(layers((edges(arc, 0.001, 0.05), 0, 0.5), (crackle(rng, 0.4, 90), 0, 0.6), (hum(0.35, 100) * np.exp(-tvec(secs(0.35)) / 0.12), 0, 0.5), (sweep(300, 900, 0.18, 0.08), 0, 0.2)), 0.1, 0.3)


# ---------------------------------------------------------------- heat and power
@sfx('machine', 3, 0.05)
def heat_up(v, rng):
    """Filament and fan pushed harder."""
    n = 0.45
    t = tvec(secs(n))
    coil = np.sin(TAU * np.cumsum((170, 190, 152)[v] + (130, 170, 110)[v] * t / n) / SR) * np.sin(np.pi * t / n) ** 1.5
    sizzle = hp(rng.standard_normal(len(t)), 3500) * (rng.random(len(t)) > 0.6) * np.sin(np.pi * t / n)
    return layers((coil, 0, 0.45), (lp(sizzle, 9000), 0, 0.14), (whoosh(rng, n, 400, 1300 + 200 * v, 1.2, 0.7), 0, 0.5))


@sfx('machine', 2, 0.04)
def heat_vent(v, rng):
    puff = smp(f'steam/steam_hisses_-_Marker_#{(1, 4)[v]}', dur=0.7, lo=700, hi=7500, fade=0.4)
    return room(layers((smp('mech/lightclunk1', dur=0.15), 0, 0.5), (puff, 0.03, 0.7), (sweep(320, 130, 0.5, 0.2), 0.02, 0.22)), 0.12, 0.45)


@sfx('big', 1)
def overheat(v, rng):
    """Alarm chirps, breaker trips, everything vents."""
    alarm = np.concatenate([beep(m, 0.07, 'square', bits=6) for m in (81, 76, 81, 76)])
    return room(layers((alarm, 0, 0.3), (smp('breaker/switch_off', dur=0.2), 0.28, 0.9), (thump(210, 36, 0.05, 0.3, 1.0, 2.0), 0.28, 1.0),
                       (burst(rng, 0.7, 0.2, 200, 5000), 0.28, 0.6), (smp('steam/steam_hisses_-_Marker_#3', dur=1.1, lo=600, hi=7000, fade=0.6), 0.36, 0.5),
                       (crackle(rng, 0.8, 50), 0.3, 0.4)), 0.2, 0.8)


@sfx('big', 1)
def overclock(v, rng):
    """Turbo button, then the clock crystal is dragged upward."""
    n = 0.8
    t = tvec(secs(n))
    rise = saw(70 * (6 ** (t / n)), 0.0) * np.clip(t / 0.2, 0, 1)
    rise = svf(rise, 300 + 5200 * (t / n) ** 2, 1.6, 0) * np.where(t > n - 0.03, (n - t) / 0.03, 1)
    return room(layers((smp('kui/switch33', dur=0.3), 0, 0.7), (rise, 0.05, 0.42), (thump(120, 55, 0.05, 0.25, 0.7, 1.6), 0.83, 0.9),
                       (bell(77, 0.3, 2.0, 1.2), 0.83, 0.28), (bell(84, 0.4, 2.0, 1.2), 0.83, 0.22), (crackle(rng, 0.5, 60), 0.5, 0.25)), 0.16, 0.6)


@sfx('status', 2, 0.03)
def cpu_gain(v, rng):
    return room(layers((beep(77 + v * 2, 0.05, 'square', 0.05, 7), 0, 0.3), (beep(84 + v * 2, 0.16, 'square', 0.07, 7), 0.05, 0.32), (sweep(180, 420, 0.12, 0.06), 0, 0.4)), 0.12, 0.35)


# ---------------------------------------------------------------- processes and peripherals
@sfx('machine', 2, 0.03)
def install(v, rng):
    """Board pushed into a slot, latch closes, a drive acknowledges."""
    return room(layers((smp('plug/Plug-in', dur=0.3), 0, 0.7), (smp(('metalint/metal_button_press1', 'metalint/metal_button_press2')[v], dur=0.2), 0.12, 0.6),
                       (thump((190, 160)[v], (75, 88)[v], 0.02, 0.07, 0.25), 0.12 + 0.015 * v, 0.7), (smp('amiga/floppy_access4', dur=0.35), 0.28, 0.35), (beep(72, 0.06, 'fm', 0.05), 0.42, 0.2)), 0.1, 0.35)


@sfx('machine', 4, 0.05)
def task_fire(v, rng):
    """A process doing its job: relay, solenoid, tiny confirmation."""
    return room(layers((smp(f'kui/switch{(7, 26, 27, 28)[v]}', dur=0.1), 0, 0.6), (thump(260, 140, 0.01, 0.03, 0.1), 0, 0.5), (beep((74, 76, 79, 81)[v], 0.07, 'fm', 0.04), 0.03, 0.28)), 0.08, 0.3)


@sfx('machine', 2, 0.03)
def task_end(v, rng):
    s = beep(69 - 2 * v, 0.3, 'fm', 0.2)
    return room(layers((tape(s, 1.0, 0.3), 0, 0.45), (smp('plug/Plug-out', dur=0.3), 0.08, 0.6), (smp('lightsw/light_switch_turn_off', dur=0.1), 0.2, 0.4)), 0.1, 0.35)


@sfx('machine', 2, 0.04)
def charge(v, rng):
    """One charge spent: a ratchet tooth."""
    return layers((smp(('mech/squeakyclick1', 'clickety/click73')[v], dur=0.16), 0, 0.7), (sweep(500, 760, 0.09, 0.04), 0.02, 0.22), (thump(220, 130, 0.01, 0.03, 0.1), 0, 0.4))


# ---------------------------------------------------------------- corruption
@sfx('status', 2, 0.03)
def glitch_good(v, rng):
    """Bad printing that comes out better than the original."""
    seq = (65, 72, 70, 77) if v == 0 else (67, 74, 72, 79)
    hits = np.concatenate([beep(m, 0.045, 'square', bits=4) for m in seq])
    return room(layers((hits, 0, 0.4), (modem(rng, 0.12, (1100, 1900, 2600), 90), 0, 0.18), (bell(77 + 2 * v, 0.35, 3.0, 1.5), 0.17, 0.35)), 0.2, 0.6)


@sfx('status', 2, 0.03)
def glitch_bad(v, rng):
    chunk = stutter(modem(rng, 0.05, (300, 640, 990), 80, 4), 0.045, 4, 0.95)
    return room(layers((chunk, 0, 0.45), (crush(sweep(700, 60, 0.4, 0.16, shape='saw'), 4, 7000), 0.12, 0.35), (smp('buzz/buzz', dur=0.25), 0.1, 0.35), (thump(140, 45, 0.03, 0.1, 0.35), 0.18, 0.7)), 0.1, 0.35)


@sfx('status', 2, 0.03)
def corrupt(v, rng):
    """Print head misregisters: dot-matrix scrape sliding out of tune."""
    dots = np.concatenate([smp('typewriter/typewriter7', dur=0.03, lo=800) * (0.5 + 0.5 * (k % 3 == 0)) for k in range(11)])
    ink = layers((beep(61 - v, 0.5, 'fm', 0.25), 0, 0.5), (beep(61.7 - v, 0.5, 'fm', 0.25), 0, 0.5), (beep(67.4 - v, 0.5, 'fm', 0.2), 0, 0.3))
    return room(layers((tape(dots, 1.2, 0.6), 0, 0.5), (crush(ink, 5, 9000), 0.03, 0.35)), 0.2, 0.6)


# ---------------------------------------------------------------- enemies
@sfx('heavy', 3, 0.05)
def enemy_death(v, rng):
    """It powers down, then falls apart."""
    fall = ('breaking/bfh1_metal_falling_01', 'metalwood/metal_falling_01', 'breaking/bfh1_falling_05')[v]
    down = tape(layers((beep(64 - 2 * v, 0.6, 'fm'), 0, 0.5), (hum(0.6, 120), 0, 0.5)), 1.0, 0.15)
    return room(layers((down, 0, 0.45), (thump(220, 45, 0.04, 0.14, 0.5, 1.8), 0.02, 0.85), (smp(fall, dur=1.1, fade=0.3, lo=150), 0.12, 0.55), (crackle(rng, 0.5, 40), 0.05, 0.4)), 0.16, 0.55)


@sfx('big', 1)
def boss_death(v, rng):
    """Three failures, a long spin-down, wreckage, then the room."""
    down = tape(smp('poweroff/MachinePowerOff_0', pitch=-4), 1.0, 0.5)
    parts = [(thump(230, 38, 0.05, 0.24, 0.9, 2.2), at, g) for at, g in ((0, 0.8), (0.32, 0.7), (0.9, 1.0))]
    return room(layers(*parts, (smp('kscifi/explosionCrunch_002', fade=0.4), 0.9, 0.55), (down, 0.35, 0.5), (smp('metalwood/metal_falling_01', fade=0.4), 1.05, 0.45),
                       (smp('breaking/bfh1_metal_falling_01', pitch=-5, fade=0.4), 1.5, 0.4), (sweep(400, 28, 2.4, 0.9), 0.9, 0.45), (crackle(rng, 1.8, 30), 0.4, 0.35)), 0.28, 1.6)


@sfx('big', 1)
def boss_intro(v, rng):
    """The startup motif in the minor, very low, as the lights come up one bank at a time."""
    horn = lambda m: layers((bell(m, 0.9, 1.0, 2.6, 1.6), 0, 0.5), (bell(m - 12, 1.1, 1.0, 1.8, 1.8), 0, 0.6), (bell(m + 0.12, 0.8, 2.0, 1.5, 1.4), 0, 0.25))
    tune = motif((38, 45, 43, 50, 46), (0, 0.42, 0.63, 0.84, 1.26), horn, (1, .8, .8, 1, 1.1))
    banks = [(smp('breaker/switch_on', dur=0.3, pitch=-3), at, 0.45) for at in (0, 0.42, 0.84, 1.26)]
    return room(layers((tune, 0, 0.55), *banks, (thump(110, 32, 0.07, 0.45, 1.6, 1.6), 1.26, 0.9), (hum(2.6, 55) * np.linspace(0, 1, secs(2.6)) ** 2 * np.linspace(1, 0, secs(2.6)) ** 0.5, 0, 0.35)), 0.3, 1.8)


@sfx('big', 1)
def phase_change(v, rng):
    rev = smp('metalwood/metal_falling_01', rev=True, dur=0.9, lo=300)
    return room(layers((rev, 0, 0.35), (sweep(60, 420, 0.8, None, 2.0, 'saw') * np.linspace(0, 1, secs(0.8)) ** 2, 0, 0.3), (thump(260, 36, 0.05, 0.32, 1.1, 2.2), 0.82, 1.0),
                       (smp('metalimp/bong1', pitch=-7, fade=0.5), 0.82, 0.5), (burst(rng, 0.5, 0.14, 300, 6000), 0.82, 0.5)), 0.24, 1.2)


@sfx('machine', 3, 0.06)
def enemy_move(v, rng):
    """Servo turn and a footfall."""
    n = 0.24
    t = tvec(secs(n))
    f = (210 + 40 * v) * (1 + 0.5 * np.sin(np.pi * t / n))
    servo = lp(saw(f, 0.0), 1700) * np.sin(np.pi * t / n)
    return room(layers((servo, 0, 0.35), (smp(('mech/lightclunk2', 'cc100b/sfx100v2_footstep_wood_04', 'mech/lightclunk1')[v], dur=0.2), 0.14, 0.6), (thump(150, 70, 0.02, 0.05, 0.2), 0.16, 0.6)), 0.1, 0.35)


@sfx('machine', 2, 0.03)
def enemy_charge(v, rng):
    """Winding up. You have been warned."""
    n = 0.75
    t = tvec(secs(n))
    f = (90 + 20 * v) * 3.2 ** (t / n)
    y = lp(saw(f, 0.0) + saw(f * 1.01, 0.3), 1500) * (0.25 + 0.75 * t / n) * (0.75 + 0.25 * np.sin(TAU * np.cumsum(6 + 16 * t / n) / SR))
    return room(layers((edges(y, 0.02, 0.05), 0, 0.4), (crackle(rng, n, 40), 0, 0.25), (smp('breaker/switch_on', dur=0.12), 0.7, 0.5)), 0.12, 0.4)


@sfx('machine', 2, 0.04)
def spawn(v, rng):
    pop = smp(('cc100a/plop_01', 'cc100a/plop_02')[v], dur=0.2)
    return room(layers((stutter(modem(rng, 0.05, (700, 1400), 70), 0.04, 3, 1.1), 0, 0.22), (pop, 0.12, 0.6), (sweep(160, 520, 0.14, 0.07), 0.11, 0.5), (smp('kui/switch28', dur=0.1), 0.13, 0.4)), 0.14, 0.4)
