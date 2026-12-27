"""THE MAINFRAME: a cathedral with a terminal where the altar goes. It kept a chair for you."""
import math
import random

import kit as k

from models import _common as c

SHOT = dict(az=20, el=5, lens=58)
Z0 = .34                                                 # top of the steps


def build():
    m = k.Model("mainframe_core", "boss")
    body = m.part("body", (0, .3, .4))
    body.add(_nave(), _rose(), _console(), _aisles(), _buttresses(), _apse())
    m.part("leg_steps", (0, 0, 0)).add(_steps(), _votives())
    _screen(m)
    _reels(m)
    _arms(m)
    m.part("leg_chair", (.82, -1.86, 0)).add(_chair())
    m.marker("fx_cast", (0, -1.2, 2.4))
    m.marker("fx_hit", (0, -.6, 2.3))
    return m


# ---------------------------------------------------------------- masonry
def lancet(w, z0, zs, n=7, f=1.0):
    """Pointed arch: straight sides to zs, then two arcs. CCW from the bottom left."""
    right = [(-w / 2 + w * math.cos(math.radians(a)), zs + w * math.sin(math.radians(a)) * f) for a in c.spread(0, 60, n)]
    left = [(-x, z) for x, z in reversed(right[:-1])]
    return [(-w / 2, z0), (w / 2, z0)] + right + left


def rib(w, z0, zs, y, size=(.10, .16), mat="bone", n=7, f=1.0):
    """Moulding that follows an arch."""
    pts = lancet(w, z0, zs, n, f)
    path = [(x, y, z) for x, z in pts[1:] + pts[:1]]
    return k.sweep(k.rect2(size[0], size[1], min(size) * .22, 2), path, mat, up=(0, -1, 0), sharp=35)


def window(w, z0, zs, y, dx, dz, r, seed, dens=.62, mats=("led_red", "oxblood", "oxblood", "graphite", "led_red")):
    """Black glass lancet with rows of lamps for stained glass."""
    rng = random.Random(seed)
    g = k.slab(lancet(w, z0, zs, 5), .02, 0, mat="black_glass", back=False).at(0, y, 0)
    top = zs + w * .866
    for j in range(int((top - z0) / dz)):
        z = z0 + dz * (j + .6)
        half = w / 2 if z < zs else w * math.cos(math.asin(min(1, (z - zs) / w))) - w / 2
        n = int((half - r) / dx)
        for i in range(-n, n + 1):
            if rng.random() < dens:
                g += k.disc(r, rng.choice(mats), 6, .0225).at(i * dx, y, z)
    return g


def spire(h, r=.12, lamp="led_red"):
    """Pinnacle on z=0 with an aircraft warning lamp."""
    g = k.lathe([(r * .9, 0), (r * 1.15, h * .06), (r * 1.15, h * .12), (r * .72, h * .16), (r * .66, h * .30), (r * .80, h * .33), (r * .80, h * .37), (r * .42, h * .42), (r * .10, h * .93), (0, h * .94)], 8, "bone", sharp=25, edge=(1, 2, 6))
    return g + k.sphere(r * .22, 10, 7, lamp).at(0, 0, h * .97)


def _nave():
    w, zs = 1.66, 2.98
    g = k.slab(lancet(w, Z0, zs, 8), 1.30, .03, mat="bone").at(0, .95, 0)
    y = -.35
    g += k.slab(lancet(w - .20, Z0, zs, 8), .03, 0, mat="black_glass", back=False).at(0, y, 0)
    g += rib(w - .06, Z0, zs, y - .03, (.13, .24)) + rib(w - .32, Z0 + .9, zs + .02, y - .03, (.055, .12), "dark_steel") + rib(w - .44, Z0 + .9, zs + .03, y - .02, (.035, .08), "brass")
    for s in (-1, 1):                                    # clustered pilasters, and capitals made of terminal strips
        for x, r in ((.86, .055), (.965, .040)):
            g += k.cyl(r, zs - Z0, .01, 12, "bone").at(s * x, y - .02, Z0) + k.cyl(r * 1.6, .09, .012, 12, "putty_dark").at(s * x, y - .02, Z0)
            g += k.lathe([(r, 0), (r * 1.3, .03), (r * 1.9, .10), (r * 1.9, .14)], 12, "bone", sharp=40, edge=(2,)).at(s * x, y - .02, zs - .12)
    g += spire(.52, .13).at(0, .02, zs + w * .866 - .10)
    for s in (-1, 1):                                    # crockets climbing the gable: hooked pins
        for a in (12, 26, 40, 52):
            x, z = -w / 2 + w * math.cos(math.radians(a)), zs + w * math.sin(math.radians(a))
            hook = k.claw(.15, .032, 70, "brass", 6).aim((math.cos(math.radians(a)), 0, math.sin(math.radians(a)))).at(x, -.02, z)
            g += hook if s > 0 else hook.mirror()
    return g + _roof(w, zs)


def _roof(w, zs):
    """The flank is what a visitor sees first: vault ribs, dormers for the night shift, and a crest along the ridge."""
    g = k.Geo()
    for y in (.06, .36, .66, .92):
        g += rib(w + .05, 2.30, zs, y, (.075, .060), "putty_dark", 6)
    for y in (.21, .51, .79):
        g += k.lathe([(.030, 0), (.030, .03), (.012, .05), (.012, .13), (.026, .155), (.012, .18), (0, .235)], 7, "brass", sharp=40).at(0, y, zs + w * .866 - .015)
        a = math.radians(27)
        x, z = -w / 2 + w * math.cos(a), zs + w * math.sin(a)
        dormer = k.slab(lancet(.19, -.06, .10, 4), .40, .012, seg=1, mat="bone").at(0, .40, 0) + k.slab(lancet(.125, -.02, .10, 4), .006, 0, mat="black_glass", back=False) + k.disc(.026, "led_red", 10, .0075).at(0, 0, .065) + k.disc(.013, "led_amber", 8, .0075).at(0, 0, .015)
        g += dormer.face("left").at(x + .075, y, z - .05).both()
    return g + k.box(.06, 1.24, .035, .010, 1, "putty_dark").at(0, .33, zs + w * .866 - .012)


def _rose():
    """Rose window of status lamps. Most of them are for systems that have been switched off."""
    at, r, y = (0, 0, 3.42), .40, -.385
    g = k.slab(k.circle2(r, 36), .02, 0, mat="black_glass", back=False).at(0, y, at[2]) + k.torus(r, .040, 40, 8, "bone").stand("front").at(0, y - .01, at[2]) + k.torus(r * .40, .018, 24, 6, "brass").stand("front").at(0, y - .02, at[2])
    petal = k.torus(r * .21, .012, 12, 5, "bone").stand("front").at(0, y - .015, r * .69)
    g += k.ring(petal, 10, "y").at(0, 0, at[2]) + k.ring(k.box(.016, .03, r * .16, .003, 1, "bone").at(0, y - .01, r * .47), 10, "y", 18).at(0, 0, at[2])
    lamps = ["led_red", "led_amber", "led_red", "oxblood", "led_red", "led_amber", "led_red", "oxblood", "led_red", "led_red"]
    for i, mat in enumerate(lamps):
        a = math.radians(36 * i)
        g += k.dome(r * .13, .03, 12, 3, mat, base=False).stand("front").at(math.sin(a) * r * .69, y - .02, at[2] + math.cos(a) * r * .69)
    g += k.ring(k.disc(.016, "led_red", 7, .023).at(0, y, r * .92), 20, "y", 9).at(0, 0, at[2])
    return g + k.dome(r * .27, .06, 20, 4, "led_white", base=False).stand("front").at(0, y - .02, at[2]) + k.quad(r * .30, .010, "graphite", 0, 0, .084).at(0, y, at[2]) + k.quad(.010, r * .30, "graphite", 0, 0, .084).at(0, y, at[2])


def _screen(m):
    """The altarpiece."""
    y, z = -.42, 2.30
    g = k.crt(1.30, 1.06, .52, "bone", "screen_amber", "graphite", .8, controls=False, vent=False, chin=.10, r=.05).at(0, y, z)
    m.parts["body"].add(g.without("screen"), k.led(.020, "led_green").at(.52, y, z - .485), k.quad(.20, .020, "graphite", -.46, z - .485).at(0, y, 0))
    s = g.only("screen")
    m.part("screen_face", tuple(sum(s.bounds()) / 2), "body").add(s)
    m.face("screen_face", "yn")


def _console():
    """The operator's desk. The question is set in brass because it was always going to be asked again."""
    y0, y1 = -.40, -1.16
    top = lambda y: 1.30 + (y - y0) * .30                # sloped desk surface
    g = k.hull([(x, y, z) for x in (-.86, .86) for y, z in ((y0, Z0), (y1 + .20, Z0), (y1, .98), (y1, top(y1)), (y0, top(y0)))], .03, 2, "bone")
    g += k.box(1.50, .06, .50, .02, 2, "black_glass").rot(x=-13).at(0, y1 + .085, .66) + c.lamps(17, 4, .078, .070, .016, ("led_red", "oxblood", "oxblood", "led_red", "led_amber"), 7).rot(x=-13).at(0, y1 + .052, .70)
    g += k.text("ARE YOU STILL THERE", .108, .010, "bone").at(0, -.400, 1.545)
    g += k.box(1.42, .05, .16, .012, 2, "black_glass").at(0, -.375, 1.545)
    slope = math.degrees(math.atan(.30))
    desk = k.Geo()
    for i, (ch, x, mat) in enumerate((("Y", -.24, "orange"), ("N", .24, "bone"))):
        desk += k.box(.40, .40, .03, .02, 2, "black_glass").at(x, -.02, .015) + k.keycap(None, .34, mat=mat, h=.15).at(x, -.02, .02) + k.text(ch, .125, .008, "paper" if ch == "Y" else "graphite").rot(x=-24).at(x, -.146, .088) + k.print_text(ch, .13, "paper" if ch == "Y" else "graphite").face("top").at(x, -.003, .1716)
    rng = random.Random(5)
    for i in range(3):                                   # the rest of the keyboard, for people who had time to type
        for j in range(4):
            for s in (-1, 1):
                desk += k.box(.085, .085, .05, .016, 1, "keycap" if rng.random() < .8 else "keycap_dark", taper=(.76, .76)).at(s * (.53 + i * .098), .135 - j * .098, .03)
    g += desk.rot(x=slope).at(0, (y0 + y1) / 2, (top(y0) + top(y1)) / 2 + .012)
    mug = k.lathe([(.050, 0), (.055, .01), (.055, .125), (.047, .125), (.044, .02)], 16, "bone", sharp=40) + k.torus(.034, .009, 12, 6, "bone", 200).rz(-100).rx(90).at(.062, 0, .065) + k.disc(.045, "toner", 14).face("top").at(0, 0, .10)
    return g + mug.rz(-30).at(.70, -.52, 1.265)


def _aisles():
    """Side towers: tape storage below, prayers above."""
    g = k.Geo()
    for s in (-1, 1):
        x, w, zs = s * 1.36, .74, 2.42
        t = k.slab(lancet(w, Z0, zs, 6), .92, .025, mat="bone").at(0, .82, 0) + rib(w - .04, Z0, zs, -.12, (.085, .16)) + rib(w - .20, 1.24, zs - .02, -.115, (.03, .07), "brass")
        t += k.slab(lancet(w - .16, 1.22, zs - .04, 6), .03, 0, mat="black_glass", back=False).at(0, -.10, 0)
        t += k.slab(k.rect2(w - .16, .74, .03, 2), .03, .004, mat="black_glass", back=False).at(0, -.10, .78) + c.lamps(8, 9, .066, .070, .015, seed=11 + s).at(0, -.13, .78)
        t += k.label(.26, .085, "TAPE", lines=0, seed=2).at(0, -.135, 1.205) + spire(.52, .10).at(0, .06, zs + w * .866 - .07)
        for a in (16, 36):
            for q in (-1, 1):
                xx, zz = -w / 2 + w * math.cos(math.radians(a)), zs + w * math.sin(math.radians(a))
                hook = k.claw(.10, .022, 70, "brass", 6).aim((math.cos(math.radians(a)), 0, math.sin(math.radians(a)))).at(xx, .02, zz)
                t += hook if q > 0 else hook.mirror()
        t += rib(w + .035, 1.9, zs, .30, (.050, .045), "putty_dark", 5) + rib(w + .035, 1.9, zs, .60, (.050, .045), "putty_dark", 5)
        side = k.vents(.44, .60, 9, "bone").at(0, 0, 1.75) + k.label(.30, .20, "BLOCK A" if s > 0 else "BLOCK B", bar="oxblood", lines=2, seed=3).at(-.06, 0, 1.12)
        t += side.face("left" if s > 0 else "right").at(s * w / 2, .42, 0)
        g += t.at(x, 0, 0)
        x, w, zs = s * 2.06, .54, 1.52                    # outer chapels
        q = k.slab(lancet(w, Z0, zs, 5), .66, .02, mat="putty").at(0, .70, 0) + rib(w - .03, Z0, zs, .03, (.065, .12), "bone", 5)
        q += window(w - .14, Z0 + .14, zs - .03, .045, .058, .066, .0145, 21 + s) + spire(.40, .075, "led_amber").at(0, .16, zs + w * .866 - .05)
        q += (window(.40, .62, 1.30, 0, .058, .066, .0145, 31 + s)).face("left" if s > 0 else "right").at(s * w / 2, .37, 0)
        g += q.at(x, 0, 0)
    return g


def _buttresses():
    """Flying buttresses, and the cable that actually holds everything together."""
    g = k.Geo()
    for s in (-1, 1):
        for y in (.18, .62):
            path = [(s * (2.10 - 1.28 * f), y, 1.86 + 1.55 * math.sin(math.radians(90 * f)) * (.55 + .45 * f)) for f in c.spread(0, 1, 9)]
            g += k.sweep(k.rect2(.075, .15, .015, 1), path, "bone", up=(0, 0, 1), sharp=35)
        for i, (a, b, sag, mat) in enumerate((((.90, -.24, 3.02), (1.36, -.16, 2.96), .16, "oxblood"), ((1.42, -.16, 2.92), (2.06, -.02, 1.98), .10, "graphite"), ((.92, -.20, 2.92), (1.32, -.16, 2.80), .26, "graphite"))):
            g += k.cable((s * a[0], a[1], a[2]), (s * b[0], b[1], b[2]), .020, sag, mat=mat, seg=6, n=9)
    return g


def _apse():
    """Round the back it is all doors, breakers and forty years of cable."""
    g = k.Geo()
    for i, x in enumerate((-.40, .40)):
        g += k.slab(k.rect2(.70, 2.10, .03, 2), .03, .008, mat="putty").face("back").at(x, .95, 1.62) + k.vents(.46, .52, 8, "putty").face("back").at(x, .98, 2.10)
        g += k.handle(.22, .06, .014).ry(90).face("back").at(x * .22, .98, 1.50)
    g += k.label(.50, .34, "DO NOT TOUCH", bar="oxblood", lines=3).face("back").rot(y=3).at(.40, .981, 1.42)
    for i in range(7):
        x = -.75 + i * .25
        g += k.cable((x, .96, .62), (x * 1.5, 1.42, .04 + .02 * (i % 2)), .034, a_dir=(0, .30, 0), b_dir=(-x * .2, -.22, .16), mat=("graphite", "oxblood", "graphite", "yellowed", "graphite", "teal", "graphite")[i], seg=7, n=9)
    return g


def _steps():
    g = k.box(4.96, 2.62, .17, .03, 2, "black_glass").at(0, -.16, .085) + k.box(4.62, 2.16, .17, .03, 2, "black_glass").at(0, -.02, .255)
    for z, y, w in ((.172, -1.472, 4.9), (.342, -1.102, 4.56)):
        g += k.box(w, .018, .022, .004, 1, "brass").at(0, y + .012, z - .012)
    g += k.print_text("JOB 1   STARTED 1961   RUNNING", .085, "yellowed", "mono").at(-1.15, -1.4712, .080)
    return g


def _votives():
    """One lamp for everybody it backed up. A few have gone out."""
    g, rng = k.Geo(), random.Random(9)
    spots = [(x, -1.20 + rng.uniform(-.03, .03), .34 - .17) for x in c.spread(-2.30, -.25, 13)] + [(x, -1.20 + rng.uniform(-.03, .03), .17) for x in c.spread(1.45, 2.32, 6)]
    spots += [(x, -.86 + rng.uniform(-.04, .04), .34) for x in c.spread(-2.12, -1.05, 7)] + [(x, -.86 + rng.uniform(-.04, .04), .34) for x in c.spread(1.10, 2.12, 7)]
    spots += [(x, -.66 + rng.uniform(-.04, .04), .34) for x in c.spread(-2.05, -1.15, 5)] + [(x, -.66 + rng.uniform(-.04, .04), .34) for x in c.spread(1.18, 2.05, 5)]
    for i, (x, y, z) in enumerate(spots):
        h, lit = rng.uniform(.05, .13), rng.random() < .84
        cup = k.lathe([(.034, 0), (.040, .008), (.040, h), (.030, h), (.030, h - .012)], 9, "bone" if i % 4 else "brass", sharp=40)
        flame = k.lathe([(.012, 0), (.021, .022), (.012, .050), (0, .072)], 7, "led_amber", sharp=80) if lit else k.cyl(.004, .025, 0, 5, "graphite")
        g += (cup + flame.at(0, 0, h - .006)).at(x, y, z)
    return g


def _reels(m):
    """It is still turning the tapes, in case."""
    n = 0
    for s in (-1, 1):
        for z, r, fill in ((2.38, .235, .80 if s > 0 else .52), (1.72, .235, .50 if s > 0 else .84)):
            n += 1
            m.part(f"reel_{n}", (s * 1.36, -.135, z), "body").add_local(k.tape_reel(r, .05, fill, "bone" if n % 3 else "steel", "oxblood", 3))
        x = s * 1.36
        m.parts["body"].add(k.box(.012, .035, .66, 0, 1, "toner").at(x + .195, -.165, 2.05), k.box(.10, .05, .07, .01, 1, "steel").at(x + .19, -.16, 2.05), k.cyl(.02, .05, .003, 10, "brass").stand("front").at(x + .165, -.135, 1.99))


def _arms(m):
    """Long, careful arms. One keeps a hand on the back of the chair. The other is open."""
    sh, el, wr = (1.74, -.10, 2.28), (2.26, -.98, 1.70), (1.24, -1.56, 1.30)
    a = m.part("arm_L", sh, "body")
    a.add(k.joint(.15, .26, "graphite", "brass", "y").at(*sh), c.arm([sh, el, wr], 1, .080, "open", .30, "bone", "putty_dark", "bone", "brass", aim=(-.72, -.50, -.34), style="tube", joint="graphite"))
    sh, el, wr = (-1.74, -.10, 2.28), (-2.34, -1.00, 1.62), (-1.28, -1.52, 1.42)
    b = m.part("arm_R", sh, "body")
    b.add(k.joint(.15, .26, "graphite", "brass", "y").at(*sh), c.arm([sh, el, wr], -1, .080, "open", .30, "bone", "putty_dark", "bone", "brass", aim=(.92, .02, .18), roll=180, style="tube", joint="graphite"))


def _chair():
    """Half turned, the way somebody leaves a chair when they mean to come straight back."""
    cardigan = k.lumpy(k.slab(k.round2([(-.27, -.30), (-.10, -.36), (.12, -.30), (.28, -.34), (.27, .03), (-.27, .03)], .03, 2), .03, .012, mat="lavender"), .016, 9, 2).face("back").rot(x=-9).at(0, .345, 1.14)
    fold = k.lumpy(k.box(.55, .15, .04, .018, 2, "lavender"), .012, 9, 3).at(0, .30, 1.155)
    return (c.chair("oxblood", "graphite") + cardigan + fold).rz(146).at(.82, -1.86, 0)
