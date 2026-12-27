"""Pop-Up: a small dialog window on capacitor legs. Both of its buttons say OK."""
import kit as k

SHOT = dict(az=24, el=9)
W, H, CZ, FY = .92, .70, 1.0, -.2


def tilt(g):
    """The whole window leans in, like someone about to make you an offer."""
    return g.rot(x=5, y=-5, about=(0, 0, .6))


def window(w, h, title, glass, d=.42, close="x"):
    """One dialog: CRT body with a moulded title bar. Front frame centred on the origin."""
    bar_h = h * .2
    g = k.crt(w, h, d, chin=.02, controls=False, glass=glass, r=.022, back=.6)
    z = h / 2 + bar_h * .42
    g += k.slab(k.rect2(w * 1.04, bar_h, .02, 3), .15, .012, mat="putty", back=True).at(0, .11, z)
    g += k.slab(k.rect2(w * .97, bar_h * .66, .006, 2), .006, .002, mat="teal", back=False).at(0, -.04, z)
    g += k.print_text(title, bar_h * .48, "paper", align="LEFT").at(-w * .455, -.046, z)
    s = bar_h * .5
    for i, sym in enumerate(("_", "#", close)):
        x = w * .44 - (2 - i) * s * 1.25
        g += k.slab(k.rect2(s, s, .004, 1), .02, .006, mat="putty", back=False).at(x, -.044, z)
        if sym == "_":
            g += k.quad(s * .5, s * .12, "graphite", x, z - s * .22, .0655)
        elif sym == "#":
            g += k.quad(s * .56, s * .5, "graphite", x, z, .0655) + k.quad(s * .42, s * .3, "putty", x, z - s * .04, .0665)
        elif sym == "x":
            bar = k.quad(s * .72, s * .13, "graphite", lift=.0655)
            g += (bar.ry(45) + bar.ry(-45)).at(x, 0, z)
    return g


def ok_sign(size=.26):
    """A dialog button on a stick, held by its lower edge at the origin."""
    w, h = size * 1.35, size * .72
    g = k.slab(k.rect2(w, h, .012, 2), .05, .014, mat="putty").at(0, .025, h * .5)
    g += k.slab(k.rect2(w * .84, h * .74, .006, 1), .004, 0, [k.rect2(w * .8, h * .68, .004, 1)], 1, "graphite", False).at(0, -.025, h * .5)
    return g + k.text("OK", h * .56, .008, "graphite").at(0, -.024, h * .5)


def leg(hip, foot, r, h, sleeve, bulge=0.0):
    """Capacitor thigh with its two wire leads for a shin."""
    from mathutils import Vector
    hip, foot = Vector(hip), Vector(foot)
    d = (foot - hip).normalized()
    can = k.capacitor(r, h, sleeve, bulge=bulge, seg=18).aim(-d, 200).at(*(hip + d * (h + .01)))
    end = hip + d * h
    g = can + k.joint(r * .55, r * 1.3, axis="y").at(*hip)
    for s in (-1, 1):
        o = Vector((s * r * .42, 0, 0))
        g += k.tube([end + o - d * .02, end + o + d * .06, foot + o * 1.5 + Vector((0, 0, .06)), foot + o * 2.2 + Vector((0, -.03, .012))],
                    .013, 6, "steel", 3)
        g += k.solder_blob(.03).at(*(foot + o * 2.2 + Vector((0, -.03, 0))))
    return g


def build():
    m = k.Model("popup", "enemy")
    win = window(W, H, "Attention", "screen_amber", close=None)
    win += _body_dressing()
    win = tilt(win.at(0, FY, CZ))
    m.part("body", (0, 0, .62)).add(win.without("screen"))
    m.part("screen_face", tuple(win.only("screen").bounds()[0] * .5 + win.only("screen").bounds()[1] * .5), "body").add(win.only("screen"))
    m.face("screen_face", "smug")
    _echo(m)
    _arms(m)
    legs = (("leg_1", (.30, -.1, .60), (.46, -.26, 0), .085, .27, "oxblood", .0), ("leg_2", (-.30, -.1, .60), (-.44, -.24, 0.03), .085, .25, "graphite", .9),
            ("leg_3", (.26, .16, .62), (.40, .36, 0), .07, .27, "teal", .0), ("leg_4", (-.26, .16, .62), (-.42, .34, 0), .07, .27, "graphite", .0))
    for name, hip, foot, r, h, col, bulge in legs:
        m.part(name, hip).add(leg(hip, foot, r, h, col, bulge))
    shim = k.floppy(.24, "orange").face("top").rz(24).at(-.45, -.27, .012)
    m.parts["leg_2"].add(shim + k.floppy(.24, "graphite").face("top").rz(-9).at(-.44, -.26, .0215))
    m.marker("fx_cast", (0, -.4, 1.0))
    m.marker("fx_hit", (0, -.3, .95))
    return m


def _body_dressing():
    """Close button torn off and taped over, stickers, a chassis plate and a stray power lead."""
    x = W * .44
    z = H / 2 + H * .2 * .42
    g = k.tape_strip(.17, .045, "yellowed", 4).ry(38).at(x - .005, -.062, z)
    g += k.tape_strip(.17, .045, "yellowed", 9).ry(-32).at(x, -.066, z)
    g += k.label(.15, .1, "FREE", bar="orange", lines=1, seed=3).ry(9).at(-W * .37, 0, -H * .43 + .012)
    g += k.led(.012, "led_green").at(W * .42, 0, -H * .465) + k.quad(.1, .012, "graphite", W * .3, -H * .465)
    g += k.box(W * .74, .3, .07, .016, 2, "graphite").at(0, .2, -H / 2 - .035)
    g += k.vents(.2, .2, 6, "putty").face("left").at(W * .43, .26, .02)
    g += k.label(.17, .12, "NOT FOR RESALE", lines=2, seed=8).rx(0).face("right").at(-W * .425, .24, .06)
    g += k.tape_strip(.2, .05, "cloth_dark", 2).ry(80).at(W * .455, -.001, -H * .1)
    g += k.cable((.05, .42, -.12), (-.38, .52, -.74), .016, a_dir=(0, .35, .1), b_dir=(.3, .1, .05), mat="graphite")
    return g


def _echo(m):
    """Two more windows are already opening behind it, on sprung brackets."""
    specs = (("a", .52, .36, "Offer", (.40, .22, 1.50), -13, "text"), ("b", .34, .25, "Hi", (-.40, .30, 1.51), 11, "window"))
    for key, w, h, title, pos, roll, look in specs:
        g = window(w, h, title, "screen_amber", d=.2).rot(x=4, y=roll).at(*pos)
        part = m.part(f"float_{key}", (pos[0] * .6, .26, 1.28), "body")
        s0 = (pos[0] * .55, .22, 1.24)
        part.add(g.without("screen"), k.spring(.035, .26, 6, .007).aim((pos[0] - s0[0], .05, .22)).at(*s0))
        glass = g.only("screen")
        m.part(f"screen_{key}", tuple(sum(glass.bounds()) / 2), f"float_{key}").add(glass)
        m.face(f"screen_{key}", look)


def _arms(m):
    """Thin wire arms offering two identical choices."""
    sh_l, sh_r = (.47, -.14, .98), (-.45, -.16, .90)
    hand_l, hand_r = (.72, -.30, 1.02), (-.66, -.44, .78)
    for name, sh, el, hand, roll in (("arm_L", sh_l, (.64, -.16, .80), hand_l, 14), ("arm_R", sh_r, (-.62, -.20, .68), hand_r, -12)):
        g = k.limb([sh, el, hand], .026, .85, "dark_steel", "graphite", "orange", axis="y")
        g += k.gripper(.12, 3, .012, 30).at(*hand)
        g += ok_sign(.27).rot(y=roll, x=-6).at(hand[0], hand[1] - .01, hand[2] + .07)
        m.part(name, sh, "body").add(g)
