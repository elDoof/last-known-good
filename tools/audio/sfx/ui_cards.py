"""Interface and card sounds: key switches, relays, floppies, paper and plastic."""
from sfx.common import *  # noqa: F403
from sfx.common import np  # explicit, for linters


# ---------------------------------------------------------------- interface
@sfx('hover', 3, 0.04)
def ui_hover(v, rng):
    return layers((smp(f'kui/rollover{(2, 4, 5)[v]}', dur=0.06, lo=700, hi=7000), 0, 0.6), (beep(88 + v, 0.03, decay=0.008), 0, 0.12))


@sfx('ui', 3, 0.03)
def ui_click(v, rng):
    down = smp(f'keyboard/keypress-0{(12, 17, 28)[v]}', dur=0.13, lo=180)
    return layers((down, 0, 0.8), (thump(300, 170, 0.008, 0.014, 0.06), 0, 0.35), (smp('kui/mouserelease1', dur=0.05), 0.055, 0.12))


@sfx('ui', 2, 0.02)
def ui_open(v, rng):
    """A window snaps open in two steps: latch, then a short rising blip."""
    return room(layers((smp('lightsw/light_switch_turn_on', dur=0.1), 0, 0.7), (smp('clickety/click15', dur=0.1), 0.05, 0.4),
                       (beep(72 + 2 * v, 0.05, 'square', bits=6), 0.015, 0.16), (beep(79 + 2 * v, 0.08, 'square', 0.04, 6), 0.06, 0.2)), 0.08, 0.25)


@sfx('ui', 2, 0.02)
def ui_close(v, rng):
    return room(layers((smp('lightsw/light_switch_turn_off', dur=0.1), 0.03, 0.7),
                       (beep(79 + 2 * v, 0.04, 'square', bits=6), 0, 0.16), (beep(72 + 2 * v, 0.07, 'square', 0.03, 6), 0.04, 0.18)), 0.08, 0.25)


@sfx('ui', 1)
def ui_error(v, rng):
    """Two flat buzzes and a relay that will not engage."""
    buzz = lambda: layers((beep(46, 0.09, 'square', bits=5), 0, 0.5), (beep(46.4, 0.09, 'square', bits=5), 0, 0.5))
    return layers((buzz(), 0, 0.7), (buzz(), 0.13, 0.7), (smp('breaker/switch_off', dur=0.08), 0, 0.4), (smp('breaker/switch_off', dur=0.08), 0.13, 0.3))


@sfx('type', 5, 0.06)
def ui_type(v, rng):
    return layers((smp(f'keyboard/keypress-0{(11, 14, 19, 23, 30)[v]}', dur=0.1, lo=300), 0, 0.8),
                  (smp(f'typewriter/typewriter{(6, 7, 6, 7, 2)[v]}', dur=0.05, lo=1200), 0, 0.2))


@sfx('notify', 1)
def boot_beep(v, rng):
    """The single beep that means everything is fine."""
    return room(layers((beep(83, 0.16, 'square', bits=7), 0, 0.55), (smp('breaker/switch_on', dur=0.08), 0, 0.35)), 0.12, 0.35, 5000)


@sfx('notify', 1)
def boot_drive(v, rng):
    """Power switch, spin-up, head seeks, ready."""
    n = 2.6
    t = tvec(secs(n))
    f = 40 + 180 * (1 - np.exp(-t / 0.7))
    motor = (np.sin(TAU * np.cumsum(f) / SR) + 0.4 * np.sin(TAU * 2.02 * np.cumsum(f) / SR)) * np.clip(t / 0.6, 0, 1)
    air = bp(rng.standard_normal(len(t)), 500 + 900 * (1 - np.exp(-t / 0.8)), 1.2) * np.clip(t / 1.2, 0, 1) * 0.35
    spin = edges((motor * 0.4 + air), 0.01, 0.7)
    return room(layers((smp('kui/switch9', dur=0.2), 0, 0.9), (spin, 0.06, 0.55), (smp('amiga/floppy_access2'), 0.75, 0.7),
                       (smp('amiga/floppy_access5', dur=0.6), 1.55, 0.55), (smp('breaker/switch_on', dur=0.1), 2.25, 0.3)), 0.15, 0.4)


# ---------------------------------------------------------------- cards
SLIDES = ('kcasino/card-slide-1', 'kcasino/card-slide-3', 'kcasino/card-slide-5', 'kcasino/card-slide-6')


@sfx('card', 4, 0.05)
def card_draw(v, rng):
    return layers((smp(SLIDES[v], dur=0.22, lo=150), 0, 0.9), (whoosh(rng, 0.12, 1800, 4200), 0, 0.25), (smp('kiface/tick_002'), 0.03, 0.1))


@sfx('card_soft', 3, 0.05)
def card_hover(v, rng):
    return layers((smp(f'kcasino/card-slide-{(2, 4, 8)[v]}', dur=0.09, lo=500, hi=8000), 0, 0.6), (smp('kui/rollover2', dur=0.05), 0, 0.15))


@sfx('card', 3, 0.04)
def card_pick(v, rng):
    return layers((smp(f'kcasino/card-shove-{(1, 3, 4)[v]}', dur=0.18, lo=200), 0, 0.8), (smp(f'clickety/click{(28, 85, 87)[v]}', dur=0.06), 0, 0.35),
                  (sweep(420, 640, 0.07, 0.03), 0, 0.14))


@sfx('card', 4, 0.04)
def card_play(v, rng):
    """A cartridge seated in its slot: slide, plastic, contact."""
    return room(layers((smp(f'kcasino/card-place-{v + 1}', dur=0.2, lo=100), 0.008, 0.8), (whoosh(rng, 0.1, 900, 3000), 0, 0.3),
                       (smp(('kui/switch10', 'kui/switch17', 'kui/switch23', 'kui/switch11')[v], dur=0.12), 0.014, 0.55),
                       (thump(210 + 18 * v, 95 + 7 * v, 0.015, 0.045, 0.16), 0.014, 0.6)), 0.06, 0.25)


@sfx('card_soft', 3, 0.05)
def card_discard(v, rng):
    return layers((smp(f'kcasino/card-shove-{v + 1}', dur=0.2, lo=300), 0, 0.7), (whoosh(rng, 0.16, 3500, 1100), 0, 0.4))


@sfx('card', 2, 0.03)
def card_delete(v, rng):
    """Shredded: paper goes in, a short digital gate closes."""
    shred = np.concatenate([smp(f'cc100a/paper_0{k}', dur=0.055, lo=900) * g for k, g in (((3, 1), (4, .9), (3, .8), (4, .6), (3, .4)), ((4, 1), (1, .8), (4, .9), (3, .7), (1, .4)))[v]])
    return layers((shred, 0, 0.7), (crush(sweep((900, 1150)[v], (90, 70)[v], 0.3, 0.12, shape='saw'), 5, 9000), 0.02, 0.22), (smp('taperec/tape_recorder_closing', dur=0.12), 0.26, 0.4))


@sfx('card', 1, 0.02)
def card_shuffle(v, rng):
    return layers((smp('kcasino/card-shuffle', start=0.45, dur=0.75, fade=0.12, lo=200), 0, 0.9), (smp('kcasino/card-place-2', dur=0.15), 0.72, 0.6))


@sfx('card', 2, 0.02)
def card_store(v, rng):
    """Save: floppy swallowed by the drive."""
    return room(layers((smp('amiga/floppy_insert', dur=0.3), 0, 0.8), (thump(180, 80, 0.02, 0.05, 0.2), 0.03, 0.45),
                       (smp(f'amiga/floppy_access{(4, 5)[v]}', dur=0.28), 0.14, 0.45), (beep(76, 0.05, 'square', 0.03, 6), 0.32, 0.12)), 0.08, 0.3)


@sfx('card', 2, 0.02)
def card_load(v, rng):
    """Load: a seek, then the disk springs out."""
    return room(layers((smp(f'amiga/floppy_access{(1, 3)[v]}', dur=0.2), 0, 0.4), (smp('amiga/floppy_eject', dur=0.3), 0.15, 0.85),
                       (smp(SLIDES[v], dur=0.18), 0.2, 0.4), (beep(83, 0.05, 'square', 0.03, 6), 0.2, 0.12)), 0.08, 0.3)
