"""THE BLACK MARKET: a night market in a decommissioned rack. Every shelf is a street, every lamp is somebody's shop."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import envkit as e  # noqa: E402
import envparts as p  # noqa: E402
import kit as k  # noqa: E402


def rail(h=16.0):
    """Rack upright with its square holes: the pillars of the market."""
    g = p.block(.9, .5, h, "dark_steel", r=.03) + p.block(.2, .9, h, "dark_steel", x=-.36, y=.4)
    return g + k.Geo.join(p.q(.3, .26, "shade", .1, .5 + i * .62, -.25) for i in range(int(h / .62) - 1))


def goods(kind, w, seed):
    r = e.random.Random(seed)
    g = k.Geo()
    if kind == "ram":  # sold by the kilo, standing in crates like vegetables
        for i in range(3):
            x = (i - 1) * w * .3
            g += p.crate(w * .27, .6, .26, ("teal", "oxblood", "card_stock")[i]).at(x, 0, 0)
            g += k.Geo.join(p.block(.03, .44, .22, ("pcb_green", "pcb_navy", "pcb_green")[i], x=x - w * .1 + j * .075, z=.14) for j in range(int(w * .2 / .075)))
        g += p.sign("", .5, .3, "paper", "graphite", lines=["1 KILO", "9 SCRAP"]).rx(-10).at(w * .06, -.28, .52)
    elif kind == "phones":
        for i in range(9):
            g += p.block(.2, .03, .36, r.choice(("graphite", "bone", "teal", "oxblood")), x=(i - 4) * w * .1, y=r.uniform(-.1, .1)).rx(-24) \
                + p.q(.16, .22, r.choice(("shade", "window_cold", "shade")), 0, .2, -.02).at((i - 4) * w * .1, 0, 0).rx(-24)
    elif kind == "cases":
        for i in range(4):
            g += p.case(.42, .5, .62, seed=i).rz(r.uniform(-16, 16)).at((i - 1.5) * w * .22, .05, 0)
        g += p.crt(.62, .54, "window").at(.1, .05, .62)
    elif kind == "pan":  # hot chips, literally
        g += k.lathe([(.5, 0), (.62, .16), (.58, .16), (.46, .03)], 14, "dark_steel").at(-w * .18, 0, .1) + p.block(.5, .5, .1, "graphite", x=-w * .18)
        g += k.Geo.join(p.block(.14, .1, .04, "graphite", x=-w * .18 + r.uniform(-.3, .3), y=r.uniform(-.28, .28), z=.16 + r.uniform(0, .05)).rz(r.uniform(-12, 12)) for _ in range(9))
        g += p.sign("", .9, .42, "paper", "oxblood", lines=["HOT CHIPS"]).at(w * .24, -.1, .3) + p.block(.4, .3, .2, "steel", x=w * .24, y=.1)
    return g


def stall(w, seed, kind, cloth, sign, lamps=1):
    d, h = 1.5, 2.7
    g = k.Geo.join(p.block(.09, .09, h + (.25 if y > 0 else 0), "rust", x=x * w / 2, y=y * d / 2) for x in (-1, 1) for y in (-1, 1))
    g += p.block(w, d * .8, .08, "card_stock", z=.95) + p.block(w * .98, .06, .9, ("tarp", "oxblood", "cloth_dark")[seed % 3], y=-d * .38, z=.04) + rows_of_print(w)
    g += p.awning(w * 1.12, d * 1.25, .6, cloth, 7).at(0, d * .55, h + .28) + goods(kind, w, seed).at(0, -.1, 1.03)
    g += p.block(w, .05, 1.5, "cloth_dark", y=d * .48, z=1.0) + p.block(w * .9, .4, .05, "card_stock", y=d * .3, z=1.9)
    r = e.random.Random(seed + 40)
    g += k.Geo.join(p.block(r.uniform(.16, .4), .26, r.uniform(.15, .38), r.choice(("case", "graphite", "card_stock", "teal", "putty_dark")), x=(i - 2.5) * w * .15, y=d * .3, z=1.95) for i in range(6))
    if sign:
        g += p.sign(sign, w * .8, .42, "sepia", "bone", "rust").at(0, -d * .74, h - .52)
    return g


def rows_of_print(w):
    return p.q(w * .5, .3, "paper", -w * .1, .55, -.6, .03) + k.Geo.join(p.q(w * .36, .03, "graphite", -w * .12, .64 - i * .08, -.6, .04) for i in range(3))


def bulb_line(env, a, b, sag, n):
    pts = k.sag_pts(a, b, sag, n)
    env.add("set_strings", k.tube(pts, .022, 3, "rubber", sub=0))
    for q in pts[1:-1]:
        env.put("bulb", tuple(q), (0, 0, env.rng.uniform(0, 90)), env.rng.uniform(.85, 1.2))


def lane(y):
    """Middle of the alley. It runs away in the gap between the two sides of the fight."""
    return -2.1 - (y - 10) * .165


def deck(x0, x1, y, z, deep):
    """One shelf of the rack, with its front rail."""
    w, x = x1 - x0, (x0 + x1) / 2
    return p.block(w, deep, .2, "dark_steel", x=x, y=y + deep / 2, z=z) + p.block(w, .14, .42, "rust", x=x, y=y, z=z - .1) \
        + k.Geo.join(p.q(.2, .2, "shade", x0 + .7 + i * 1.3, z + .11, y - .07) for i in range(int(w / 1.3)))


def shelves(env):
    """The rack itself: streets stacked on streets."""
    env.master("rail", rail())
    for x, y in ((-10.8, 7.4), (13.8, 7.4), (-11.4, 17), (12.4, 17), (-14, 26), (6.5, 26), (17, 26), (-25, 26), (28, 26)):
        env.put("rail", (x, y, 0))
    r = env.rng
    # The first deck opens over the alley, with a gangplank across.
    for x0, x1 in ((-30, lane(12) - 2.5), (lane(12) + 2.7, 32)):
        env.add("set_decks", deck(x0, x1, 12.0, 4.5, 8.0))
        for i in range(int((x1 - x0) / 2.9)):
            env.put(r.choice(("shop_a", "shop_b", "shop_c")), (x0 + 1.6 + i * 2.9, 12.9 + r.uniform(0, .5), 4.7), (0, 0, r.uniform(-7, 7)), r.uniform(.72, .9))
    env.add("set_decks", p.block(5.6, .8, .1, "card_stock", x=lane(16), y=16, z=4.62), p.cable((lane(16) - 2.8, 15.6, 5.5), (lane(16) + 2.8, 15.6, 5.5), .03, .3, "sepia", 4, 8))
    # The far wall: three more streets, each with its own lights.
    for i in range(5):
        env.master(f"booth_{i}", p.booth(i))
    for level in range(4):
        y, z = 27.0 + level * .5, level * 2.95
        if level:
            env.add("far_decks", deck(-32, 34, y - 1.4, z - .2, 5.0))
        for i in range(26):
            x = -31 + i * 2.5 + r.uniform(-.3, .3)
            if (level == 0 and abs(x - lane(y)) < 1.6) or r.random() < .1:
                continue
            env.put(f"booth_{r.randrange(5)}", (x, y + r.uniform(-.2, .3), z), (0, 0, r.uniform(-8, 8)), r.uniform(.88, 1.05))
    lx = lane(12) - 3.0  # a ladder between the streets
    env.add("set_decks", (k.Geo.join(k.tube([(s * .3, 0, 0), (s * .3, 0, 5.4)], .045, 5, "steel", 0) for s in (-1, 1)) + k.Geo.join(p.block(.6, .05, .05, "steel", z=.35 + i * .42) for i in range(12))).rx(-9).at(lx, 11.3, 0))


def street(env):
    env.master("shop_a", stall(2.8, 1, "ram", ("tarp", "bone"), None) + p.lantern(.2).at(.7, -.9, 2.5))
    env.master("shop_b", stall(3.0, 2, "cases", ("oxblood", "card_stock"), None) + p.lantern(.2).at(-.8, -.9, 2.5))
    env.master("shop_c", stall(2.6, 3, "phones", ("cloth_dark", "yellowed"), None) + p.lantern(.2).at(.1, -.9, 2.5))
    front = [(-7.6, 6.4, 26, stall(3.3, 1, "ram", ("tarp", "bone"), "CHIPS BY WEIGHT")), (-6.7, 10.9, 24, stall(3.0, 6, "pan", ("oxblood", "bone"), "NO RECEIPTS")),
             (4.3, 9.8, -9, stall(3.6, 2, "cases", ("tarp", "card_stock"), "FELL OFF A SERVER")), (9.6, 7.0, -24, stall(3.4, 5, "phones", ("oxblood", "yellowed"), "KEYS CUT, KEYS GUESSED"))]
    for i, (x, y, rz, g) in enumerate(front):
        env.add("set_stalls", g.rz(rz).at(x, y, 0))
        a = math.radians(rz)
        env.node(f"sway_lamp_{i}", p.lamp(.36, .55, "graphite", "window"), (x + math.sin(a) * .75, y - math.cos(a) * .75, 2.9))
        env.mark("light_stall", (x + math.sin(a) * .9, y - math.cos(a) * .9, 1.95))
    # Both sides of the alley face each other across it.
    for y, s, n in ((14.2, -1, "shop_c"), (14.8, 1, "shop_a"), (18.4, -1, "shop_b"), (19.0, 1, "shop_c"), (22.4, -1, "shop_a"), (23.0, 1, "shop_b")):
        env.put(n, (lane(y) + s * 3.1, y, 0), (0, 0, -s * 52))
    for x, y, rz, n in ((9.0, 14.5, -6, "shop_a"), (13.4, 12.4, -20, "shop_c"), (-14.0, 9.8, 30, "shop_c"), (18.2, 10.4, -28, "shop_b")):
        env.put(n, (x, y, 0), (0, 0, rz))
    for y in (13.4, 19.0, 25.0):
        env.mark("light_alley", (lane(y), y, 2.7))
    for i, y in enumerate((12.6, 16.4, 20.2, 24.0)):
        a, b = (lane(y) - 2.9, y, 3.5), (lane(y) + 2.9, y + .5, 3.6)
        env.add("set_strings", k.tube(k.sag_pts(a, b, .4, 7), .02, 3, "rubber", sub=0))
        for q in k.sag_pts(a, b, .4, 7)[1:-1:2]:
            env.put("lantern", tuple(q), (0, 0, env.rng.uniform(0, 60)), env.rng.uniform(.8, 1.15))
    bulb_line(env, (-10.6, 7.2, 4.3), (.6, 9.0, 4.4), .8, 14)
    bulb_line(env, (.6, 9.0, 4.4), (13.6, 7.2, 4.4), .95, 15)
    env.add("set_stalls", p.pole(4.5, .06, "rust").at(.6, 9.0, 0))


def shoppers(env):
    """Customers, seen from behind against the lamps."""
    for i, (cloak, head) in enumerate((("cloth_dark", "putty_dark"), ("tarp", "graphite"), ("graphite", "card_stock"))):
        env.master(f"figure_{i}", p.figure(cloak, head, i))
    for n, x, y, rz in ((0, -5.7, 9.0, 24), (1, lane(13) + 1.2, 13.0, -40), (2, lane(15) - 1.0, 15.4, 50), (0, lane(19) + .5, 18.6, -60), (1, lane(20) + 1.2, 19.4, -50), (2, lane(23) - .6, 23.0, 10), (1, 11.3, 5.9, -20), (0, 6.3, 8.3, 0)):
        env.put(f"figure_{n}", (x, y, 0), (0, 0, rz), env.rng.uniform(.92, 1.08))


def story(env):
    r = env.rng
    # Bags and crates that were never here.
    for x, y, rz, m in ((-9.0, 4.4, 12, "teal"), (-8.9, 4.5, -8, "oxblood"), (6.7, 5.3, 20, "card_stock"), (8.0, 4.9, -14, "tarp"), (12.2, 4.4, 8, "teal"), (-10.6, 4.0, 30, "card_stock")):
        env.add("set_story", p.crate(1.0, .8, .66, m).rz(rz).at(x, y, 0 if m != "oxblood" else .66))
    # The butcher: graphics cards on hooks.
    rack = p.block(3.0, .08, .08, "dark_steel", z=2.35) + p.block(.08, .08, 2.4, "dark_steel", x=-1.5) + p.block(.08, .08, 2.4, "dark_steel", x=1.5)
    for i, m in enumerate(("pcb_green", "pcb_navy", "oxblood", "pcb_green")):
        x = -1.05 + i * .7
        rack += k.tube([(x, 0, 2.4), (x, -.05, 2.24), (x + .05, 0, 2.14)], .02, 4, "steel", 2) + p.block(.5, .08, 1.15, m, x=x, z=1.0) + p.block(.44, .14, .9, "graphite", x=x, y=-.09, z=1.1)
        rack += k.disc(.17, "shade", 10, .17).at(x, 0, 1.75) + k.disc(.17, "shade", 10, .17).at(x, 0, 1.36) + p.q(.2, .13, "paper", x, .96, -.05, .05)
    env.add("set_story", rack.rz(-14).at(1.7, 7.7, 0))
    # A locked cage with one honest receipt in it.
    cage = p.block(1.1, 1.1, .1, "dark_steel") + p.block(1.1, 1.1, .08, "dark_steel", z=1.5) + k.Geo.join(p.block(.035, .035, 1.45, "steel", x=sx * .52 if a else (i - 3) * .17, y=(i - 3) * .17 if a else sx * .52, z=.06) for a in (0, 1) for sx in (-1, 1) for i in range(7))
    env.add("set_story", (cage + p.block(.5, .5, .5, "bone", z=.1) + k.quad(.3, .44, "paper", 0, 0, .01).rx(-70).at(0, 0, .64) + p.block(.2, .08, .24, "brass", y=-.58, z=.66)).rz(22).at(5.7, 6.9, 0))
    env.add("set_story", (p.sign("", 1.7, .8, "paper", "oxblood", "rust", lines=["NO CAMERAS", "NO QUESTIONS"]).at(0, 0, 1.2) + p.pole(1.6, .05, "rust").at(0, .08, 0)).rot(0, 5, 16).at(-5.3, 4.5, 0))
    for _ in range(26):
        env.put("litter", (r.uniform(-9, 12), r.uniform(-2.8, 7), .01), (0, 0, r.uniform(0, 360)), r.uniform(.6, 1.2))
    for i in range(7):
        x = -12 + i * 4.2
        env.add("set_strings", p.cable((x, 11.5, 4.6), (x + r.uniform(2, 5), 6 + r.uniform(0, 3), 5.4), .04, r.uniform(.7, 1.4), r.choice(("rubber", "oxblood", "ribbon")), 4, 9))
    env.mark("prop_ext_boombox", (8.0, 4.8, .66), (0, 0, -14), 1.7)
    env.mark("prop_ext_scope_instrument", (6.7, 5.3, .66), (0, 0, 20), 2.1)
    env.mark("steam", (-6.4, 10.0, 1.5))


def foreground(env):
    left = p.block(.34, .3, 3.2, "dark_steel", x=-.22, z=-1.7) + k.Geo.join(p.q(.12, .11, "shade", -.18, -1.4 + i * .27, -.15) for i in range(11))
    env.node("near_L_low", p.crate(.6, .5, .4, "oxblood").rz(24).at(.0, -.1, -1.55), (0, 0, 0))
    env.node("near_L", left, (0, 0, 0))
    right = p.block(.34, .3, 3.2, "dark_steel", x=.24, z=-1.7) + k.Geo.join(p.q(.12, .11, "shade", .2, -1.4 + i * .27, -.15) for i in range(11))
    right += p.block(.4, .04, .04, "rust", x=.0, y=-.1, z=.52) + p.lantern(.11).at(-.1, -.1, .52)
    env.node("near_R", right, (0, 0, 0))
    env.node("near_R_low", p.crate(.56, .46, .38, "tarp").rz(-22).at(.0, -.1, -1.52) + p.crate(.4, .34, .26, "card_stock").rz(8).at(.1, -.1, -1.14), (0, 0, 0))
    top = k.tube(k.sag_pts((-3.6, 0, .34), (3.6, 0, .3), .38, 16), .014, 4, "rubber", sub=0)
    top += k.Geo.join(k.sphere(.035, 7, 5, "window").at(q[0], q[1], q[2] - .05) for q in k.sag_pts((-3.6, 0, .34), (3.6, 0, .3), .38, 16)[2:-2:3])
    env.node("near_T", top, (0, 0, 0))


def build():
    env = e.Env("blackmarket", 17)
    env.master("bulb", k.sphere(.085, 8, 5, "window").at(0, 0, -.14) + p.block(.06, .06, .08, "graphite", z=-.08))
    env.master("lantern", p.lantern())
    env.master("litter", p.block(.22, .15, .015, "paper") + p.block(.16, .1, .03, "graphite", x=.3, y=.1))
    env.add("floor", e.sheet(-48, 50, -22, 50, 48, 36, lambda x, y: 0.0, "soil"))
    street(env)
    shelves(env)
    shoppers(env)
    story(env)
    foreground(env)
    return env


if __name__ == "__main__":
    e.main(build)
