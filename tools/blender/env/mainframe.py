"""THE MAINFRAME: a cathedral of tape. Drives are the pillars, a reel is the rose window, and the choir is a hum."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import envkit as e  # noqa: E402
import envparts as p  # noqa: E402
import kit as k  # noqa: E402

START = (-.6, 7.0)  # middle of the first bay
TURN = 11.5     # degrees the nave runs to the left, so that its end shows between the two sides of the fight
HALF = 7.6      # half its width at the pillars
BAY = 5.6
BAYS = 8
ALTAR = 43.0    # metres down the nave
ROSE, ROSE_AT = 3.3, 6.4  # radius and height of the window: all of it fits under the top bar


def at(along, across=0.0):
    """Ground point in the nave: metres from its first bay, metres right of its middle."""
    a = math.radians(TURN)
    return START[0] - math.sin(a) * along + math.cos(a) * across, START[1] + math.cos(a) * along + math.sin(a) * across


def down(g, along, across=0.0, z=0.0, turn=0.0):
    """Set geometry that faces -Y down in the nave, square to it."""
    return g.rz(TURN + turn).at(*at(along, across), z)


def arch(half=HALF, spring=6.2, rise=6.6, w=.5, d=.8, mat="dark_steel", n=9):
    """Pointed rib in the XZ plane, made of cable trunking."""
    out = []
    for s in (-1, 1):
        pts = []
        for i in range(n + 1):
            a = math.radians(66) * i / n
            r = half / (1 - math.cos(math.radians(66)))
            pts.append((s * (half - r * (1 - math.cos(a))), 0, spring + rise * math.sin(a) / math.sin(math.radians(66))))
        out.append(k.sweep(k.rect2(w, d), pts, mat, caps=False, up=(0, 1, 0), sharp=30))
    return k.Geo.join(out) + p.block(.9, d * 1.2, .8, "graphite", z=spring + rise - .5)


def pillar(seed):
    """Two tape units back to back on a plinth, trunking rising out of them into the vault."""
    g = p.block(2.7, 2.6, .35, "graphite", r=.03) + p.tape_drive(2.0, 1.0, 4.4, "putty_dark", seed).at(0, -.55, .35) + p.block(2.1, 1.2, 4.4, "graphite", y=.6, z=.35)
    g += p.block(2.4, 2.3, .25, "graphite", z=4.75, r=.02)
    return g + k.Geo.join(p.block(.26, .26, 2.6, "dark_steel" if i % 2 else "graphite", x=(i - 2) * .36, y=.1 * (i % 3), z=5.0) for i in range(5))


def rose(r=4.3):
    """Static surround of the window; the reel itself turns."""
    g = k.slab(k.circle2(r * 1.32, 40), 1.0, .06, [k.circle2(r * 1.03, 40)], 1, "graphite") + k.ringcyl(r * 1.1, r * 1.03, .2, 0, 40, "brass").stand("front").at(0, -1.0, 0)
    return g + k.ring(k.disc(.16, "blink_red", 8, 1.03).at(0, 0, r * 1.2), 24, "y")


def reel_window(r=4.2):
    """The reel seen against the light: flange and spokes in front of a lit pack."""
    holes = [k.circle2(r * .21, 14, r * .6 * math.cos(math.radians(a)), r * .6 * math.sin(math.radians(a))) for a in range(0, 360, 60)]
    small = [k.circle2(r * .075, 8, r * .34 * math.cos(math.radians(a + 30)), r * .34 * math.sin(math.radians(a + 30))) for a in range(0, 360, 60)]
    g = k.slab(k.circle2(r, 40), .3, .04, holes + small, 1, "putty_dark", back=False)
    return g + k.cyl(r * .13, .5, .04, 12, "brass").stand("front") + k.ring(p.q(r * .05, r * .3, "graphite", 0, r * .82, 0, .32), 6, "y", 30)


def nave(env):
    for i in range(3):
        env.master(f"pillar_{i}", pillar(i + 2))
        env.master(f"drive_{i}", p.tape_drive(2.0, 1.6, 4.4, ("putty_dark", "graphite", "putty_dark")[i], i + 7))
    env.master("rib", arch())
    env.master("aisle_rib", arch(3.0, 4.8, 3.4, .36, .5))
    r = env.rng
    for i in range(BAYS):
        for s in (-1, 1):
            env.put(f"pillar_{r.randrange(3)}", (*at(i * BAY, s * HALF + (1.0 if s > 0 else 0)), 0), (0, 0, TURN + (18 if s < 0 else -30)))
            env.put("aisle_rib", (*at(i * BAY, s * (HALF + 4.2)), 0), (0, 0, TURN))
            for j in range(2):  # the side aisles are lined with more of them
                env.put(f"drive_{r.randrange(3)}", (*at(i * BAY - 1.4 + j * 2.6, s * (HALF + 6.6)), 0), (0, 0, TURN - s * 78 + r.uniform(-1, 1)))
        env.put("rib", (*at(i * BAY, .5), 0), (0, 0, TURN), (1.06, 1, 1))
    env.add("far_vault", down(p.block(.8, BAY * BAYS, .6, "graphite", z=12.3), BAY * (BAYS - 1) / 2, .5))


def altar(env):
    y = ALTAR
    steps = k.Geo.join(p.block(13 - i * 2.0, 5 - i * .9, .3, "graphite", y=-2.5 + i * .5, z=i * .3) for i in range(4))
    console = p.block(4.6, 1.4, .9, "putty_dark", r=.05) + k.box(4.6, 1.3, .7, .04, 1, "putty_dark", taper=(1, .5)).at(0, .1, 1.25)
    env.add("far_altar", down(steps, y), down(console, y - 2.2, 0, 1.2))
    # Organ pipes: ventilation ducts either side of the window.
    for s in (-1, 1):
        for i in range(8):
            h = 8.5 + (3.2 if i % 2 else 1.2) + (i * .55 if i < 5 else (9 - i) * .7)
            pipe = k.cyl(.52, h, .05, 10, "steel" if i % 3 else "brass").at(0, .8, 2.0) + p.q(.62, .5, "shade", 0, 3.4, .22, .03)
            env.add("far_organ", down(pipe, y + .3 * (i % 2), s * (5.4 + i * 1.18)))
        env.add("far_organ", down(p.block(10.2, 1.6, 2.6, "graphite"), y + 1, s * 9.6))
    env.add("far_wall", down(p.block(90, 1, 30, "graphite"), y + 4.2))
    env.add("far_altar", down(rose(ROSE), y + 1.2, 0, ROSE_AT), down(k.disc(ROSE * 1.02, "window", 32, 0), y + 1.35, 0, ROSE_AT))
    env.spin("reel_rose", reel_window(ROSE * .98), (*at(y + .9), ROSE_AT), (0, 0, TURN))
    env.mark("light_rose", (*at(y - 5), ROSE_AT))


def furniture(env):
    r = env.rng
    # Pews: trays of punched cards, and what was left on them.
    pew = p.block(3.2, .5, .1, "card_stock", z=.62) + p.block(3.2, .08, .75, "card_stock", y=.28, z=.6) + p.block(.1, .6, .66, "graphite", x=-1.5) + p.block(.1, .6, .66, "graphite", x=1.5)
    pew += k.Geo.join(p.q(.1, .05, "shade", -1.4 + i * .2, .85 + .12 * (i * 7 % 4), .24) for i in range(15))
    env.master("pew", pew)
    for i in range(8):
        for s in (-1, 1):
            env.put("pew", (*at(1.6 + i * 2.2, .3 + s * 3.4), 0), (0, 0, TURN + r.uniform(-3, 3)))
    # Votive lamps: one per job that is still queued.
    stand = p.block(1.9, .9, .08, "dark_steel", z=.8) + p.block(1.9, .4, .08, "dark_steel", y=.25, z=1.08) + p.block(.08, .7, .8, "dark_steel", x=-.86) + p.block(.08, .7, .8, "dark_steel", x=.86)
    for j, (yy, zz) in enumerate(((-.28, .88), (0, .88), (.26, 1.16))):
        for i in range(8):
            stand += k.cyl(.06, .1, 0, 6, "graphite").at(-.8 + i * .228, yy, zz) + k.cyl(.045, .07, .01, 6, "led_red" if r.random() < .62 else "oxblood").at(-.8 + i * .228, yy, zz + .1)
    env.master("votive", stand)
    for x, y, rz in ((-4.8, 6.0, 20), (6.1, 6.4, -18), (12.0, 7.6, -30), (-11.4, 5.2, 34)):
        env.put("votive", (x, y, 0), (0, 0, rz))
    env.mark("light_votive", (-4.6, 5.2, 1.3))
    env.mark("light_votive", (6.0, 5.6, 1.3))
    lectern = p.block(.3, .3, 1.2, "dark_steel") + k.box(1.1, .7, .09, .01, 1, "putty_dark").rx(28).at(0, 0, 1.3) + k.paper_strip([(0, -.32, 1.22), (0, .1, 1.44), (0, .3, 1.5)], .8, rows=4, sub=2)
    lectern += k.paper_strip([(0, -.32, 1.22), (0, -.46, .8), (0, -.42, .3), (0, -.75, .03), (0, -1.5, .02)], .8, rows=6, sub=2)
    env.add("set_story", lectern.rz(10).at(-1.6, 6.2, 0), (p.sign("", 1.5, .7, "putty", "graphite", "graphite", lines=["SILENCE", "WHILE WRITING"]).at(0, 0, 1.45) + p.pole(1.4, .05).at(0, .08, 0)).rz(-6).at(.05, 8.0, 0))
    # A janitor's bucket. Someone still comes.
    env.add("set_story", (k.lathe([(.2, 0), (.28, .42), (.25, .42), (.18, .03)], 12, "teal") + k.tube([(.1, 0, .1), (.32, .12, 1.0), (.5, .2, 1.75)], .025, 5, "sepia", 0) + k.cyl(.12, .16, .03, 8, "bone").at(.08, 0, .1)).at(3.6, 7.1, 0))


def banners(env, mat=("oxblood", "sepia", "graphite", "sepia")):
    r = env.rng
    n = 0
    for i in range(6):
        for x in (-4.6, -1.4, 3.4, 6.0) if i % 2 else (-3.2, 1.2, 4.8):
            top = 5.6 + i * .95 + r.uniform(0, .4)
            env.node(f"sway_tape_{n}", p.ribbon_sheet(r.uniform(.22, .5), r.uniform(1.5, 3.4) + i * .25, mat[n % len(mat)], .16, 8, n), (*at(2.8 + i * BAY, x + r.uniform(-.4, .4)), top + 1.0), (0, 0, TURN + r.uniform(-25, 25)))
            n += 1


def light(env):
    """Parallel beams from one row of high windows. Each ends in a pool on the floor."""
    length, tilt = 13.5, -13.0
    for i, (along, across, r1) in enumerate(((3.5, -1.8, 1.5), (13, .2, 1.8), (24, -.6, 2.1))):
        x, y = at(along, across)
        env.node(f"shaft_{i}", p.shaft(length, .5, r1), (x + math.sin(math.radians(tilt)) * length, y, 13.1), (0, tilt, 0))
        env.mark("light_pool", (x, y - 1.0, 2.0))


def foreground(env):
    left = p.tape_drive(.95, .8, 2.9, "graphite", 3).rz(36).at(-.36, .1, -1.75)
    env.node("near_L", left, (0, 0, 0))
    cans = k.Geo.join(k.cyl(.34, .1, .015, 18, ("putty_dark", "oxblood", "graphite")[i]).at(.02 * i, -.02 * i, -1.5 + i * .11) for i in range(3))
    env.node("near_L_low", cans, (0, 0, 0))
    right = p.block(.5, .5, 3.4, "graphite", x=.2, z=-1.8, r=.02)
    env.node("near_R_low", p.reel(.36, .1, "oxblood", "putty_dark").rot(-10, 0, -34).at(-.02, -.2, -.98), (0, 0, 0))
    env.node("near_R", right, (0, 0, 0))
    top = k.Geo.join(p.ribbon_sheet(.1 + .03 * (i % 3), .24 + .09 * ((i * 5) % 4), ("oxblood", "sepia", "graphite")[i % 3], .05, 6, i).at(-2.9 + i * .83, .05 * i % .2, .2) for i in range(8))
    env.node("near_T", top + k.tube([(-3.8, 0, .2), (3.8, 0, .2)], .02, 5, "dark_steel", 0), (0, 0, 0))


def build():
    env = e.Env("mainframe", 31)
    env.add("floor", e.sheet(-48, 40, -22, 64, 44, 40, lambda x, y: 0.0, "soil"))
    nave(env)
    altar(env)
    furniture(env)
    banners(env)
    light(env)
    foreground(env)
    return env


if __name__ == "__main__":
    e.main(build)
