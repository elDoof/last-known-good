"""Fan Wraith: a case fan that kept going after the case was gone. It still wears a corner of it."""
from dataclasses import replace

import kit as k

SHOT = dict(az=24, el=7)
C = (0, -.14, 1.375)
P = k.Pose(x=10, y=-8, z=14, about=(0, 0, 1.3))
SPIN = (0, 0, 360)  # a non-zero turn makes the spinner follow the pose


def open_lathe(profile, seg=24, mat="putty", edge=(), sharp=50.0):
    """k.lathe without the flat caps it puts on open ends: for rings you look through."""
    p = k.lathe(profile, seg, mat, edge=edge, sharp=sharp).pieces[0]
    keep = [i for i, f in enumerate(p.faces) if len(f) <= 4]
    return k.Geo([replace(p, faces=tuple(p.faces[i] for i in keep), mats=tuple(p.mats[i] for i in keep), edge=tuple(p.edge[i] for i in keep))])


def icicle(r, h, mat="ice"):
    """Hangs from the origin."""
    return k.lathe([(r, 0), (r * .8, h * .3), (r * .42, h * .7), (0, h)], 7, mat, sharp=70).rx(180)


def build():
    m = k.Model("fan_wraith", "enemy")
    fan = k.fan(.84, .16, 7, frame="bone", blade="teal", hub_label=None, thick=.008)
    body = m.part("body", (0, 0, 1.2), pose=P)
    body.add(fan.only("shroud").at(*C), _torn_panel(), _frost(), _duct())
    m.part("fan_main", C, "body", rot=SPIN, pose=P).add_local(fan.only("rotor"))
    _face(m)
    _arms(m)
    _shroud(m)
    m.marker("fx_cast", P((0, -.6, 1.36)))
    m.marker("fx_hit", P((0, -.3, 1.2)))
    return m


def _torn_panel():
    """The machine that is no longer there, what is left of it."""
    o = [(-.50, -.47), (-.30, -.52), (-.12, -.46), (.14, -.53), (.36, -.46), (.50, -.50), (.52, -.10), (.60, .02), (.53, .20), (.57, .50),
         (.40, .58), (.22, .53), (.10, .62), (-.10, .56), (-.24, .64), (-.44, .59), (-.58, .48), (-.52, .22), (-.60, .04), (-.51, -.12)]
    g = k.slab(o, .03, .007, [k.circle2(.37, 24)], 1, "putty").at(C[0], C[1] + .035, C[2])
    g += k.slots(.30, .10, 7).at(-.24, C[1] + .005, C[2] + .50)
    g += k.label(.22, .13, "EXHAUST", bar="teal", lines=1, seed=2).rot(y=5).at(.35, C[1] + .005, C[2] + .455)
    g += k.screws(.73, .73, .022, "steel", skip=(2,)).at(C[0], C[1] - .16, C[2])
    g += k.box(.14, .10, .02, .004, 1, "putty_dark").at(-.45, C[1] + .06, C[2] + .53)
    return g


def _duct():
    """Motor housing and a cone of duct behind the blades, where a ghost keeps its back."""
    sec = [(k.rect2(.76, .76, .20, 4), 0), (k.rect2(.66, .66, .24, 4), .12), (k.rect2(.40, .40, .19, 4), .28), (k.rect2(.22, .22, .10, 4), .36)]
    g = k.loft([(o, (0, -z * .22, z)) for o, z in sec], "putty_dark", sharp=40).rx(-90).at(0, C[1] + .036, C[2])
    g += k.vents(.26, .20, 5, "putty_dark").face("back").at(0, C[1] + .375, C[2] + .05)
    return g


def _frost():
    g = k.Geo()
    for i, (x, h) in enumerate(((-.37, .20), (-.27, .11), (-.16, .25), (-.05, .13), (.07, .17), (.17, .30), (.27, .12), (.36, .22))):
        g += icicle(.028 + .012 * (i % 3), h, ("ice", "frost")[i % 3 == 0]).at(x, C[1] - .05 - .05 * (i % 2), C[2] - .41)
    for x, z, w, s in ((-.20, .43, .24, 1), (.10, .435, .18, 2), (-.40, .41, .10, 4)):
        g += k.lumpy(k.sphere(w * .62, 14, 8, "frost", .38), w * .16, 8, s).at(x, C[1] - .07, C[2] + z)
    return g


def _face(m):
    """Fixed hub guard with two tired lamps. The struts are what is left of the finger guard."""
    y = C[1] - .165
    g = k.lathe([(.205, 0), (.205, .03), (.185, .05), (.12, .075), (0, .085)], 26, ["bone", "bone", "black_glass", "black_glass"], edge=(1,)).stand("front").at(0, y, C[2])
    strut = k.box(.25, .018, .026, .005, 1, "bone").at(.315, y - .008, 0)
    g += k.ring(strut, 3, "y", 90).at(0, 0, C[2])
    p = m.part("head", (0, y, C[2]), "body", pose=P)
    moan = k.slab(k.circle2(.040, 14), .012, .004, [k.circle2(.026, 14)], 1, "bone", False).scale(1, 1, 1.35)
    p.add(g, (moan + k.disc(.028, "led_white", 14, .004).scale(1, 1, 1.35)).at(.006, y - .072, C[2] - .098))
    e = m.part("eye_pair", (0, y - .07, C[2] + .035), "head", pose=P)
    lid = [(-.058, -.044), (.050, -.052), (.056, .010), (-.050, .050)]
    lamp = k.slab(lid, .022, .008, mat="led_white", back=False).at(.082, 0, 0)
    e.add(lamp.both().at(0, y - .062, C[2] + .045))


def _hand(s):
    """Drive-power connector hung from the wrist, wires for fingers."""
    g = k.box(.17, .085, .10, .012, 2, "bone").at(0, 0, -.05) + k.row(k.quad(.024, .05, "black_glass"), 4, (.038, 0, 0)).at(0, -.0428, -.055)
    for i, c in enumerate(("yellowed", "graphite", "graphite", "oxblood")):
        x = (i - 1.5) * .042
        g += k.tube([(x, 0, -.09), (x * 1.3, -.05, -.15), (x * 1.7, -.055, -.22 - .02 * (i % 2)), (x * 1.8, -.02, -.29 - .03 * (i % 2))], .0125, 6, c, 3)
        g += k.cyl(.010, .055, .002, 6, "gold_pin", .004).rx(170).at(x * 1.8, -.02, -.28 - .03 * (i % 2))
    return g.rot(z=s * 12)


def _arms(m):
    """The traditional pose."""
    for name, s, up in (("arm_L", 1, .0), ("arm_R", -1, .10)):
        sh, el, wr = (s * .43, C[1] - .03, 1.22), (s * .76, C[1] - .02, 1.22 + up), (s * .80, C[1] - .24, 1.54 + up)
        a = m.part(name, sh, "body", pose=P)
        g = k.joint(.045, .08, "graphite", "brass").at(*sh)
        g += k.gooseneck([sh, (s * .60, C[1] - .02, 1.13 + up * .5), el, (s * .82, C[1] - .12, 1.40 + up), wr], .034, "ribbon", 26)
        for t, r in ((.62, .05), (.74, .04)):
            g += k.lumpy(k.sphere(r, 10, 6, "frost"), .018, 14, int(t * 10)).at(s * t, C[1] - .07, 1.19 + up)
        a.add(g, _hand(s).at(*wr))


def _shroud(m):
    """Ribbon cables for a winding sheet, frosted stiff, trailing over the floor."""
    top = P((0, .04, .92))
    core = k.tube([P((0, .16, 1.26)), (-.02, .16, .84), (.03, .20, .44), (.02, .32, .10), (.12, .56, .04), (.34, .72, .035)], .085, 10, "graphite", 4, size=lambda t: 1.1 - .72 * t)
    m.parts["body"].geo = m.parts["body"].geo + core
    specs = (("1", -.30, -.03, (-.42, .02, .58), (-.38, .05, .26), (-.56, -.06, .05), (-.84, -.12, .04), "ribbon", .26),
             ("2", .27, -.08, (.36, -.08, .60), (.31, -.02, .28), (.46, -.16, .05), (.68, -.38, .04), "frost", .30),
             ("3", -.03, -.12, (-.07, -.22, .58), (.0, -.17, .28), (-.12, -.36, .05), (-.24, -.66, .04), "ribbon", .32),
             ("4", .24, .12, (.36, .24, .62), (.28, .28, .30), (.46, .46, .05), (.74, .58, .04), "frost", .30),
             ("5", -.18, .18, (-.26, .32, .62), (-.16, .40, .30), (-.36, .62, .05), (-.58, .80, .04), "ribbon", .30),
             ("6", -.20, -.09, (-.28, -.14, .60), (-.18, -.10, .34), (-.30, -.22, .16), (-.40, -.34, .10), "frost", .22))
    for key, x, y, a, b, c, d, mat, w in specs:
        at = P((x, y, .97))
        p = m.part(f"cable_{key}", at, "body")
        out = (d[0] - b[0], d[1] - b[1], .55)
        p.add(k.ribbon([at, a, b, c, d], w, 8, up=out, mat=mat, stripe="oxblood" if mat == "ribbon" else "teal", sub=6, t=.008))
