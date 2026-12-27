"""Condensate Tick: a frosted reservoir on needles. It is wearing part of somebody's firewall."""
import math

import kit as k
from models.fan_wraith import icicle

SHOT = dict(az=24, el=11)
C = (0, .16, .74)
R = .43


def build():
    m = k.Model("ice_tick", "enemy")
    m.part("body", C).add(_tank().at(*C), _frost().at(*C), _bricks().at(*C))
    _head(m)
    _legs(m)
    m.marker("fx_cast", (0, -.75, .62))
    m.marker("fx_hit", (0, -.3, .8))
    return m


def _tank():
    """Expansion tank, two thirds full of somebody else."""
    lvl = math.acos(-.10 / R)
    shell = [(R * math.sin(lvl + (math.pi - lvl) * i / 6), -R * math.cos(lvl + (math.pi - lvl) * i / 6)) for i in range(6)] + [(0, R)]
    g, ri = k.lathe(shell, 32, "clear_tint", sharp=80), R
    prof = [(ri * math.sin(a), -ri * math.cos(a)) for a in (math.acos(-.10 / ri) * i / 9 for i in range(10))]
    g += k.lathe([(0, prof[0][1])] + prof[1:], 26, "teal", sharp=60)
    g += k.ringcyl(R * 1.035, R * .97, .07, .010, 32, "dark_steel").at(0, 0, -.035) + k.ring(k.bolt(.018, .014, "brass").at(0, -R * 1.035, 0), 10, start=18)
    # filler neck and cap
    g += k.cyl(.13, .10, .012, 20, "bone").at(0, .02, R - .035) + k.cyl(.155, .085, .016, 20, "orange").at(0, .02, R + .06)
    g += k.ring(k.box(.022, .022, .07, .004, 1, "orange").at(.158, 0, 0), 14).at(0, .02, R + .102) + k.print_text("COLD", .075, "paper").face("top").at(0, .02, R + .1455)
    for i in range(5):  # level marks
        z = -.24 + i * .085
        r = math.sqrt(max(R * R - z * z, 0)) * 1.004
        g += k.quad(.10 if i % 2 == 0 else .06, .013, "bone").rot(x=-math.degrees(math.asin(z / R))).at(0, -r, z).rz(43)
    g += k.pipe([(0, R * .9, -.12), (0, R * 1.16, -.10), (0, R * 1.20, .06), (0, R * .96, .16)], .035, "copper", seg=10)
    for x, z, r in ((.10, .02, .026), (.17, -.08, .018), (-.06, -.04, .020), (.21, .0, .013)):
        g += k.sphere(r, 9, 6, "frost").at(x, -math.sqrt(R * R - x * x - z * z) * .955, z)
    return g


def _frost():
    prof = [(R * 1.03 * math.cos(a), R * 1.03 * math.sin(a)) for a in (math.radians(34 + 9.5 * i) for i in range(5))]
    g = k.lumpy(k.lathe(prof + [(.10, R * 1.02)], 30, "frost", sharp=80), .045, 7, 2)
    for i in range(13):
        a = math.tau * i / 13 + .2
        g += icicle(.026 + .008 * (i % 3), .10 + .07 * ((i * 5) % 4) / 2, ("ice", "frost", "ice")[i % 3]).at(R * .90 * math.cos(a), R * .90 * math.sin(a), R * .47)
    return g


def _bricks():
    """Firewall, second hand. Worn over the shoulders."""
    g = k.Geo()
    for row, (z, off, gone) in enumerate(((.055, 0, (6,)), (.155, 11, (0,)), (.25, 0, (0, 1, 5, 6)))):
        for i in (i for i in range(7) if i not in gone):
            r = R * 1.10 + .012 * ((i * 3 + row) % 3)
            c = ("oxblood", "orange", "oxblood", "oxblood", "rust")[(i * 2 + row) % 5]
            tilt = math.degrees(math.asin(max(-.9, z / R))) * .7
            g += k.box(.085, .165, .092, .012, 1, c).rot(y=-tilt).at(math.sqrt(r * r - z * z * .9), 0, z).rz(32 + (i - 3) * 22 + off)
    return g


def _head(m):
    """Small, low and all business."""
    at = (0, -.24, .60)
    pose = k.Pose(x=8, z=16, about=at, scale=1.28)
    h = m.part("head", at, "body")
    g = k.hull([(-.13, .0, -.08), (.13, .0, -.08), (-.15, .0, .10), (.15, .0, .10), (-.075, -.27, -.05), (.075, -.27, -.05), (-.085, -.27, .055), (.085, -.27, .055), (0, -.10, .145)], .022, 2, "graphite")
    g += k.cyl(.13, .12, .014, 20, "dark_steel").stand("back").at(0, -.04, .01)
    # syringe snout: barrel, collar, needle
    g += k.cyl(.052, .15, .008, 16, "bone").stand("front").at(0, -.25, 0) + k.cyl(.036, .07, .006, 12, "brass").stand("front").at(0, -.39, 0)
    g += k.cyl(.013, .34, .002, 8, "steel", .005).aim((0, -1, -.16)).at(0, -.45, 0) + k.lathe([(0, 0), (.018, .02), (.012, .04), (0, .068)], 8, "teal", sharp=80).at(0, -.785, -.125)
    g += k.Geo.join(k.antenna(.16, .006, 2, tip="orange").rot(x=30, y=s * 26).at(s * .07, -.10, .11) for s in (1, -1))
    h.add(pose(g.at(*at)))
    eyes = k.Geo()
    for x, z, r, y in ((.095, .055, .044, -.165), (.050, .100, .020, -.195), (.128, .105, .015, -.085)):
        eyes += k.led(r, "led_red", "steel").rot(x=-22, z=26).at(x, y, z).both()
    m.part("eye_set", pose((0, -.44, .66)), "head").add(pose(eyes.at(*at)))
    for name, s in (("jaw_L", 1), ("jaw_R", -1)):
        p = (s * .07, -.44, .545)
        m.part(name, pose(p), "head").add(pose(k.claw(.16, .024, 60, "copper", 7).rot(x=140, z=s * -12).at(*p)))


def _legs(m):
    """Eight hypodermic needles, two of them bent."""
    spec = ((-52, .86, .40, .98), (-18, .92, .36, 1.02), (18, .90, .36, .98), (52, .88, .42, .94))
    for i, (deg, reach, mid, kz) in enumerate(spec):
        for s, key in ((1, "L"), (-1, "R")):
            a = math.radians(deg + (4 if s > 0 else -3))
            u = (s * math.cos(a), math.sin(a))
            hip = (C[0] + u[0] * R * .98, C[1] + u[1] * R * .98, C[2] - .06)
            knee = (C[0] + u[0] * (R + mid * .62), C[1] + u[1] * (R + mid * .62), kz + (.05 if (i + (s > 0)) % 2 else -.03))
            tip = (C[0] + u[0] * reach * 1.02, C[1] + u[1] * reach * 1.02, 0.0)
            d = tuple(tip[j] - knee[j] for j in range(3))
            collar = tuple(knee[j] + d[j] * .40 for j in range(3))
            g = k.joint(.042, .085, "graphite", "steel", axis="y").at(*hip) + k.segment(hip, knee, .030, .024, "steel", "tube") + k.sphere(.040, 12, 7, "graphite").at(*knee)
            g += k.cyl(.027, math.dist(knee, collar), .005, 10, "bone", .024).aim(d).at(*knee) + k.cyl(.034, .03, .006, 10, "orange" if i == 0 else "teal").aim(d).at(*collar)
            g += k.cyl(.013, math.dist(collar, tip), .001, 7, "steel", .002).aim(d).at(*collar)
            g += k.lumpy(k.sphere(.050, 10, 6, "frost", .7), .018, 14, i).at(knee[0], knee[1], knee[2] + .025)
            m.part(f"leg_{key}{i + 1}", hip).add(g)
