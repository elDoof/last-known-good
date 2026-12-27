"""Pop-Up Shard: a corner of a dialog about another dialog. It has been at 90 percent for some time."""
import numpy as np

import kit as k

SHOT = dict(az=22, el=8)
CZ, FY = .72, -.10
P = k.Pose(x=4, y=7, about=(0, 0, .4))
EDGE = [(-.40, .27), (-.40, -.13), (-.29, -.25), (-.21, -.16), (-.06, -.37), (.03, -.21), (.13, -.27), (.20, -.09), (.31, -.10), (.34, .05), (.42, .10), (.42, .27)]
GLASS = [(-.325, -.075), (.115, -.150), (.335, .195), (-.325, .195)]    # bl br tr tl


def build():
    m = k.Model("shard_popup", "minion")
    m.part("body", (0, 0, .42), pose=P).add(_frame(), _title(), _innards())
    glass = k.screen_glass(1, 1, .022).warp(_to_quad).at(0, FY + .012, CZ)
    m.part("screen_face", tuple(sum(P(glass).bounds()) / 2), "body", pose=P).add(glass)
    m.face("screen_face", "worried")
    _bar(m)
    _legs(m)
    m.marker("fx_cast", (0, -.4, .7))
    m.marker("fx_hit", (0, -.2, .7))
    return m


def _to_quad(c):
    """Bilinear map of the unit screen onto the broken opening."""
    u, v = (c[:, 0] + .5)[:, None], (c[:, 2] + .5)[:, None]
    bl, br, tr, tl = (np.array(p) for p in GLASS)
    q = (bl * (1 - u) + br * u) * (1 - v) + (tl * (1 - u) + tr * u) * v
    return np.stack([q[:, 0], c[:, 1], q[:, 1]], 1)


def _frame():
    hole = k.round2([(x * 1.02, z * 1.02) for x, z in GLASS], .03, 2)
    g = k.slab(EDGE, .13, .012, [hole], 2, "putty", back=False).at(0, FY + .13, CZ)
    g += k.slab([(x * .95, z * .95) for x, z in EDGE], .03, .004, seg=1, mat="graphite").at(0, FY + .16, CZ)
    back = k.hull([(-.34, .17, -.05), (-.34, .17, .22), (.32, .17, .22), (.10, .17, -.12), (-.15, .36, .02), (-.15, .36, .16), (.12, .36, .16), (.08, .36, .02)], .02, 2, "putty_dark")
    g += back.at(0, FY - .02, CZ) + k.slots(.26, .05, 7).face("back").at(0, FY + .342, CZ + .09)
    # bare laminate where it broke
    for x, z, w, a in ((-.345, -.19, .15, 42), (-.135, -.265, .24, 54), (.085, -.238, .11, 30), (.165, -.18, .17, -70), (.325, -.02, .13, -78)):
        g += k.box(w, .075, .010, .002, 1, "pcb_green").ry(a).at(x, FY + .075, CZ + z - .004)
    return g


def _title():
    z = CZ + .315
    g = k.slab(k.rect2(.86, .125, .018, 3), .16, .012, mat="putty").at(.01, FY + .125, z)
    g += k.slab(k.rect2(.80, .080, .006, 2), .006, .002, mat="teal", back=False).at(.01, FY - .035, z)
    g += k.print_text("About: About", .058, "paper", align="LEFT").at(-.365, FY - .041, z)
    s = .062
    x = .355
    g += k.slab(k.rect2(s, s, .005, 1), .018, .005, mat="putty", back=False).ry(9).at(x, FY - .040, z)
    bar = k.quad(s * .72, s * .15, "graphite", lift=.0588)
    g += (bar.ry(45) + bar.ry(-45)).ry(9).at(x, FY, z)
    crack = k.tube([(.15, 0, .26), (.10, 0, .20), (.13, 0, .15), (.06, 0, .06)], .0028, 3, "black_glass", 0)
    return g + crack.at(.10, FY - .002, CZ + .012) + k.label(.13, .085, "TRIAL", bar="orange", lines=0).ry(-12).at(-.32, FY, CZ - .115)


def _innards():
    """What comes out when a window is snapped off the bigger window."""
    g = k.solenoid(.055, .10, 6, .011).stand("back").at(.02, FY + .32, CZ + .09)
    for a, b, c in (((.10, FY + .10, CZ - .20), (.24, FY + .02, CZ - .33), "oxblood"), ((-.24, FY + .10, CZ - .20), (-.34, FY + .0, CZ - .30), "yellowed")):
        g += k.cable(a, b, .009, a_dir=(0, .02, -.10), b_dir=(-.02, .02, .08), mat=c, seg=5, n=7) + k.sphere(.013, 6, 4, "copper").at(*b)
    return g


def _bar(m):
    """Almost there."""
    c, w = (0.02, -.36, .385), .66
    g = k.slab(k.rect2(w, .125, .02, 3), .055, .012, [k.rect2(w - .05, .075, .008, 2)], 2, "graphite").at(0, .0275, 0)
    g += k.box(w - .04, .025, .085, 0, 1, "black_glass").at(0, .010, 0)
    n, step = 10, (w - .07) / 10
    for i in range(n - 1):
        g += k.box(step * .74, .022, .056, .004, 1, "led_amber").at((i - (n - 1) / 2) * step, -.008, 0)
    bar = g.rot(x=-10, y=-5).at(*c)
    for name, s in (("arm_L", 1), ("arm_R", -1)):
        sh = P((s * .33, FY + .06, CZ - (.02 if s < 0 else -.05)))
        hand = (c[0] + s * (w / 2 - .02), c[1] + .03, c[2] + s * .030)
        el = (s * .53, -.12, .46 + s * .03)
        a = m.part(name, sh, "body")
        a.add(k.limb([sh, el, hand], .018, .9, "dark_steel", "graphite", "orange", axis="y"))
        a.add(k.Geo.join(k.box(.030, .085, .024, .007, 1, "rubber").at(hand[0] + dx, hand[1] - .02, hand[2] + dz) for dx, dz in ((0, .066), (-.035 * s, .068), (0, -.066))))
    m.parts["arm_R"].add(bar)


def _legs(m):
    """Two resistors for shins."""
    for name, s, foot in (("leg_L", 1, (.20, -.05, 0)), ("leg_R", -1, (-.22, .03, 0))):
        hip = (s * .13, 0, .52)
        knee = (s * .21, foot[1] - .05, .28)
        g = k.tube([hip, knee, (foot[0], foot[1], .02)], .012, 6, "steel", 4) + k.solder_blob(.05).at(*foot)
        body = k.resistor(.15, .030, ("oxblood", "graphite", "orange", "brass") if s > 0 else ("teal", "graphite", "orange", "brass"), span=.17).ry(90 - s * 3)
        lo, hi = body.bounds()
        m.part(name, hip).add(g, body.at(*(-(lo + hi) / 2)).at((knee[0] + foot[0]) / 2, (knee[1] + foot[1]) / 2, .155))
