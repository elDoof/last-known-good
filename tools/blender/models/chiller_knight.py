"""Chiller Knight: radiator for a shield, pipework for a lance. The door behind it froze shut in 2003."""
import math

import kit as k
from models.fan_wraith import SPIN, icicle

SHOT = dict(az=24, el=6)
P = k.Pose(x=3, y=-2, z=14, about=(0, 0, 1.0))


def build():
    m = k.Model("chiller_knight", "elite")
    m.part("body", (0, 0, 1.0), pose=P).add(_cuirass(), _tassets(), _condenser())
    fan = k.fan(.50, .09, 7, frame="graphite", blade="teal", hub_label="label", thick=.006)
    at = (.05, -.275, 1.50)
    m.parts["body"].add(fan.only("shroud").at(*at), k.fan_guard(.225, 4, .006, "steel").at(at[0], at[1] - .10, at[2]))
    m.part("fan_chest", at, "body", rot=SPIN, pose=P).add_local(fan.only("rotor"))
    _helm(m)
    _shield(m)
    _lance(m)
    _legs(m)
    m.marker("fx_cast", P((0, -1.0, 1.5)))
    m.marker("fx_hit", P((0, -.4, 1.5)))
    return m


def _cuirass():
    """Packaged chiller unit, white enamel, worn as a breastplate."""
    g = k.box(.84, .54, .68, .06, 3, "bone", taper=(1.18, 1.06)).at(0, 0, 1.50)
    bell = [(.27, 0), (.30, .025), (.27, .05), (.30, .075), (.27, .10), (.30, .125), (.27, .15), (.30, .175), (.28, .20)]
    g += k.lathe(bell, 20, "rubber", sharp=30).scale(1, .82, 1).at(0, 0, .98) + k.box(.62, .46, .18, .04, 2, "dark_steel").at(0, 0, .93)
    g += k.lathe([(.30, 0), (.27, .06), (.215, .10), (.20, .10)], 22, "steel", edge=(1,)).scale(1, .86, 1).at(0, 0, 1.82)
    g += k.label(.20, .12, "R-22", bar="teal", lines=2, seed=3).rot(x=-3).at(-.33, -.282, 1.26) + k.hazard(.30, .05).rot(x=-3).at(.20, -.276, 1.21)
    g += k.vents(.30, .34, 6, "bone").face("left").rot(y=-6).at(.458, .02, 1.50) + k.vents(.30, .34, 6, "bone").face("right").rot(y=6).at(-.458, .02, 1.50)
    for s in (-1, 1):  # pauldrons: insulated valve domes
        dome = k.lathe([(.275, 0), (.285, .04), (.262, .13), (.19, .21), (.085, .25), (0, .255)], 22, ["teal", "bone", "bone", "bone", "bone"], edge=(0,), sharp=70)
        g += (dome + k.bolt(.035, .03, "brass").face("top").at(0, 0, .25)).rot(y=s * 24).at(s * .57, 0, 1.70)
        g += k.lumpy(k.sphere(.17, 14, 8, "frost", .36), .035, 9, 3 + s).rot(y=s * 16).at(s * .58, .05, 1.925)
        g += k.Geo.join(icicle(.022, l).at(s * x, y, 1.70) for x, y, l in ((.73, -.17, .15), (.80, -.06, .24), (.79, .10, .13)))
    return g


def _tassets():
    """Lagging plates hung from the belt, and the notice for the door."""
    o = [(-.13, 0), (.13, 0), (.145, -.24), (.07, -.36), (-.07, -.36), (-.145, -.24)]
    plate = k.slab(o, .035, .012, mat="bone") + k.quad(.25, .03, "teal", 0, -.045, .0358) + k.screws(.18, .0, .012).at(0, -.035, -.10)
    g = plate.rot(x=-14).at(.17, -.235, .97) + plate.rot(x=-14).at(-.17, -.235, .97)
    g += plate.rz(90).rot(y=-16).at(.32, .0, .97) + plate.rz(-90).rot(y=16).at(-.32, .0, .97) + plate.rz(180).rot(x=12).at(0, .235, .97)
    g += k.label(.19, .13, "KEEP SHUT", bar="oxblood", lines=1, seed=6).rot(x=-14, y=5).at(.17, -.326, .765)
    g += k.gauge(.075, rim="brass", needle=.08).at(0, -.232, .94)
    return g


def _condenser():
    """The working half: a serpentine coil on the back, hoses to the gauntlets."""
    pts, n = [], 6
    for i in range(n):
        z, s = 1.22 + i * .105, 1 if i % 2 else -1
        pts += [(-s * .30, .345, z), (s * .30, .345, z), (s * .345, .345, z + .052)]
    g = k.tube(pts[:-1], .026, 7, "copper", 3) + k.row(k.box(.012, .10, .66, 0, 1, "steel"), 9, (.066, 0, 0)).at(0, .345, 1.49)
    return g + k.cyl(.11, .30, .03, 18, "graphite").at(-.16, .40, .94) + k.cyl(.075, .24, .03, 16, "oxblood").at(.14, .38, .96)


def _helm(m):
    """Hermetic compressor can. The weld flange makes a very good visor hinge."""
    z = 1.90
    h = m.part("head", (0, 0, z - .02), "body", pose=P)
    prof = [(.15, 0), (.205, .03), (.215, .19), (.250, .195), (.250, .230), (.215, .235), (.212, .33), (.175, .42), (.095, .475), (0, .485)]
    g = k.lathe(prof, 28, ["bone"] * 2 + ["steel"] * 3 + ["bone"] * 4, edge=(2, 4), sharp=60)
    slit = k.lathe([(.220, .245), (.219, .325)], 14, "black_glass", arc=128, sharp=80).rz(-154)
    g += slit + k.box(.035, .05, .30, .010, 1, "brass").rot(x=-2).at(0, -.222, .20) + k.Geo.join(k.disc(.011, "black_glass", 8, .002).at(0, -.215, zz).rz(a) for a in (-44, -32, -20, 20, 32, 44) for zz in (.07, .11, .15))
    for s in (-1, 1):
        g += k.lathe([(.05, 0), (.05, .025), (.03, .04), (0, .042)], 12, "brass", edge=(1,)).stand("left" if s > 0 else "right").at(s * .213, 0, .21)
    h.add(g.at(0, 0, z))
    eye = k.slab([(-.050, -.020), (.050, -.012), (.050, .022), (-.050, .008)], .008, .002, mat="led_white", back=False).at(0, -.2215, .287)
    m.part("eye_pair", (0, 0, z + .28), "head", pose=P).add((eye.rz(24) + eye.mirror().rz(-24)).at(0, 0, z))
    crest = k.Geo()
    for i in range(10):  # condenser brush for a plume
        a = math.radians(66 + i * 15)
        d = (0, -math.cos(a), math.sin(a))
        l = .30 + .16 * math.sin(math.pi * (i + 1.2) / 11)
        root = (0, .02 - .10 * math.cos(a), z + .37 + .09 * math.sin(a))
        mid = (0, root[1] + d[1] * l * .6, root[2] + d[2] * l * .6)
        tip = (0, root[1] + d[1] * l + .10, root[2] + d[2] * l - .06)
        crest += k.tube([root, mid, tip], .040, 6, "teal" if i % 3 else "frost", 3, size=lambda t: (.55 + 1.0 * math.sin(math.pi * min(t + .12, 1)) ** .8, 1))
    h.add(crest)
    h.add(k.box(.05, .34, .05, .012, 1, "brass").rot(x=-18).at(0, .06, z + .465))


def _shield(m):
    """Car-sized radiator core with a snowflake for arms. Nobody has issued it a coat."""
    sh, el, wr = (-.60, 0, 1.70), (-.84, -.16, 1.36), (-.56, -.48, 1.24)
    a = m.part("arm_R", sh, "body", pose=P)
    a.add(k.limb([sh, el, wr], .075, .84, "dark_steel", "copper", "steel"), k.hand(.17, "fist", "bone", "graphite").mirror().aim((0, -1, .1)).at(*wr))
    w, h, d = .92, 1.22, .10
    g = k.box(w - .10, .03, h - .16, 0, 1, "black_glass").at(0, .02, 0)
    g += k.row(k.box(.026, .07, h - .16, 0, 1, "steel"), 12, (.069, 0, 0)) + k.row(k.box(w - .12, .062, .007, 0, 1, "teal"), 26, (0, 0, .041))
    for s in (-1, 1):
        g += k.box(.055, d, h, .012, 2, "bone").at(s * (w / 2 - .03), 0, 0)
        tank = k.capsule(.085, w + .04, 14, 3, "bone").stand("left").at(-(w + .04) / 2, 0, s * h / 2)
        g += tank.scale(1, .9, 1) + k.row(k.box(.04, .20, .19, .010, 1, "dark_steel"), 3, (.33, 0, 0)).at(0, 0, s * h / 2)
    g += k.cyl(.052, .12, .010, 14, "copper").stand("front").at(w / 2 - .13, -.06, h / 2) + k.cyl(.062, .035, .008, 14, "brass").stand("front").at(w / 2 - .13, -.15, h / 2)
    boss = k.lathe([(.27, 0), (.27, .03), (.245, .05), (.0, .055)], 28, ["brass", "brass", "teal"], edge=(1,)).stand("front").at(0, -.035, .06)
    arm = k.quad(.034, .20, "bone", 0, .115, .056) + k.quad(.10, .024, "bone", 0, .15, .0565).ry(0) + k.quad(.065, .022, "bone", 0, .10, .0565)
    g += boss + k.ring(arm, 6, "y").at(0, -.035, .06)
    g += k.Geo.join(icicle(r, l).at(x, y, -h / 2 - .06) for x, y, r, l in ((-.40, 0, .034, .22), (-.27, .02, .026, .13), (-.12, -.03, .036, .30), (.05, .0, .024, .15), (.22, -.02, .038, .34), (.36, .01, .028, .19)))
    g += k.lumpy(k.sphere(.20, 16, 8, "frost", .40), .04, 8, 2).scale(1.3, .75, 1).at(-.22, 0, h / 2 + .06) + k.lumpy(k.sphere(.14, 14, 7, "frost", .5), .035, 9, 5).at(.40, 0, h / 2 + .05)
    g += k.lumpy(k.sphere(.12, 12, 7, "frost", .8), .03, 10, 8).at(-w / 2 + .06, -.03, -h / 2 + .10)
    a.add(g.rot(x=-5, y=3, z=10).at(-.50, -.70, 1.16))
    m.part("cable_hose", (-.34, .30, 1.62), "body", pose=P).add(
        k.cable((-.34, .30, 1.62), (-.92, -.42, 1.80), .030, a_dir=(-.30, .30, .25), b_dir=(-.12, .40, .15), mat="graphite", seg=8, n=12) + k.cable((-.92, -.42, 1.80), (-.16, -.66, 1.76), .030, a_dir=(.05, -.14, .02), b_dir=(-.1, -.12, .16), mat="graphite", seg=8, n=8))


def _lance(m):
    """Two and a half metres of condemned pipework with a nozzle at the polite end."""
    sh, el, wr = (.60, 0, 1.70), (.92, .22, 1.36), (.90, -.02, 1.18)
    a = m.part("arm_L", sh, "body", pose=P)
    a.add(k.limb([sh, el, wr], .075, .84, "dark_steel", "copper", "steel"), k.box(.17, .17, .24, .03, 2, "bone", taper=(.8, .8)).aim((-.02, -.24, -.18)).at(.915, .10, 1.27))
    g = k.lathe([(0, 0), (.035, .03), (.05, .10), (.036, .14)], 12, "brass", sharp=60) + k.cyl(.034, .92, .004, 12, "bone").at(0, 0, .12) + k.cyl(.046, .30, .012, 12, "rubber").at(0, 0, .98)
    g += k.lathe([(.05, 0), (.075, .03), (.20, .14), (.205, .165), (.185, .16), (.05, .05)], 22, ["steel", "steel", "orange", "steel", "steel"], edge=(2, 3), sharp=60).at(0, 0, 1.27)
    g += k.cyl(.058, .66, .006, 14, "copper").at(0, 0, 1.30)
    for z in (1.46, 1.74, 1.98):
        g += k.cyl(.098, .035, .008, 16, "dark_steel").at(0, 0, z) + k.ring(k.cyl(.012, .055, 0, 6, "steel").at(.078, 0, z - .010), 6)
    g += k.lathe([(.075, 0), (.066, .10), (.034, .44), (.040, .46), (.040, .50), (.022, .52)], 14, "steel", edge=(2, 3)).at(0, 0, 2.0)
    g += k.lathe([(.034, 0), (.030, .06), (.012, .20), (0, .28)], 6, "ice", sharp=20).at(0, 0, 2.50)
    g += k.lumpy(k.sphere(.075, 12, 7, "frost", 1.2), .025, 12, 1).at(.02, 0, 2.06) + k.Geo.join(icicle(.016, l).at(x, y, 1.44) for x, y, l in ((.07, -.05, .13), (-.05, -.07, .19), (.0, .08, .10)))
    # valve on the shaft
    wheel = k.torus(.075, .014, 18, 6, "orange") + k.ring(k.box(.075, .018, .012, 0, 1, "orange").at(.0375, 0, 0), 4) + k.cyl(.018, .10, .003, 8, "brass").at(0, 0, -.09)
    g += wheel.stand("front").at(0, -.145, 1.61)
    a.add(k.hand(.17, "grip", "bone", "graphite").rot(x=74, z=-6).at(.90, .02, 1.17))
    posed = P(g.rot(x=4, y=3).at(.90, -.10, .04))
    a.geo = a.geo + posed.at(0, 0, -posed.bounds()[0][2])


def _legs(m):
    """Lagged pipe, elbow joints, steel toecaps."""
    for name, s, y, yaw in (("leg_L", 1, -.22, 20), ("leg_R", -1, .14, -2)):
        hip, knee, x = (s * .21, 0, .92), (s * .26, y * .7 - .06, .55), s * .28
        g = k.joint(.10, .24, "dark_steel", "brass").at(*hip) + k.segment(hip, knee, .135, .115, "putty_dark", "tube")
        g += k.joint(.105, .23, "copper", "steel").at(*knee) + k.dome(.105, .07, 16, 4, "bone").stand("front").at(knee[0], knee[1] - .07, knee[2] + .01)
        shin = k.box(.26, .27, .40, .045, 3, "bone", taper=(.84, .88)).at(0, 0, .31) + k.vents(.13, .16, 4, "bone").rot(x=3).at(0, -.128, .31)
        shin += k.box(.275, .285, .035, .012, 1, "teal").at(0, 0, .15)
        shin += k.box(.27, .34, .10, .03, 2, "dark_steel", taper=(.86, .8), shift=(0, .03)).at(0, -.05, .10) + k.box(.25, .16, .085, .03, 2, "steel", taper=(.8, .6), shift=(0, .02)).at(0, -.25, .075)
        shin += k.box(.29, .52, .04, .012, 1, "rubber").at(0, -.08, .02)
        shin += k.lumpy(k.sphere(.09, 12, 6, "frost", .6), .025, 11, 4 + s).at(s * .09, -.10, .14)
        m.part(name, hip).add(g + shin.rz(yaw).at(x, y, 0))
