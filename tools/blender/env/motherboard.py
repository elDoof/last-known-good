"""THE MOTHERBOARD: a tidy green city under curfew. Memory modules are tenements, coolers are city hall, everything is watched."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import envkit as e  # noqa: E402
import envparts as p  # noqa: E402
import kit as k  # noqa: E402

G = .014  # road paint sits this far above the board


def strip(pts, w, mat="trace", lift=G):
    """Painted line through ground points."""
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        d = math.hypot(x1 - x0, y1 - y0)
        nx, ny = -(y1 - y0) / d * w / 2, (x1 - x0) / d * w / 2
        out.append(k.poly([(x0 + nx, y0 + ny), (x0 - nx, y0 - ny), (x1 - nx, y1 - ny), (x1 + nx, y1 + ny)], mat, lift).face("top"))
    return k.Geo.join(out)


def paint(text, size, x, y, rz=0, mat="silk"):
    return k.print_text(text, size, mat, lift=G + .004).face("top").rz(rz).at(x, y, 0)


def roads(env):
    # The data bus: twelve lanes that swing out of the foreground and run into the city.
    for i in range(12):
        o = i * .42
        env.add("set_road", strip([(6.5 + o, -8), (6.5 + o * .6, -4.6), (.2 + o, 1.7 + o * .1), (-2.9 + o * .9, 7.5), (-13.0 + o * .8, 92)], .13)
                + k.disc(.2, "gold_pin", 12, G + .004).face("top").at(.2 + o, 1.7 + o * .1, 0))
    for i in range(9):  # side streets
        y = 3.4 + i * .36
        env.add("set_road", strip([(3.4 + i * .3, y), (24, y + 2.5)], .10), strip([(-4.6 - i * .2, y - 1.2), (-22, y + .4)], .10))
    env.add("set_road", strip([(-4.4, 5.1), (1.6, 5.1)], .24, "silk", G + .008), paint("STOP", 1.0, -1.4, 4.1), paint("BUS LANE", .8, -2.2, 8.7), paint("DATA ONLY", .62, -2.4, 9.9))
    # Component outlines: the city plan is printed on the ground.
    for x, y, w, d, name in ((-3.0, -1.9, 2.6, 1.2, "R41"), (3.4, -1.6, 3.6, 1.7, "U19"), (5.8, 2.2, 1.9, 1.5, "Q7"), (-6.0, 1.6, 2.2, 1.6, "C88")):
        env.add("set_road", *[strip(s, .05, "silk", G + .006) for s in ([(x - w / 2, y - d / 2), (x + w / 2, y - d / 2)], [(x + w / 2, y - d / 2), (x + w / 2, y + d / 2)],
                [(x + w / 2, y + d / 2), (x - w / 2, y + d / 2)], [(x - w / 2, y + d / 2), (x - w / 2, y - d / 2)])], paint(name, .34, x - w * .3, y + d * .28))


def crime_scene(env):
    """Somebody pulled U13. Only the outline and the evidence markers are left."""
    x, y = .7, 3.2
    pts = [(-.9, -.35), (.9, -.35), (.9, .35), (.25, .35), (.18, .2), (-.18, .2), (-.25, .35), (-.9, .35), (-.9, -.35)]
    env.add("set_road", strip([(x + a, y + b) for a, b in pts], .07, "bone", G + .01), *[strip([(x - .7 + i * .28, y + s * .35), (x - .7 + i * .28, y + s * .62)], .05, "bone", G + .01) for i in range(6) for s in (-1, 1)])
    for i, (dx, dy) in enumerate(((-1.25, .3), (.3, -.75), (1.3, .55))):
        tent = p.q(.3, .32, "yellowed", 0, .16).rx(-18) + p.q(.3, .32, "yellowed", 0, .16).rx(-18).rz(180) + k.print_text(str(i + 1), .2, "graphite", lift=.02).at(0, 0, .17).rx(-18)
        env.add("set_story", tent.rz(-12 + i * 14).at(x + dx, y + dy, 0))


def checkpoint(env):
    booth = p.block(1.25, 1.25, .95, "putty", r=.03) + p.block(1.15, 1.15, 1.0, "shade", z=.95) + p.block(1.6, 1.6, .16, "oxblood", z=2.0, r=.03)
    for a in (0, 90, 180, 270):
        booth += (p.q(.95, .72, "window", 0, 1.46, -.585) + p.block(.06, .06, 1.05, "putty", x=.59, y=-.59, z=.95) + p.q(.05, .74, "putty", 0, 1.46, -.6)).rz(a)
    booth += k.sphere(.16, 8, 5, "shade").at(-.18, -.2, 1.62) + p.block(.36, .2, .5, "shade", x=-.18, y=-.2, z=1.0) + p.sign("PARITY", 1.2, .3, "graphite", "silk").at(0, -.66, 2.34)
    env.add("set_gate", booth.at(-4.6, 6.4, 0), p.barrier(3.6).at(-3.6, 6.0, 0), p.barrier(2.4).mirror().at(3.0, 6.3, 0))
    env.mark("light_booth", (-4.4, 5.2, 1.5))
    # Gantry over the lane.
    beam = p.block(11.4, .16, .16, "dark_steel", z=3.55) + p.block(11.4, .16, .16, "dark_steel", z=4.15)
    beam += k.Geo.join(k.tube([(-5.6 + i * .8, 0, 3.6), (-5.2 + i * .8, 0, 4.2)], .035, 4, "dark_steel", 0) + k.tube([(-5.2 + i * .8, 0, 4.2), (-4.8 + i * .8, 0, 3.6)], .035, 4, "dark_steel", 0) for i in range(14))
    beam += p.block(.3, .3, 4.3, "dark_steel", x=-5.6) + p.block(.3, .3, 4.3, "dark_steel", x=5.6)
    beam += p.sign("", 2.5, .92, "pcb_green", "silk", lines=["CACHE  1/2", "OUTER RAM  4"]).at(-3.6, -.14, 3.86) + p.sign("KEEP TO YOUR REGISTER", 3.1, .56, "putty", "graphite").at(1.7, -.14, 3.9)
    beam += p.signal(0).at(-1.3, -.2, 3.1) + p.signal(0).at(4.1, -.2, 3.1) + p.camera().at(-.55, -.1, 3.6) + p.camera().rz(28).at(4.9, -.1, 3.6)
    env.add("set_gate", beam.at(-1.2, 11.5, 0))
    env.mark("light_signal", (-2.5, 10.6, 3.2))
    env.add("set_gate", (p.pole(3.2, .06) + p.camera().rz(-24).at(0, -.05, 3.2)).at(3.9, 7.6, 0), (p.pole(3.4, .06) + p.camera().rz(30).at(0, -.05, 3.4)).at(-7.0, 5.0, 0))
    clock = p.block(2.1, .3, .95, "graphite", r=.03).at(0, 0, -.47) + k.sevenseg("2359", .56, case="toner").at(0, -.16, 0)
    # Hung from the gantry, in the gap: anywhere further right it would glow behind an enemy's intent.
    hangers = k.Geo.join(p.block(.05, .05, .9, "dark_steel", x=s * .9, z=2.8) for s in (-1, 1))
    env.add("set_gate", (clock.at(0, 0, 2.62) + hangers + p.sign("CURFEW", 1.6, .3, "graphite", "silk").at(0, -.1, 3.26)).at(-.55, 11.3, 0))


def district(env):
    r = env.rng
    for i, l in enumerate((9.5, 9.5, 11.0)):  # Memory tenements.
        env.master(f"dimm_{i}", p.dimm(l, (3.6, 4.4, 5.4)[i], (8, 8, 9)[i], i + 3, (.34, .28, .4)[i]))
    for x, y, i in ((-8.8, 9.5, 0), (-11.0, 10.5, 1), (-13.6, 11.5, 2), (-16.8, 12.5, 1), (-9.9, 22.5, 1), (-12.6, 24, 2), (-15.8, 25, 2), (-19.5, 24, 2)):
        env.put(f"dimm_{i}", (x, y, 0), (0, 0, 90 + r.uniform(-.6, .6)))
    caps = {"cap_a": p.capacitor(.62, 2.5, "graphite"), "cap_b": p.capacitor(.8, 3.4, "teal", band="brass"), "cap_c": p.capacitor(.46, 1.7, "oxblood"), "cap_d": p.capacitor(1.1, 4.6, "graphite", band="copper")}
    for n, g in caps.items():
        env.master(n, g)
    for n, x, y in (("cap_a", 7.0, 6.9), ("cap_b", 8.7, 7.9), ("cap_c", 6.1, 8.3), ("cap_c", 10.1, 6.3), ("cap_a", 10.6, 8.4), ("cap_d", 12.8, 9.8), ("cap_b", 14.9, 8.0), ("cap_a", 13.0, 6.2), ("cap_c", 11.8, 5.0),
                    ("cap_a", 2.9, 13.4), ("cap_c", 4.0, 14.2), ("cap_b", 3.3, 16.0), ("cap_c", -6.6, 14.6), ("cap_a", -6.9, 16.6)):
        env.put(n, (x, y, 0), (0, 0, r.uniform(-50, 50)), r.uniform(.94, 1.08))
    env.master("coil", p.coil())
    for x, y in ((16.6, 11.2), (18.8, 11.6), (17.4, 13.8), (5.8, 11.2)):
        env.put("coil", (x, y, 0), (0, 0, r.uniform(0, 90)), 1.25)
    env.master("chip_a", p.chip(2.4, 1.5, .5, 8, "LS245"))
    env.master("chip_b", p.chip(3.0, 3.0, .6, 10, "SB-82"))
    for n, x, y, z in (("chip_a", -5.6, 3.6, 8), ("chip_a", 8.6, 4.3, -6), ("chip_b", 8.2, 13.6, 0), ("chip_a", -6.2, 19, 0), ("chip_b", 20.5, 8, 0)):
        env.put(n, (x, y, 0), (0, 0, z))
    env.master("streetlight", k.Geo.join(p.block(.06, .06, 2.4, "steel", x=s * .13) for s in (-1, 1)) + k.cyl(.2, .1, .01, 8, "window").at(0, 0, 2.38) + k.cyl(.17, .22, .1, 8, "window").at(0, 0, 2.46))
    for i in range(6):
        for s in (-1, 1):
            y = 8.4 + i * 5.4
            env.put("streetlight", (-2.0 - y * .11 + s * (4.4 if s > 0 else 2.6), y, 0))
    env.mark("light_street", (1.6, 12.6, 2.3))
    env.mark("light_street", (-5.4, 13.4, 2.3))
    env.mark("light_street", (12.4, 7.4, 1.0))


def cooler(env):
    """City hall: a tower cooler, fan running day and night."""
    x, y = 10.5, 25
    g = p.block(7.5, 5.5, .8, "copper") + p.block(8.6, 6.6, .4, "dark_steel")
    g += k.Geo.join(p.block(8.4, 5.2, .1, "steel", z=1.6 + i * .52) for i in range(18))
    g += k.Geo.join(k.cyl(.26, 10.2, .1, 8, "copper").at(-3.2 + i * 1.6, 0, .6) for i in range(5))
    g += p.fan_frame(3.7, 1.0, "graphite", 4, 30).at(0, -3.3, 5.8) + p.sign("CENTRAL PROCESSING", 6.4, .7, "graphite", "silk").at(0, -3.95, 10.4)
    env.add("far_hall", g.at(x, y, 0))
    env.spin("fan_hall", p.rotor(3.6, 9, "putty_dark"), (x, y - 3.4, 5.8))
    env.mark("light_hall", (x, y - 5.5, .8))


def card(w, h, seed):
    """Expansion card as a tower block."""
    q = e.random.Random(seed)
    g = p.block(w, .3, h, "pcb_green") + p.block(.3, .8, h + .8, "steel", x=-w / 2) + p.block(w * .8, .5, .3, "gold_pin", z=-.05)
    for _ in range(8):
        cw, ch = q.uniform(.14, .32) * w, q.uniform(.08, .2) * h
        cx, cz = q.uniform(-.34, .34) * w, q.uniform(.12, .8) * h
        g += p.block(cw, .3, ch, "graphite", x=cx, y=-.28, z=cz)
        for i in range(4):
            g += p.q(cw * .16, ch * .2, q.choice(("window", "shade", "window")), cx + (i % 2 - .5) * cw * .46, cz + (.3 + .4 * (i // 2)) * ch, -.43, .04)
    return g


def lane(y):
    """Middle of the data bus on its way out of town."""
    return -2.4 - (y - 10) * .13


def skyline(env):
    """Three rows of towers in deepening fog, parted where the bus leaves the city."""
    r = env.rng
    for i, (w, h) in enumerate(((6, 9.0), (8, 12), (5, 15))):
        env.master(f"card_{i}", card(w, h, i))
    lit = k.Geo.join(p.q(.3, .3, "window", -2.4 + i * .8, .32, -2.0, .03) for i in range(7))
    env.master("sink", p.heatsink(6.0, 4.0, 5.2, 11, "steel", .7) + lit)
    # depth from and to, half width of the row, spacing, half width of the gap for the bus, scale from and to, what stands there.
    # Roofs stay low enough to show against the sky under the top bar.
    rows = ((29, 34, 32, 3.3, 3.2, .7, 1.05, ("sink", "cap_d", "cap_b", "cap_d", "coil", "chip_b")), (43, 50, 44, 3.7, 4.0, .42, .8, ("card_0", "sink", "card_1", "cap_d", "card_0")),
            (62, 72, 60, 3.4, 4.6, .42, .86, ("card_1", "card_2", "card_1", "card_0", "card_2")))
    for near, far, half, step, gap, small, big, names in rows:
        for i in range(int(2 * half / step)):
            x, y = 1 - half + i * step + r.uniform(-.8, .8), r.uniform(near, far)
            if abs(x - lane(y)) < gap or (near < 40 and abs(x - 10.5) < 7.5):
                continue
            env.put(names[(i + r.randrange(2)) % len(names)], (x, y, 0), (0, 0, r.uniform(-14, 14)), r.uniform(small, big))
    env.add("far_bridge", *[p.cable((-44, 39 + i * .5, 9.0 - i * .3), (46, 42 + i * .5, 10.5 - i * .3), .13, 3.6 + i * .25, m, 4, 16) for i, m in enumerate(("oxblood", "graphite", "yellowed", "graphite"))])
    for x, y, tilt in ((-13, 48, -16), (3.5, 52, 11)):
        env.node(f"shaft_{'ab'[x > 0]}", p.shaft(26, .35, 2.6), (x, y, 7), (180, tilt, 0))


def foreground(env):
    left = p.heatsink(.55, .5, 2.2, 6, "graphite", .1).rz(20).at(-.16, 0, -1.75)
    env.node("near_L_low", p.capacitor(.17, .62, "teal", seg=12).at(.12, -.1, -1.5) + p.capacitor(.12, .4, "oxblood", seg=10).at(.36, 0, -1.5), (0, 0, 0))
    env.node("near_L", left, (0, 0, 0))
    right = p.capacitor(.24, 1.5, "graphite", seg=14).rot(0, -4, 0).at(.06, 0, -1.5)
    env.node("near_R_low", p.capacitor(.15, .8, "oxblood", seg=12).at(-.2, -.1, -1.5), (0, 0, 0))
    env.node("near_R", right, (0, 0, 0))
    top = p.cable((-3.6, 0, .16), (1.1, 0, .34), .02, .3, "graphite", 6, 14) + p.cable((-.6, .1, .32), (3.6, .1, .12), .014, .26, "oxblood", 6, 14)
    env.node("near_T", top, (0, 0, 0))


def build():
    env = e.Env("motherboard", 5)
    env.add("floor", e.sheet(-68, 72, -22, 98, 56, 48, lambda x, y: 0.0, "soil"))
    roads(env)
    crime_scene(env)
    checkpoint(env)
    district(env)
    cooler(env)
    skyline(env)
    foreground(env)
    return env


if __name__ == "__main__":
    e.main(build)
