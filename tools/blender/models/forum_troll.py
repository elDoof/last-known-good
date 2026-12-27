"""Forum Troll: lives under a quote block, which is under a quote block. Every reply makes the roof heavier."""
import math
import random

import kit as k

SHOT = dict(az=26, el=6)
TURN = k.Pose(z=15, about=(0, -.10, .92))             # the face looks round the side of its own roof
SLAB = k.Pose(x=-46, y=-4, z=5, about=(0, .12, 1.36))


def build():
    m = k.Model("forum_troll", "enemy")
    body = m.part("body", (0, .12, .62))
    body.add(_hide(), _quotes(), _tufts())
    _head(m)
    _arms(m)
    _legs(m)
    m.marker("fx_cast", (.05, -.95, .95))
    m.marker("fx_hit", (0, -.6, .9))
    return m


def _hide():
    balls = [((0, .20, .78), .42), ((.22, .16, .98), .32), ((-.22, .16, .98), .32), ((0, .05, 1.02), .36), ((0, .26, .52), .33), ((0, -.14, .95), .27),
             ((.40, .02, 1.02), .19), ((-.40, .02, 1.02), .19)]
    return k.lumpy(k.blob(balls, .062, "fur", 2), .05, 8, 3)


def _tufts():
    """Matted hanks of hair along the flanks and under the slab."""
    rng, g = random.Random(4), k.Geo()
    for i in range(26):
        a = rng.uniform(-30, 210)
        z = rng.uniform(.46, .86)
        r = .38 + .06 * math.sin(z * 9)
        x, y = math.cos(math.radians(a)) * r, math.sin(math.radians(a)) * r + .20
        g += k.claw(rng.uniform(.14, .24), .055, 40, "fur", 6, .55).aim((x * .8, (y - .2) * .8, -1), rng.uniform(0, 360)).at(x * .92, y * .96, z)
    return g


def _quotes():
    """Three nested quote blocks, poured in stone-coloured plastic. Attribution lost at every level."""
    g = _block(1.50, 1.12, .15, "putty", "lavender").at(0, 0, 0)
    g += _block(1.00, .74, .07, "putty_dark", "teal").at(.17, -.145, -.10)
    g += _block(.74, .42, .06, "yellowed", "oxblood").at(.21, -.212, -.12)
    g += k.text("\u201c", .78, .075, "lavender").at(-.485, -.146, .125) + k.text("\u201d", .60, .06, "lavender").at(-.485, -.146, -.52)
    g += k.print_text("Originally posted by", .060, "graphite", align="LEFT").at(-.30, -.152, .435) + k.print_text("DELETED USER", .072, "oxblood", align="LEFT").at(.24, -.152, .435)
    g += k.print_text("NO, YOU", .125, "graphite").at(.235, -.273, -.065)
    for i, w in enumerate((.60, .52)):
        g += k.quad(w * .9, .022, "graphite", .215 - (.60 - w) / 2, -.19 - i * .052, .2735)
    g += k.Geo.join(k.quad(w, .026, "graphite", -.22 + w / 2, z, .2165) for w, z in ((.80, .205), (.62, .145)))
    g += k.tape_strip(.30, .08, "cloth_dark", 4).ry(63).at(-.60, -.152, -.36) + k.poly([(.62, -.56), (.66, -.42), (.63, -.35), (.69, -.22), (.675, -.35), (.705, -.43), (.67, -.56)], "graphite", .1512)
    # moss, dust and a small bridge-dweller's garden
    for x, z, r, s in ((-.66, .53, .09, 1), (.70, .30, .11, 2), (.72, -.44, .08, 3)):
        g += k.lumpy(k.dome(r, r * .5, 11, 4, "tarp"), r * .5, 11, s).stand("front").at(x, -.14, z)
    g += k.vents(.5, .34, 6, "putty").face("back").at(.2, -.002, .05) + k.label(.34, .22, "SEE ABOVE", bar="teal", lines=3).face("back").rot(y=5).at(-.38, -.002, .1)
    return SLAB(g.at(0, .10, 1.40))


def _block(w, h, t, mat, bar):
    g = k.slab(k.rect2(w, h, .05, 3), t, .022, mat=mat)
    return g + k.slab(k.rect2(.07, h * .86, .015, 2, -w / 2 + .085), .018, .006, mat=bar, back=False).at(0, -t, 0)


def _head(m):
    """Low, wide and pleased with itself."""
    hx, hy, hz = 0, -.34, .86
    h = m.part("head", (0, -.10, .92), "body", pose=TURN)
    skull = k.lumpy(k.blob([((0, hy, hz), .215), ((.13, hy - .03, hz - .04), .16), ((-.13, hy - .03, hz - .04), .16), ((0, hy + .14, hz + .05), .22)], .045, "fur", 2), .03, 10, 1)
    h.add(skull)
    y = hy - .185
    h.add(k.hull([(x * s, yy, z) for s in (-1, 1) for x, yy, z in ((.25, y - .02, hz + .105), (.24, y + .10, hz + .16), (.03, y - .075, hz + .055), (.03, y + .08, hz + .12), (.24, y + .02, hz + .06))], .022, 2, "graphite"))
    nose = k.lumpy(k.sphere(.075, 14, 9, "oxblood", .86), .014, 14, 3).at(0, y - .085, hz - .045)
    h.add(nose, k.disc(.014, "black_glass", 8).at(.028, y - .150, hz - .075).both())
    for x, a in ((.30, 40), (-.31, -34)):  # ears: two torn floppy shells
        ear = k.hull([(0, 0, -.05), (0, 0, .07), (.20, .05, .10), (.24, .06, .02), (0, .05, -.04), (0, .05, .06)], .016, 2, "fur")
        h.add((ear if x > 0 else ear.mirror()).at(x * .72, hy + .06, hz + .06))
    for name, x, w, t in (("eye_L", .118, .125, 17), ("eye_R", -.118, .110, 21)):
        at = (x, y - .025, hz + .022)
        s = 1 if x > 0 else -1
        e = k.slab(k.rect2(w * 1.25, .085, .03, 3), .03, .008, mat="black_glass", back=False) + k.slab(k.rect2(w * .86, .040, .018, 3), .038, .004, mat="led_amber", back=False)
        m.part(name, at, "head", pose=TURN).add(e.ry(-s * t).at(*at))
    # underbite: a keyboard tray with the caps still in it
    j = m.part("jaw", (0, hy + .02, hz - .10), "head", pose=TURN)
    tray = k.hull([(x * s, yy, z) for s in (-1, 1) for x, yy, z in ((.24, hy - .02, hz - .10), (.20, y - .11, hz - .11), (.17, y - .09, hz - .23), (.20, hy, hz - .22), (.24, hy - .02, hz - .16))], .030, 2, "putty_dark")
    caps = k.Geo.join(k.keycap(ch, .066, mat=mat).rx(12).rot(y=r).at(x, y - .085, hz - .122 + dz) for ch, x, r, dz, mat in
                      (("N", -.125, -6, .0, "keycap"), ("O", -.042, 4, .012, "yellowed"), ("P", .045, -5, -.004, "keycap"), ("E", .125, 8, .008, "keycap_dark")))
    tusk = k.claw(.17, .036, 26, "bone", 8, .8)
    j.add(tray, caps, tusk.rot(y=9).at(.198, y - .055, hz - .145), tusk.scale(1, 1, .72).rot(y=-11).at(-.198, y - .055, hz - .145))
    beard = k.Geo.join(k.claw(.15 + .03 * (i % 3), .042, 20, "fur", 6, .6).rx(180).at(-.13 + i * .065, y - .045, hz - .205) for i in range(5))
    j.add(beard)


def _limb(pts, radii, seed):
    balls = []
    path = k.curve_pts(pts, 4)
    for i, p in enumerate(path):
        f = i / (len(path) - 1) * (len(radii) - 1)
        j = min(int(f), len(radii) - 2)
        balls.append((tuple(p), radii[j] + (radii[j + 1] - radii[j]) * (f - j)))
    return k.lumpy(k.blob(balls, .055, "fur", 2), .035, 9, seed)


def _arms(m):
    # left: knuckles on the ground, the way they all sit down to type
    sh = (.46, .0, 1.0)
    a = m.part("arm_L", sh, "body")
    a.add(_limb([sh, (.72, -.08, .72), (.70, -.33, .32)], (.17, .13, .155), 5), k.hand(.24, "fist", "putty_dark", "graphite").mirror().rot(x=180).rz(-14).at(.70, -.37, .245))
    a.add(k.Geo.join(k.claw(.17, .05, 30, "fur", 6, .5).aim(d).at(*p) for p, d in (((.80, .02, .66), (.6, .5, -1)), ((.78, -.10, .56), (.7, .3, -1)), ((.66, -.16, .46), (.1, .6, -1)))))
    # right: a ball mouse on a stick, for bumping things
    sh = (-.46, .0, 1.0)
    b = m.part("arm_R", sh, "body")
    b.add(_limb([sh, (-.76, -.10, .78), (-.74, -.42, .66)], (.17, .13, .12), 7), k.hand(.21, "grip", "putty_dark", "graphite").rot(x=20).at(-.74, -.46, .62))
    club = k.lumpy(k.cyl(.036, .92, .01, 10, "sepia", .055), .014, 9, 2)
    club += k.mouse_body(.40, "putty").rot(x=90).at(0, -.02, .98) + k.tape_strip(.32, .06, "cloth_dark", 1).at(0, -.165, .93).rot(y=0)
    club += k.ringcyl(.125, .10, .05, .008, 14, "cloth_dark").scale(1.02, .95, 1).at(0, -.045, .90)
    club += k.tube([(0, .05, 1.16), (.03, .16, 1.10), (.10, .14, .80), (-.05, .09, .62), (.05, .07, .48), (-.045, .06, .36), (.04, .055, .26)], .012, 6, "putty_dark", 4)
    b.add(club.rot(x=10, y=-20).at(-.655, -.585, .42))


def _legs(m):
    for name, s in (("leg_L", 1), ("leg_R", -1)):
        hip = (s * .22, .20, .46)
        g = _limb([hip, (s * .32, .08, .30), (s * .30, .02, .13)], (.17, .16, .13), 3 + s)
        foot = k.hull([(x, yy, z) for x in (-.13, .13) for yy, z in ((.14, .0), (-.20, .0), (.10, .13), (-.12, .11))], .04, 2, "putty_dark")
        toes = k.Geo.join(k.box(.075, .10, .075, .022, 2, "putty_dark").at((i - 1) * .088, -.205, .042) + k.box(.045, .03, .022, .006, 1, "bone").at((i - 1) * .088, -.255, .052) for i in range(3))
        m.part(name, hip).add(g, (foot + toes).rz(s * 13).at(s * .31, .0, .0))
