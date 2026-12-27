"""PUNCHCARD ORACLE: do not fold, spindle or doubt. It already knows what you will play. It has it on file."""
import math
import random

import kit as k

from models import _common as c

SHOT = dict(az=24, el=7)
P = k.Pose(x=4, z=12, about=(0, 0, .2))
FACE = (0, -.215, 1.355)


def build():
    m = k.Model("punchcard_oracle", "enemy")
    m.part("body", (0, .02, .5), pose=P).add(_core(), _veil())
    m.part("leg_base", (0, 0, .06)).add(_base())
    _head(m)
    _prophecy(m)
    _stack(m)
    m.marker("fx_cast", P((-.2, -.7, 1.3)))
    m.marker("fx_hit", P((0, -.35, 1.0)))
    return m


def _core():
    return k.lathe([(.48, .09), (.43, .30), (.35, .70), (.25, 1.08), (.20, 1.20), (.10, 1.24)], 24, "toner", sharp=80)


def _base():
    return k.lathe([(.50, .055), (.535, .060), (.545, .075), (.535, .095), (.46, .10)], 36, "brass", sharp=50) + k.Geo.join(k.caster(.062, .022, "dark_steel").at(math.cos(a) * .42, math.sin(a) * .42, 0) for a in (math.tau * i / 5 for i in range(5)))


def _veil():
    """Eighty cards on wire rings, in the order things happened."""
    g, rng, n = k.Geo(), random.Random(2), 0
    rows = ((.185, .550, 15), (.330, .500, 14), (.490, .445, 13), (.645, .392, 11), (.795, .342, 10), (.935, .292, 9), (1.065, .245, 8))
    for j, (z, r, count) in enumerate(rows):
        g += k.torus(r - .008, .006, 36, 4, "brass").at(0, 0, z + .092)
        for i in range(count):
            n += 1
            a = 360 * (i + (.5 if j % 2 else 0)) / count
            w = math.tau * r / count * 1.13
            mat = "card_stock" if rng.random() < .72 else ("paper" if rng.random() < .55 else ("lavender" if rng.random() < .4 else "yellowed"))
            q = c.punch_card(w, .205, n, mat, 4, 9, dens=.34).rot(y=rng.uniform(-3, 3)).at(0, 0, -.10).rot(x=-15 + rng.uniform(-6, 3)).at(0, -r - (.010 if i % 2 else 0), z + .092)
            g += q.rz(a)
    return g


def _head(m):
    """There is somebody in there, or there is a very good index."""
    x, y, z = FACE
    h = m.part("head", (0, 0, 1.19), "body", pose=P)
    oval = lambda a, b: [(u * a, v * b) for u, v in k.circle2(1, 24)]
    hood = k.lathe([(.225, 1.150), (.255, 1.19), (.262, 1.32), (.250, 1.46), (.220, 1.535), (.10, 1.56), (0, 1.565)], 30, "toner", sharp=60)
    h.add(hood, k.slab(oval(.125, .150), .030, .008, [oval(.100, .124)], 1, "brass", False).at(x, y - .030, z), k.slab(oval(.104, .128), .035, 0, mat="black_glass", back=False).at(x, y, z))
    at = (x, y - .040, z + .008)
    m.part("eye_main", at, "head", pose=P).add((k.slab(k.round2([(-.078, 0), (0, -.048), (.078, 0), (0, .048)], .022, 4), .012, .004, mat="led_amber", back=False) + k.slab(k.round2([(0, -.040), (.012, 0), (0, .040), (-.012, 0)], .004, 2), .017, .002, mat="black_glass", back=False)).at(*at))
    # hair, or a curtain: cards parted by hand, leaving a gap at the front
    rng = random.Random(9)
    for j, (zz, half) in enumerate(((1.475, 128), (1.335, 118), (1.200, 132))):
        for i in range(8):
            q = c.punch_card(.175, .185, 200 + j * 10 + i, "card_stock" if rng.random() < .75 else "paper", 4, 8, dens=.34).at(0, 0, -.085).rot(x=-7 + rng.uniform(-4, 2)).at(0, -.272, zz + .075)
            h.add(q.rz(180 + (i - 3.5) * (half / 4 + 6)))
    for s in (-1, 1):
        h.add(c.punch_card(.115, .30, 300 + s, "yellowed", 7, 5, dens=.34).at(0, 0, -.14).rot(x=-6, y=-s * 5).rz(s * 40).at(s * .190, y - .010, 1.515))
    # hopper headdress: tomorrow, face down
    hop = k.box(.44, .20, .035, .010, 1, "graphite").at(0, .0, 1.565) + (k.slab(k.round2([(-.09, 0), (.09, 0), (.055, .30), (-.05, .30)], .018, 2), .016, .004, mat="bone").face("left").at(.215, .0, 1.575)).both()
    hop += k.box(.45, .018, .055, .005, 1, "brass").at(0, -.090, 1.600) + k.print_text("TOMORROW", .036, "graphite").at(0, -.0995, 1.600)
    h.add(hop)
    for i in range(13):
        h.add(k.slab(k.rect2(.385, .27, .004, 1), .007, 0, mat=("card_stock", "paper", "card_stock", "card_stock")[i % 4]).at(rng.uniform(-.008, .008), .078 - i * .0125, 1.735 + rng.uniform(-.012, .018) + i * .0025).rot(x=5, about=(0, 0, 1.6)))
    h.add(c.punch_card(.385, .27, 77, "card_stock", 7, 15, "SAME AS TODAY", dens=.24).at(0, -.0865, 1.768).rot(x=5, about=(0, 0, 1.6)))
    lamp = k.lathe([(.018, 0), (.022, .02), (.016, .03)], 10, "brass", sharp=50) + k.dome(.017, .03, 10, 4, "led_red").at(0, 0, .03)
    h.add(lamp.at(.190, -.02, 1.870), lamp.at(-.190, -.02, 1.870))


def _arm(m, name, pts):
    a = m.part(name, pts[0], "body", pose=P)
    a.add(k.limb(list(pts), .024, .85, "brass", "graphite", "brass"))
    return a


def _prophecy(m):
    """If you do it, it was right. If you do not, it will need a moment."""
    pts = ((-.20, -.05, 1.12), (-.52, -.20, .98), (-.40, -.56, 1.16))
    a = _arm(m, "arm_R", pts)
    a.add(k.hand(.115, "grip", "bone", "graphite").aim((.05, -.35, 1)).at(*pts[2]))
    card = c.punch_card(.56, .31, 77, "paper", 5, 17, None, .009, "black_glass", .30) + k.quad(.53, .070, "paper", 0, .112, .0102) + k.print_text("YOU WILL PLAY A CARD", .036, "oxblood").at(0, -.0100, .112)
    a.add(card.rot(x=-9, y=6, z=8).at(-.36, -.70, 1.36))


def _stack(m):
    """The alternatives."""
    pts = ((.20, -.05, 1.12), (.50, -.16, .90), (.47, -.52, .90))
    a = _arm(m, "arm_L", pts)
    a.add(k.hand(.115, "open", "bone", "graphite").mirror().rz(180).aim((0, -1, .08)).at(*pts[2]))
    rng = random.Random(5)
    for i in range(16):
        a.add(k.slab(k.rect2(.27, .15, .003, 1), .0095, 0, mat=("card_stock", "paper", "card_stock", "yellowed")[i % 4]).face("top").rz(rng.uniform(-7, 7)).at(.47 + rng.uniform(-.006, .006), -.64, .942 + i * .0097))
    a.add(k.box(.29, .025, .165, .006, 1, "oxblood").at(.47, -.64, 1.02), k.dome(.022, .02, 10, 3, "brass").at(.47, -.64, 1.098))
