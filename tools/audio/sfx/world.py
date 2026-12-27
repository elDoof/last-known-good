"""Map, rewards, vendors, rest, turns and endings of fights.

Pitched cues are fragments of the startup motif (F C Bb F D). Small events get two notes,
large ones get all five.
"""
from sfx.common import *  # noqa: F403
from sfx.common import np

F4 = 65


@sfx('ui', 2, 0.03)
def map_select(v, rng):
    return room(layers((smp(('metalint/metal_button_press1', 'kui/switch24')[v], dur=0.2), 0, 0.7), (beep(F4 + 7, 0.09, 'fm', 0.05), 0.02, 0.3)), 0.12, 0.4)


@sfx('machine', 2, 0.03)
def map_travel(v, rng):
    """Tape transport: play engages, reels run, stop."""
    n = 0.7
    t = tvec(secs(n))
    reel = bp(rng.standard_normal(len(t)), 900 + 500 * np.sin(np.pi * t / n), 2.5) * np.sin(np.pi * t / n) * (0.75 + 0.25 * np.sin(TAU * 11 * t))
    motor = np.sin(TAU * np.cumsum(110 + 60 * np.sin(np.pi * t / n)) / SR) * np.sin(np.pi * t / n)
    return room(layers((smp('taperec/tape_recorder_closing', dur=0.2), 0, 0.8), (reel, 0.08, 0.6), (motor, 0.08, 0.3), (smp(('kui/switch21', 'kui/switch25')[v], dur=0.15), 0.74, 0.6)), 0.12, 0.4)


@sfx('stinger', 1)
def reward(v, rng):
    tune = motif((F4, F4 + 7, F4 + 12), 0.09, lambda m: layers((bell(m, 0.5, 2.0, 1.1), 0, 0.6), (bell(m + 12, 0.25, 3.0, 0.8), 0, 0.2)))
    return room(layers((smp('cc100a/microwave_door_open', dur=0.3), 0, 0.5), (tune, 0.1, 0.5)), 0.25, 0.9)


@sfx('notify', 3, 0.04)
def scrap(v, rng):
    """Loose screws into a tin."""
    return layers((smp(f'kcasino/chips-handle-{(1, 4, 6)[v]}', dur=0.35, lo=400), 0, 0.6), (smp(f'metalwood/keys_0{(1, 2, 4)[v]}', dur=0.3, lo=600), 0.05, 0.4), (bell(88 + v, 0.08, 2.7, 1.0, 0.3), 0.06, 0.16))


@sfx('stinger', 1)
def hardware_get(v, rng):
    """Seated in the socket, then the motif without its last note."""
    tune = motif((F4 - 12, F4 - 5, F4 - 7, F4), (0, 0.13, 0.2, 0.27), lambda m: layers((bell(m, 0.7, 1.0, 1.8), 0, 0.5), (bell(m + 12, 0.6, 2.0, 1.2), 0, 0.35)))
    return room(layers((smp('mech/mechanical1', dur=0.5), 0, 0.55), (thump(200, 70, 0.02, 0.09, 0.3), 0.1, 0.7), (tune, 0.28, 0.5), (smp('fan/sfx_zonec_largefanloop', start=2, dur=1.0, fade=0.6, lo=100, hi=3000), 0.3, 0.12)), 0.25, 1.0)


@sfx('machine', 1, 0.02)
def disk_use(v, rng):
    return room(layers((smp('amiga/floppy_insert', dur=0.3), 0, 0.8), (smp('amiga/floppy_access6', dur=0.7), 0.16, 0.55), (motif((77, 84), 0.07, lambda m: beep(m, 0.09, 'square', 0.06, 6)), 0.75, 0.22)), 0.1, 0.35)


@sfx('notify', 1)
def shop_buy(v, rng):
    """Till, coins, stamp on the receipt."""
    return room(layers((smp('cc100a/bell_01', dur=0.6, fade=0.4, hi=9000), 0.06, 0.35), (smp('kcasino/chips-stack-3', dur=0.3), 0, 0.5), (smp('kcasino/chips-handle-5', dur=0.5), 0.12, 0.35),
                       (smp('typewriter/typewriter8', dur=0.3), 0.36, 0.5), (thump(200, 100, 0.01, 0.04, 0.15), 0.4, 0.6)), 0.12, 0.4)


@sfx('notify', 1)
def rest_repair(v, rng):
    """Ratchet, solder hiss, and the machine is happier."""
    ratchet = np.concatenate([smp('mech/squeakyclick2', dur=0.075) * g for g in (.6, .7, .8, .9, 1)])
    solder = hp(rng.standard_normal(secs(0.5)), 2500) * np.hanning(secs(0.5)) * 0.25
    return room(layers((ratchet, 0, 0.6), (lp(solder, 8000), 0.36, 0.5), (motif((F4, F4 + 5, F4 + 12), 0.12, lambda m: bell(m, 0.55, 2.0, 0.7)), 0.62, 0.4)), 0.22, 0.8)


@sfx('notify', 1)
def rest_patch(v, rng):
    """Dot-matrix prints the patch notes; accepted."""
    line = np.concatenate([smp('typewriter/typewriter7', dur=0.026, lo=700) * (0.6 + 0.4 * rng.random()) for _ in range(16)])
    return room(layers((line, 0, 0.55), (smp('typewriter/typewriter5', dur=0.35), 0.42, 0.45), (beep(F4 + 7, 0.09, 'fm', 0.07), 0.74, 0.35), (beep(F4 + 12, 0.25, 'fm', 0.15), 0.83, 0.4)), 0.15, 0.5)


@sfx('notify', 1)
def event_open(v, rng):
    """Unknown host: a distant handshake through a wall."""
    call = lp(np.concatenate([modem(rng, 0.22, (980, 1180), 30), modem(rng, 0.3, (1650, 1850, 2100), 45)]), 1800)
    return room(layers((call, 0.05, 0.16), (bell(62, 1.1, 1.414, 1.6), 0, 0.45), (bell(68, 1.2, 1.414, 1.2), 0.18, 0.35), (smp('cc100a/door_01', dur=1.2, fade=0.5, hi=2500), 0, 0.22)), 0.4, 1.8, 4500)


@sfx('notify', 1)
def lore_found(v, rng):
    """A file nobody has opened since the day itself: seek, page, and the motif as a question."""
    box = lambda m: bell(m, 0.6, 6.27, 0.35)
    return room(layers((smp('amiga/floppy_access4', dur=0.4), 0, 0.35), (smp('cc100a/paper_02', dur=0.5), 0.3, 0.45),
                       (motif((77, 84, 82, 89, 86), (0, 0.24, 0.36, 0.48, 0.74), box), 0.5, 0.4)), 0.4, 1.8)


@sfx('stinger', 1)
def achievement(v, rng):
    brass = lambda m: layers((bell(m, 0.55, 1.0, 2.2), 0, 0.5), (bell(m + 0.08, 0.5, 2.0, 1.4), 0, 0.3), (bell(m + 12, 0.4, 2.0, 0.8), 0, 0.2))
    return room(layers((motif((F4, F4 + 7, F4 + 5, F4 + 12, F4 + 9), (0, 0.16, 0.24, 0.32, 0.5), brass, (1, .85, .85, 1, 1.1)), 0, 0.5), (bell(F4, 0.9, 1.0, 1.6), 0.5, 0.3),
                       (smp('cc100a/bell_02'), 0.5, 0.2)), 0.25, 1.1)


# ---------------------------------------------------------------- turns and outcomes
@sfx('notify', 1, 0.01)
def turn_start(v, rng):
    return room(layers((smp('breaker/switch_on', dur=0.15), 0, 0.6), (beep(F4, 0.09, 'fm', 0.07), 0.03, 0.35), (beep(F4 + 7, 0.2, 'fm', 0.12), 0.11, 0.4)), 0.15, 0.5)


@sfx('notify', 1, 0.01)
def turn_end(v, rng):
    return room(layers((smp('breaker/switch_off', dur=0.15), 0, 0.6), (beep(F4 + 5, 0.09, 'fm', 0.07), 0.03, 0.3), (beep(F4 - 2, 0.18, 'fm', 0.12), 0.11, 0.38)), 0.15, 0.5)


@sfx('stinger', 1)
def win(v, rng):
    """Fight over: the full motif, quick, with relays closing under it."""
    key = lambda m: layers((bell(m, 0.6, 2.0, 1.4), 0, 0.5), (bell(m - 12, 0.7, 1.0, 1.6), 0, 0.45), (beep(m, 0.12, 'square', 0.08, 7), 0, 0.1))
    ticks = [(smp('kui/switch7', dur=0.1), at, 0.4) for at in (0, 0.2, 0.3, 0.4, 0.62)]
    low = layers((bell(46, 1.0, 1.0, 1.2), 0, 0.5), (bell(53, 1.0, 1.0, 1.0), 0, 0.35))
    return room(layers((motif((F4, F4 + 7, F4 + 5, F4 + 12, F4 + 9), (0, 0.2, 0.3, 0.4, 0.62), key), 0, 0.5), *ticks, (low, 0.62, 0.45)), 0.25, 1.2)


@sfx('stinger', 1)
def lose(v, rng):
    """Same notes, tape stopping, power relay last."""
    key = lambda m: layers((bell(m, 0.9, 2.0, 1.2, 1.3), 0, 0.5), (bell(m - 12, 0.9, 1.0, 1.5, 1.3), 0, 0.5))
    tune = motif((F4, F4 + 7, F4 + 5, F4 + 1), (0, 0.28, 0.5, 0.78), key)
    return room(layers((tape(tune, 0.95, 0.25, 1.6), 0, 0.55), (smp('poweroff/MachinePowerOff', pitch=-5, fade=0.6), 0.5, 0.35), (smp('breaker/switch_off', dur=0.3, pitch=-4), 2.0, 0.7)), 0.3, 1.4)


@sfx('big', 1)
def overflow(v, rng):
    """Stack overflow: the same call faster and faster until the stack gives way."""
    parts, at, gap = [], 0.0, 0.15
    for k in range(22):
        parts.append((beep(53 + k * 1.5, 0.06, 'square', 0.04, 5), at, 0.22 + 0.01 * k))
        at, gap = at + gap, max(0.022, gap * 0.88)
    return room(layers(*parts, (thump(280, 30, 0.07, 0.4, 1.4, 2.4), at + 0.05, 1.0), (burst(rng, 0.9, 0.25, 200, 6000), at + 0.05, 0.6),
                       (stutter(modem(rng, 0.06, (500, 900, 1500), 60, 4), 0.05, 9, 0.88), at + 0.08, 0.35), (smp('kscifi/explosionCrunch_003', fade=0.5), at + 0.05, 0.4)), 0.25, 1.4)
