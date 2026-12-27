"""CRT Mimic: an ordinary dead television, on legs, with a doily. The cabinet opens. The cabinet is not storage."""
import math

import kit as k
from models._mj import floor

SHOT = dict(az=24, el=7)
P = k.Pose(x=-5, y=3, z=3, about=(0, .1, .55))
FY, CZ = -.36, 1.04


def build():
    m = k.Model("crt_mimic", "enemy")
    m.part("body", (0, .08, .55), pose=P).add(_cabinet(), _upper_teeth(), _doily())
    _screen(m)
    _jaw(m)
    _aerial(m)
    _legs(m)
    m.marker("fx_cast", (0, -.7, 1.0))
    m.marker("fx_hit", (0, -.5, 1.0))
    return m


def _cabinet():
    """Teak effect, by which the catalogue meant brown."""
    w, h = 1.24, .80
    g = k.slab(k.rect2(w, h, .10, 4), .56, .035, [k.rect2(.82, .60, .10, 4, -.145, .005)], 2, "sepia", False).at(0, FY + .56, CZ)
    g += k.hull([(x * .60, .20, CZ + z * .38) for x in (-1, 1) for z in (-1, 1)] + [(x * .36, .52, CZ + .02 + z * .24) for x in (-1, 1) for z in (-1, 1)], .03, 2, "putty_dark")
    g += k.slab(k.rect2(w * .97, h * .95, .09, 4), .018, .006, [k.rect2(.83, .61, .10, 4, -.145, .005)], 1, "bone", False).at(0, FY, CZ)
    # two dials and a grille: the other half of an expression
    x = .425
    dial = k.ringcyl(.098, .070, .016, .005, 22, "steel", True).stand("front") + k.knob(.066, .052, "graphite").at(0, -.006, 0) + k.Geo.join(k.quad(.010, .020, "graphite", 0, .088, .018).ry(a) for a in range(-120, 121, 40))
    g += dial.at(x, FY - .016, CZ + .235) + dial.scale(.82, 1, .82).ry(50).at(x, FY - .016, CZ + .045)
    g += k.vents(.24, .21, 6, "bone").at(x, FY - .014, CZ - .175) + k.print_text("LKG", .045, "oxblood").at(x, FY - .018, CZ + .350)
    crumbs = k.tape_strip(.16, .06, "yellowed", 4).ry(-34).at(-.52, FY - .020, CZ + .345)
    back = k.slots(.44, .20, 7).at(0, 0, .06) + k.label(.26, .16, "NO USER PARTS", bar="oxblood", lines=2, seed=3).ry(-4).at(.05, 0, -.13)
    return g + crumbs + back.face("back").at(0, .528, CZ + .02)


def _screen(m):
    at = (-.145, FY + .035, CZ + .005)
    s = m.part("screen_face", at, "body", pose=P)
    s.add(k.screen_glass(.80, .58, .060, "screen_amber").at(*at))
    m.face("screen_face", "eye")


def _upper_teeth():
    """Function row."""
    g = k.box(1.10, .62, .07, .02, 1, "black_glass").at(0, FY + .34, CZ - .415)
    for i, c in enumerate(("F1", "F2", "F3", "F4", "F5", "F6", "F7")):
        tooth = k.keycap(c, .135, mat=("keycap", "keycap", "yellowed", "keycap", "keycap", "bone", "keycap")[i], h=.115)
        g += tooth.rx(90).ry((-5, 3, -2, 4, -3, 5, -4)[i]).at((i - 3) * .155, FY + .100, CZ - .455 - (.014, 0, .02, .006, .012, 0, .02)[i])
    return g


def _jaw(m):
    """What the drinks cupboard became."""
    piv = (0, .16, CZ - .42)
    j = m.part("jaw", P(piv), "body")
    w, d = 1.18, .56
    g = k.box(w, d, .06, .02, 2, "sepia").at(0, -d / 2, -.20) + k.box(w, .05, .24, .018, 2, "sepia").at(0, -d + .02, -.115) + k.box(.05, d - .02, .22, .015, 1, "sepia").at(w / 2 - .025, -d / 2, -.115).both()
    g += k.box(w - .10, d - .08, .02, 0, 1, "oxblood").at(0, -d / 2, -.158) + k.slab(k.rect2(w * .92, .15, .03, 3), .012, .004, mat="bone", back=False).at(0, -d - .005, -.115)
    for i, c in enumerate("YUMYUM"):
        tooth = k.keycap(c, .145, mat=("keycap", "keycap", "keycap", "bone", "yellowed", "keycap")[i], h=.12)
        g += tooth.rx(90).ry((4, -5, 3, -3, 6, -4)[i]).at((i - 2.5) * .172, -d + .060, .035 + (0, .02, .01, .024, .004, .016)[i])
    g += k.row(k.knob(.026, .024, "graphite"), 2, (.60, 0, 0)).at(0, -d - .015, -.115)
    # the tongue used to go to a VCR
    tongue = k.ribbon([(-.05, -.10, -.12), (-.06, -.34, -.075), (-.09, -.56, .035), (-.12, -.73, -.03), (-.15, -.78, -.13), (-.13, -.82, -.23)], .24, 9, (0, 0, 1), "oxblood", "magenta", 3, .012)
    end = k.idc(.27, .055, .07, "graphite").aim((.05, .15, 1), 0).at(-.125, -.835, -.285)
    j.add((g + tongue + end).rx(21).at(*piv).rot(-5, 3, 3, about=(0, .1, .55)))


def _doily():
    """Somebody loved this television. It was hungry."""
    z = CZ + .402
    n, pts = 20, []
    for i in range(n * 2):
        a, r = math.pi * i / n, .30 if i % 2 else .345
        pts.append((r * math.cos(a), r * math.sin(a) * .74))
    d = k.slab(pts, .008, .002, mat="label", back=False).face("top") + k.Geo.join(k.disc(.016, "sepia", 6, .0095).face("top").at(.245 * math.cos(a), .18 * math.sin(a), 0) for a in [math.tau * i / 14 for i in range(14)])
    front = [(x, -.012 if i % 2 else -.048) for i, x in enumerate([-.26 + j * .04 for j in range(14)])]
    drop = k.slab([(-.27, .0)] + front + [(.27, .0)], .006, .001, mat="label", back=False)
    vase = k.lathe([(.050, 0), (.075, .05), (.070, .12), (.032, .185), (.044, .215), (.036, .215), (.024, .18)], 16, "teal", sharp=60)
    stem = k.tube([(0, 0, .18), (.02, -.01, .32), (.07, -.02, .42)], .007, 5, "copper", 3) + k.led(.032, "led_red", "copper").rx(-60).at(.075, -.035, .43)
    stem += k.tube([(0, 0, .18), (-.04, .0, .29), (-.09, -.01, .34)], .007, 5, "copper", 3) + k.led(.026, "led_amber", "copper").rx(-60).ry(-20).at(-.095, -.025, .345)
    return d.at(.24, .02, z) + drop.at(.24, FY + .02, z + .004) + (vase + stem).at(.33, .04, z + .006)


def _aerial(m):
    """Rabbit ears. They hear very well."""
    base = (-.25, .06, CZ + .40)
    m.parts["body"].add(k.dome(.105, .075, 18, 4, "graphite").at(*base))
    for name, s, l, bend in (("antenna_L", 1, .42, 14), ("antenna_R", -1, .47, 30)):
        at = P((base[0] + s * .045, base[1], base[2] + .055))
        g = k.antenna(l, .013, tip="graphite").aim((s * math.sin(math.radians(28 + bend * .5)), -.12, 1), 0)
        foil = k.lumpy(k.box(.10, .07, .13, .02, 2, "steel"), .03, 14, 5 + s).aim((s * .55, -.12, 1), 0)
        g += foil.at(s * l * .40, -.05, l * .80) if s < 0 else k.Geo()
        m.part(name, at, "body").add(g.at(*at))


def _legs(m):
    """Splayed, tapered, brass-shod, and faster than they look."""
    for name, x, y, dx, dy in (("leg_L1", .44, -.20, .16, -.20), ("leg_R1", -.44, -.20, -.18, -.10), ("leg_L2", .44, .24, .17, .16), ("leg_R2", -.44, .24, -.15, .20)):
        top, foot = P((x, y, CZ - .44)), (x + dx, y + dy, .02)
        g = k.tube([top, foot], 1.0, 10, "sepia", 0, size=lambda f: (.064 - .032 * f, .064 - .032 * f))
        g += k.cyl(.038, .10, .008, 12, "brass").aim((-dx, -dy, .56), 0).at(foot[0] - .002, foot[1], .012) + k.box(.18, .18, .05, .015, 1, "dark_steel").at(*top)
        m.part(name, top).add(floor(g, 0))
