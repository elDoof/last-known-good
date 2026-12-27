"""Dongle Dealer: opens its raincoat to show you forty dongles for things you already own."""
import math

import kit as k

SHOT = dict(az=22, el=7)
P = k.Pose(x=2, z=18, about=(0, 0, .5))
#        z     [(x, y) from the lapel out to the edge the hand is holding]
PANEL = ((.40, ((.15, -.07), (.29, -.13), (.45, -.17), (.60, -.25), (.72, -.37))),
         (.72, ((.15, -.08), (.31, -.13), (.48, -.17), (.65, -.25), (.79, -.38))),
         (1.02, ((.14, -.08), (.30, -.12), (.48, -.17), (.66, -.26), (.80, -.40))),
         (1.24, ((.13, -.07), (.27, -.10), (.44, -.15), (.61, -.25), (.75, -.39))),
         (1.40, ((.11, -.05), (.20, -.06), (.31, -.09), (.42, -.15), (.52, -.24))))


def build():
    m = k.Model("dongle_dealer", "enemy")
    m.part("body", (0, .02, .62), pose=P).add(_hub(), _coat_back(), _collar())
    _head(m)
    _side(m, "arm_L", 1)
    _side(m, "arm_R", -1)
    _legs(m)
    m.marker("fx_cast", P((0, -.6, 1.1)))
    m.marker("fx_hit", P((0, -.2, 1.1)))
    return m


# ---------------------------------------------------------------- coat
def drape(rows, mat, t=.018, lift=0.0, sub=3):
    """Cloth through rows of (x, y) points at rising heights, t thick, its visible side facing -Y."""
    out = []
    for z, pts in rows:
        line = [(q.x, q.y - lift) for q in k.curve_pts([(x, y, 0) for x, y in pts], sub)]
        out.append((line + [(x, y + t) for x, y in reversed(line)], (0, 0, z)))
    return k.loft(out, mat, sharp=75)


def on_panel(u, v):
    """Point and yaw on the open panel: u runs outwards 0-1, v upwards 0-1."""
    f = v * (len(PANEL) - 1)
    j = min(int(f), len(PANEL) - 2)
    f -= j
    q = u * 4
    i = min(int(q), 3)
    q -= i

    def at(i_):
        a, b = PANEL[j][1][i_], PANEL[j + 1][1][i_]
        return tuple(a[c] + (b[c] - a[c]) * f for c in (0, 1))
    a, b = at(i), at(i + 1)
    z = PANEL[j][0] + (PANEL[j + 1][0] - PANEL[j][0]) * f
    return (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q, z), math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


def _dongle(i):
    """Plug down, light on, purpose unclear."""
    c = ("graphite", "bone", "oxblood", "orange", "graphite", "lavender", "brass", "keycap")[i % 8]
    w, h = ((.050, .085), (.062, .060), (.044, .105), (.074, .070))[(i * 5 + i // 4) % 4]
    g = k.box(w, .030, h, .007, 1, c).at(0, -.018, 0) + k.box(.034, .014, .046, 0, 1, "steel").at(0, -.018, -h / 2 - .022) + k.Geo.join(k.quad(.007, .009, "black_glass", s * .008, -h / 2 - .022).at(0, -.0252, 0) for s in (-1, 1))
    g += k.box(.018, .006, .035, 0, 1, "sepia").at(0, -.010, h / 2 + .012)
    lamp = "led_amber" if i % 3 == 0 else "led_red" if i % 7 == 1 else None
    return g + (k.box(.011, .006, .011, 0, 1, lamp).at(0, -.034, h * .28) if lamp else k.quad(w * .6, h * .3, "label", 0, 0).at(0, -.0332, 0))


def _side(m, name, s):
    """Arm, coat panel and stock swing as one, so it can close up shop in a hurry."""
    turn = (lambda g: g) if s > 0 else (lambda g: g.mirror())
    sh, el, wr = (.17, .02, 1.36), (.46, .10, 1.26), (.755, -.30, 1.235)
    a = m.part(name, (s * sh[0], sh[1], sh[2]), "body", pose=P)
    g = drape(PANEL, "sepia") + drape([(z, [(x * .985 + .004, y) for x, y in pts]) for z, pts in PANEL], "teal", .006, .007)
    edge = [(pts[-1][0], pts[-1][1] - .002, z) for z, pts in PANEL]
    g += k.tube(edge, .013, 6, "sepia", 2) + k.tube([(x, y - .004, PANEL[0][0]) for x, y in PANEL[0][1]], .011, 6, "sepia", 2)
    n = 0 if s > 0 else 3
    for r, v in enumerate((.10, .335, .575, .785)):
        for c in range(5 if r < 3 else 4):
            p, yaw = on_panel(.14 + c * (.175 if r < 3 else .19), v)
            if (r, c, s) in ((1, 2, 1), (2, 0, -1)):
                continue
            g += _dongle(n).rot(y=((n * 37) % 9) - 4).rz(yaw).at(p[0], p[1] - .008, p[2])
            n += 1
        p0, p1 = on_panel(.05, v)[0], on_panel(.90, v)[0]
        mid = on_panel(.5, v)[0]
        g += k.tube([(q[0], q[1] - .012, q[2] + .052) for q in (p0, mid, p1)], .0055, 5, "graphite", 4)
    sleeve = k.segment(sh, el, .072, .062, "sepia", "tube") + k.sphere(.066, 12, 8, "sepia").at(*el) + k.sphere(.078, 12, 8, "sepia").at(*sh)
    d = tuple(wr[j] - el[j] for j in range(3))
    sleeve += k.lathe([(.060, 0), (.056, .16), (.072, .30), (.074, .36), (.050, .36)], 14, "sepia", edge=(2, 3), sharp=60).aim(d).at(*el) + k.cyl(.034, .44, 0, 10, "graphite").aim(d).at(*el)
    g = turn(g + sleeve)
    hand = k.hand(.13, "grip", "bone", "putty")
    a.add(g, (hand if s > 0 else hand.mirror()).rot(x=70, z=-s * 20).at(s * wr[0], wr[1] - .01, wr[2]))


def _coat_back():
    """The outside. Nothing to see."""
    rows = []
    for z, r, dy in ((.34, .33, .09), (.62, .29, .08), (.95, .245, .07), (1.20, .225, .06), (1.40, .185, .05), (1.47, .11, .05)):
        arc = [math.radians(-12 + 204 * i / 24) for i in range(25)]
        q = [r * (1 + .05 * math.sin(a * 9 + z * 4)) for a in arc]
        out = [(c * math.cos(a), dy - .02 + c * math.sin(a) * .74) for a, c in zip(arc, q)]
        inn = [(x * .91, dy - .02 + (y - dy + .02) * .91) for x, y in out]
        rows.append((out + inn[::-1], (0, 0, z)))
    g = k.loft(rows, "sepia", sharp=75) + k.box(.36, .030, .05, .010, 1, "sepia").at(0, .235, 1.00) + k.Geo.join(k.cyl(.018, .012, .004, 10, "graphite").stand("back").at(x, .250, 1.00) for x in (-.11, .11))
    return g


def _collar():
    """Up, for anonymity."""
    g = k.Geo()
    o = k.round2([(-.02, 0), (.17, -.03), (.215, .20), (.06, .235)], .018, 2)
    for s in (-1, 1):
        flap = k.slab(o, .022, .008, mat="sepia").rot(x=-6, z=34).at(.045, -.085, 1.36)
        g += flap if s > 0 else flap.mirror()
    back = [(.215 * math.cos(a), .03 + .16 * math.sin(a)) for a in (math.radians(14 + 152 * i / 14) for i in range(15))]
    g += k.loft([(back + [(x * .88, .03 + (y - .03) * .88) for x, y in reversed(back)], (0, 0, z)) for z in (1.38, 1.60)], "sepia", sharp=70)
    return g


def _hub():
    """What it is under the coat: four ports, all full, and a string vest of cable."""
    g = k.box(.28, .19, .74, .035, 3, "graphite", taper=(1.12, 1.0)).at(0, .01, 1.02)
    for i in range(4):
        z = 1.27 - i * .135
        g += k.usb_port(1.35).at(-.035, -.088, z) + k.led(.012, ("led_amber", "led_red", "led_amber", "led_amber")[i]).at(.085, -.088, z)
    g += k.print_text("HUB", .045, "label").at(0, -.0855, .735) + k.cable((.03, -.10, 1.27), (.10, -.10, .86), .012, a_dir=(.10, -.12, -.03), b_dir=(.03, -.13, .10), mat="oxblood", seg=6, n=12)
    return g + k.box(.27, .20, .06, .012, 1, "sepia").at(0, .01, .66) + k.slab(k.rect2(.075, .065, .01, 2), .016, .004, [k.rect2(.045, .035, .005, 1)], 1, "brass").at(0, -.090, .66)


# ---------------------------------------------------------------- head
def _head(m):
    """It has tried the other way up. Twice."""
    pose = k.Pose(x=3, y=-5, z=4, move=(0, -.03, 1.60))
    lean = lambda g: P(pose(g))  # noqa: E731
    h = m.part("head", lean((0, .02, -.12)), "body")
    f, w, hh = -.115, .40, .25
    g = k.box(.23, .17, .16, .03, 2, "graphite").at(0, .02, -.17) + k.cyl(.055, .16, .008, 12, "rubber").at(0, .02, -.36)
    shell = k.slab(k.rect2(w, hh, .012, 2), .24, .006, [k.rect2(w - .035, hh - .035, .006, 1)], 1, "steel").at(0, .125, 0)
    g += shell + k.box(w - .036, .20, .095, .004, 1, "bone").at(0, .015, -.062) + k.row(k.box(.052, .16, .008, 0, 1, "gold_pin"), 4, (.085, 0, 0)).at(0, .0, -.0105)
    g += k.quad(w - .04, hh - .04, "black_glass").at(0, .10, 0)
    # mouth: contacts, clenched
    g += k.quad(.17, .016, "graphite", .012, -.078).at(0, -.0852, 0) + k.Geo.join(k.quad(.004, .024, "graphite", -.05 + i * .031, -.078).at(0, -.0852, 0) for i in range(5))
    h.add(lean(g))
    e = m.part("eye_pair", lean((0, f, .055)), "head")
    for s in (-1, 1):  # the two square holes on the lid, folded down to face you
        fr = k.slab(k.rect2(.135, .100, .008, 1), .014, .004, [k.rect2(.100, .066, .004, 1)], 1, "steel", False) + k.quad(.108, .074, "black_glass", 0, 0, .002)
        lamp = k.slab([(-.036, -.022), (.030, -.022), (.030, .012), (-.036, .024)], .006, .001, mat="led_amber", back=False).at(.006, -.002, -.003)
        q = fr + (lamp if s < 0 else lamp.mirror())
        e.add(lean(q.at(s * .087, f, .058)))
    m.parts["head"].add(lean(k.box(w - .02, .02, .115, .004, 1, "steel").at(0, f + .010, .060)))
    _fedora(m, lean, hh)


def _fedora(m, lean, hh):
    pose = k.Pose(x=-6, y=7, move=(0, .02, hh / 2 + .015))
    g = k.lathe([(.0, 0), (.22, .0), (.335, .018), (.345, .030), (.33, .036), (.22, .024)], 28, "cloth_dark", sharp=70).scale(1, .80, 1)
    crown = k.lathe([(.215, .015), (.210, .09), (.190, .19), (.15, .215), (0, .185)], 24, "cloth_dark", sharp=70)

    def pinch(c):
        out = c.copy()
        out[:, 0] *= 1 - .30 * (c[:, 2] > .16) * (c[:, 1] < 0)
        return out
    g += crown.warp(pinch).scale(1, .82, 1) + k.lathe([(.219, .026), (.217, .068)], 24, "orange", sharp=80).scale(1, .825, 1)
    m.parts["head"].add(lean(pose(g)), lean(pose((k.label(.10, .06, "x12", lines=0, seed=2)).rot(x=-10, y=8, z=22).at(.082, -.172, .075))))


# ---------------------------------------------------------------- legs
def _legs(m):
    """Bare cable, sock suspenders, sensible shoes."""
    for name, s, y, yaw in (("leg_L", 1, -.09, 26), ("leg_R", -1, .05, -14)):
        hip, knee, ank = (s * .085, .02, .66), (s * .125, y - .03, .38), (s * .125, y, .12)
        g = k.segment(hip, knee, .036, .032, "bone", "tube") + k.sphere(.036, 10, 7, "bone").at(*knee) + k.segment(knee, ank, .032, .028, "bone", "tube")
        g += k.lathe([(.034, 0), (.037, .10), (.040, .115), (.030, .12)], 12, "oxblood", sharp=60).at(ank[0], ank[1], .10) + k.ringcyl(.041, .030, .014, .002, 12, "graphite").at(ank[0], ank[1] - .003, .285)
        shoe = k.loft([(k.rect2(.125, .30, .055, 4), (0, -.06, .012)), (k.rect2(.125, .30, .055, 4), (0, -.06, .04)), (k.rect2(.105, .22, .045, 4), (0, -.025, .085)), (k.rect2(.085, .11, .035, 4), (0, .02, .125))], "graphite", sharp=60) + k.box(.135, .31, .020, .006, 1, "rubber").at(0, -.06, .010)
        m.part(name, hip).add(g + shoe.rz(yaw).at(ank[0], ank[1], 0))
