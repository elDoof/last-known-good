"""THE JUNKYARD: valleys between mountains of cases, at dusk. Something in the heap is still switched on."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import envkit as e  # noqa: E402
import envparts as p  # noqa: E402
import kit as k  # noqa: E402

# centre x, y, radii, height, instances per square metre
HEAPS = [(-10.2, 7.5, 5.6, 4.6, 4.3, 1.5), (13.6, 8.8, 6.4, 5.4, 5.4, 1.4), (5.2, 19.5, 8.0, 5.5, 4.7, 1.35), (-15.5, 21, 9.5, 7, 8.2, .7),
         (24, 25, 11, 8, 10.5, .55), (-1.6, 9.4, 2.7, 2.0, 1.15, 2.4)]
FAR = [(-34, 50, 20, 12, 17), (12, 58, 19, 12, 11.5), (44, 52, 19, 12, 18), (-10, 64, 16, 10, 8.5)]
SCRAP = {"case": 26, "case_dark": 12, "open_case": 7, "crt": 14, "crt_cracked": 5, "keyboard": 9, "printer": 8, "psu": 7, "drive": 8,
         "board": 7, "speaker": 5, "mouse": 4}


ALIVE = (-1.55, 6.2)  # the monitor that is still switched on


def heights():
    fs = [e.mound(x, y, rx, ry, h, .22, i * 3.1) for i, (x, y, rx, ry, h, _) in enumerate(HEAPS)]

    def ground(x, y):
        calm = max(0.0, min(1.0, max(abs(x - 1.2) - 6.5, (y - 3.2), -(y + 4)) / 3))
        return max([f(x, y) for f in fs] + [0]) + calm * (.12 + .16 * e.fbm(x, y, .5, 9)) + .015 * e.fbm(x, y, 1.2, 4)
    return fs, ground


def scatter_heaps(env, fs):
    names, weights = list(SCRAP), list(SCRAP.values())
    r = env.rng
    for f, (cx, cy, rx, ry, h, density) in zip(fs, HEAPS):
        for _ in range(int(math.pi * rx * ry * density)):
            a, d = r.uniform(0, math.tau), math.sqrt(r.random())
            x, y = cx + rx * d * math.cos(a), cy + ry * d * math.sin(a)
            if y - cy > ry * .42 or (abs(x - ALIVE[0]) < 1.7 and y < ALIVE[1] + 1.5):  # never seen, or in the way of the live screen
                continue
            name = r.choices(names, weights)[0]
            sx, sy = e.slope_rot(f, x, y)
            lie = r.random() < .5
            tilt = (sx * .8 + r.uniform(-24, 24) + (90 if lie else 0), sy * .8 + r.uniform(-24, 24), r.uniform(0, 360))
            env.put(name, (x, y, f(x, y) - r.uniform(.05, .35) + (.3 if lie else 0)), tilt, r.uniform(.8, 1.12))


def crane(env):
    """The magnet crane has stopped mid-shift with a tower still hanging from it."""
    x, y, h, r = -6.8, 38, 9.4, .7
    post = [(-r, -r), (r, -r), (r, r), (-r, r)]
    g = [k.tube([(x + a, y + b, 0), (x + a, y + b, h)], .1, 4, "rust", 0) for a, b in post]
    for i in range(7):
        z0, z1 = h * i / 7, h * (i + 1) / 7
        s = 1 if i % 2 else -1
        g += [k.tube([(x - r * s, y - r, z0), (x + r * s, y - r, z1)], .06, 4, "rust", 0), k.tube([(x + r, y - r * s, z0), (x + r, y + r * s, z1)], .06, 4, "rust", 0)]
    end = x + 9.5
    for dz in (0, .9):
        g.append(k.tube([(x - 4.5, y, h + dz), (end, y, h + dz * .3)], .1, 4, "rust", 0))
    for i in range(13):
        a, b = x - 4.4 + i * 1.07, x - 4.4 + (i + 1) * 1.07
        s = i % 2
        g.append(k.tube([(a, y, h + (.85 if s else 0)), (b, y, h + (0 if s else .8))], .05, 4, "rust", 0))
    g += [p.block(1.7, 1.5, 1.3, "yellowed", x - 3.8, y, h - 1.3), p.block(1.5, 1.4, 1.5, "yellowed", x + 1.4, y - .2, h - 1.6), p.panel(1.1, .7, "window", x + 1.4, y - .92, h - .8)]
    g.append(k.tube([(x, y, h + 2.2), (end - 1, y, h + .3)], .035, 4, "rust", 0) + k.tube([(x, y, h), (x, y, h + 2.3)], .09, 4, "rust", 0))
    env.add("far_crane", *g)
    load = k.tube([(0, 0, 0), (0, 0, -3.6)], .035, 4, "dark_steel", 0) + k.cyl(.75, .4, .05, 12, "rust").at(0, 0, -4.0)
    env.node("sway_magnet", load + p.case(.8, 1.5, 1.7, "putty").rot(0, 24, 40).at(.1, 0, -5.4), (end - 1.5, y, h))


def wires(env):
    tops = []
    for i, (x, y, h) in enumerate(((-21, 30, 9.2), (-1.2, 31, 7.6), (19, 33, 10.5), (42, 38, 12))):
        lean = (-3, 4, -2, 3)[i]
        g = p.pole(h, .13, "rust") + p.block(3.4, .14, .14, "rust", z=h - .7) + p.block(2.4, .14, .14, "rust", z=h - 1.6)
        g += k.Geo.join(k.cyl(.09, .3, .02, 6, "bone").at(sx, 0, h - .56) for sx in (-1.5, -.8, .8, 1.5))
        env.add("far_wires", g.rot(y=lean).at(x, y, 0))
        tops.append([(x + sx + h * math.sin(math.radians(lean)), y, h - .3) for sx in (-1.5, 1.5)])
    for a, b in zip(tops, tops[1:]):
        env.add("far_wires", *[p.cable(a[j], b[j], .035, 1.5 + j * .5, seg=3, n=10) for j in (0, 1)])


def story(env, ground):
    # The one that still works.
    x, y = ALIVE
    z = ground(x, y) + .56
    env.add("set_story", p.case().ry(90).at(-.67, 0, .3).rz(12).at(x, y, z - .6))
    env.add("set_story", p.crt(1.3, 1.1, None, "putty").rot(-6, 5, 14).at(x, y, z), p.keyboard().rot(3, 0, 9).at(x + .15, y - 1.15, ground(x, y - 1.1) + .01))
    env.node("screen_alive", k.screen_glass(1.3 * .7, 1.1 * .6, .05, "screen_amber", 6, .06).at(0, -.13, 1.1 * .6), (x, y, z), (-6, 5, 14))
    env.mark("light_screen", (x - .1, y - 1.0, z + .9))
    # An office chair on the crest, facing the sunset.
    cx, cy = -8.6, 6.0
    cz = max(ground(cx, cy), 0) + .1
    chair = p.block(.75, .72, .12, "oxblood", z=.72, r=.03) + p.block(.7, .1, .95, "oxblood", y=-.38, z=.95, r=.03) + p.block(.08, .08, .72, "dark_steel")
    chair += k.ring(p.block(.55, .08, .07, "dark_steel", x=.28), 5) + p.block(.08, .5, .06, "graphite", x=.42, z=1.12) + p.block(.08, .5, .06, "graphite", x=-.42, z=1.12)
    env.add("set_story", chair.rot(4, -5, 200).at(cx, cy, cz))
    env.add("set_story", (p.sign("", 2.0, 1.05, "yellowed", "graphite", "rust", lines=["NO DUMPING", "AFTER 1999"]).at(0, 0, 1.45) + p.pole(1.6, .06, "rust").at(0, .08, 0)).rot(-4, 9, 20).at(-6.4, 5.8, 0))
    # Mice, sorted by somebody.
    for i in range(12):
        env.put("mouse", (4.3 + (i % 6) * .46, 5.6 + (i // 6) * .75, .1), (0, 0, 180 + env.rng.uniform(-7, 7)), 1.15)


def ground_litter(env, ground):
    r = env.rng
    for _ in range(95):
        x, y = r.uniform(-11, 14), r.uniform(-3.6, 8)
        if (abs(x - 1.2) < 6.3 and y < 2.6) or math.hypot(x - ALIVE[0], y - ALIVE[1] + .5) < 1.5:
            continue
        name = r.choice(("board", "drive", "keyboard", "mouse", "keycaps", "keycaps", "disc", "floppy", "psu"))
        env.put(name, (x, y, ground(x, y) - r.uniform(0, .05)), (r.uniform(-9, 9), r.uniform(-9, 9), r.uniform(0, 360)), r.uniform(.75, 1))
    for _ in range(15):  # small things only where people fight
        env.put(r.choice(("keycaps", "disc", "floppy")), (r.uniform(-6, 8), r.uniform(-2.6, 3), .012), (0, 0, r.uniform(0, 360)), r.uniform(.6, .9))
    for i in range(9):
        a = (r.uniform(-9, 12), r.uniform(2.6, 6.5))
        pts = [(a[0] + j * .9 * math.cos(i) + r.uniform(-.4, .4), a[1] + r.uniform(-.5, .5), 0) for j in range(6)]
        env.add("set_litter", k.tube([(x, y, ground(x, y) + .04) for x, y, _ in pts], .045, 5, r.choice(("rubber", "ribbon", "oxblood", "rubber")), 3))


def masters(env):
    keycaps = k.Geo.join(k.box(.17, .17, .06, 0, 1, "keycap" if i % 3 else "keycap_dark", taper=(.84, .84)).rot(0, 0, i * 53).at(math.cos(i * 2.1) * .27 * i ** .8, math.sin(i * 2.1) * .27 * i ** .8, .03) for i in range(5))
    for name, geo in {
        "case": p.case(), "case_dark": p.case(.56, 1.1, 1.2, "graphite", 2), "open_case": p.open_case(), "crt": p.crt(), "crt_cracked": p.crt(1.25, 1.05, crack=True),
        "keyboard": p.keyboard(), "printer": p.printer(), "psu": p.psu(), "drive": p.drive(), "board": p.board(), "speaker": p.speaker(), "mouse": p.mouse(),
        "keycaps": keycaps, "disc": k.disc(.2, "steel", 14, .012).face("top") + k.disc(.05, "shade", 8, .018).face("top"),
        "floppy": p.block(.34, .34, .02, "graphite") + k.quad(.26, .17, "label", 0, -.06, .004).face("top").at(0, 0, .02) + k.quad(.15, .09, "steel", 0, .12, .004).face("top").at(0, 0, .02),
        "bale_a": p.bale(1), "bale_b": p.bale(5), "lump": k.lumpy(k.box(2.6, 2.4, 2.2, 0, 1, "rust").subdivide(1), .5, .7, 3),
    }.items():
        env.master(name, geo)


def foreground(env):
    """Out of focus at the edges. Origin is the picture's edge, one unit is a metre five metres from the lens."""
    env.node("near_L_low", p.case(.5, .8, .95, "putty_dark").rot(6, 12, 30).at(-.1, 0, -1.52), (0, 0, 0))
    left = p.crt(.8, .7, body="yellowed").rot(-8, -14, 36).at(-.2, .1, -.52)
    left += k.tube([(-.3, -.1, .55), (.12, -.1, .2), (.2, -.15, -.5), (.05, -.2, -1.4)], .02, 6, "rubber", 5)
    env.node("near_L", left, (0, 0, 0))
    env.node("near_R_low", p.open_case(.5, .8, .95, "rust").rot(-4, -16, -34).at(.18, 0, -1.54), (0, 0, 0))
    env.node("near_R", p.keyboard(1.1, .4).rot(74, 12, -58).at(.14, 0, -.2), (0, 0, 0))
    top = p.cable((-3.6, 0, .25), (.7, 0, .3), .022, .42, seg=6, n=14) + p.cable((-1.2, .1, .3), (3.6, .1, .2), .016, .3, "oxblood", 6, 14)
    env.node("near_T", top, (0, 0, 0))


def build():
    env = e.Env("junkyard", 11)
    masters(env)
    fs, ground = heights()
    env.add("floor", e.sheet(-34, 36, -22, 34, 90, 62, ground, "soil"))
    scatter_heaps(env, fs)
    for x, y, rx, ry, h in FAR:
        f = e.mound(x, y, rx, ry, h, .4, x)
        env.add("far_hills", e.sheet(x - rx, x + rx, y - ry, y + 2, 30, 10, f, "rust"))
        for _ in range(46):
            px, py = env.rng.uniform(x - rx * .85, x + rx * .85), env.rng.uniform(y - ry * .5, y + 1)
            env.put(env.rng.choice(("case", "lump", "case", "crt", "lump")), (px, py, f(px, py) - .2), [env.rng.uniform(-40, 40) for _ in range(3)], env.rng.uniform(1.1, 1.9))
    for x, y, z, rz, n in ((7.4, 7.2, 0, 8, "bale_a"), (9.1, 7.6, 0, -6, "bale_b"), (8.1, 7.4, 1.42, 20, "bale_b"), (-6.6, 10.6, 0, 15, "bale_a"), (-6.4, 10.4, 1.42, -10, "bale_b"), (10.9, 4.6, 0, 30, "bale_a")):
        env.put(n, (x, y, z), (0, 0, rz))
    crane(env)
    wires(env)
    story(env, ground)
    ground_litter(env, ground)
    foreground(env)
    env.mark("ember", (9.2, 11.5, 2.2))
    env.mark("light_fire", (9.8, 11.0, 1.6))
    env.mark("steam", (9.8, 12.0, 2.4))
    return env


if __name__ == "__main__":
    e.main(build)
