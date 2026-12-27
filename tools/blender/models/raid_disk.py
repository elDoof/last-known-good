"""RAID Triplet: one of three identical drives in caddies. All three labels say 1 of 3. Arms out, ready to be plugged into its brothers."""
import kit as k
from models.fan_wraith import SPIN

SHOT = dict(az=24, el=6)
W, H, D, Z0 = .92, 1.34, .30, .78
CZ = Z0 + H / 2
EYE = (0, -.03, CZ + .20)
P = k.Pose(x=4, y=-3, z=16, about=(0, 0, .7))


def build():
    m = k.Model("raid_disk", "elite")
    m.part("body", (0, 0, .78), pose=P).add(_casting(), _internals(), _caddy(), _rear())
    r = m.part("reel_platter", EYE, "body", rot=SPIN, pose=P)
    r.add_local(_platter())
    _lid(m)
    _jaw(m)
    _arms(m)
    _legs(m)
    m.marker("fx_cast", P((0, -.6, 1.6)))
    m.marker("fx_hit", P((0, -.3, 1.5)))
    return m


def _casting():
    well = k.rect2(.80, 1.12, (.07, .07, .37, .37), 7, 0, .055)
    g = k.slab(k.rect2(W, H, .05, 3), D, .022, [well], 2, "steel").at(0, D / 2, CZ)
    g += k.slab(well, .02, 0, mat="putty_dark", back=False).at(0, .10, CZ)
    g += k.Geo.join(k.screw(.022, "dark_steel").at(x, -D / 2, CZ + z) for x, z in ((-.41, .62), (.41, .62), (-.41, -.52), (.41, -.52), (.42, .02)))
    return g


def _platter():
    """The eye. Mirror sclera, printed iris, a spindle that glows when it is thinking."""
    g = k.platter(.355, 2, .035).stand("front")
    y = .035 * 2.2 + .0142 + .001
    g += k.slab(k.circle2(.205, 30), .006, .001, [k.circle2(.135, 24)], 1, "teal", False).at(0, -y + .006, 0)
    g += k.slab(k.circle2(.137, 24), .020, .005, mat="graphite", back=False).at(0, -y, 0) + k.dome(.078, .035, 18, 3, "led_red", base=False).stand("front").at(0, -y - .018, 0)
    # one scratch, so you can see it turn
    return g + k.quad(.010, .11, "oxblood", .0, .275, .0755).ry(20) + k.quad(.006, .07, "graphite", .0, .26, .0755).ry(152)


def _internals():
    """Voice coil and head stack, reaching up like a hand to a tired face."""
    g = k.actuator(.50, 2, .045, "steel").stand("front").ry(180 + 21).at(.20, .07, CZ - .33)
    g += k.box(.30, .07, .20, .03, 2, "dark_steel").at(.22, .06, CZ - .43) + k.screws(.20, .10, .014).at(.22, .025, CZ - .43)
    g += k.ribbon([(.10, .02, CZ - .30), (-.06, -.03, CZ - .26), (-.18, .02, CZ - .34), (-.26, .06, CZ - .42)], .08, 6, up=(0, -1, .1), stripe=None, mat="copper", sub=4)
    return g + k.box(.18, .06, .12, .010, 1, "bone").at(-.28, .06, CZ - .42) + k.chip_qfp(.10, 5, .02).stand("front").at(-.28, .03, CZ - .42)


def _caddy():
    """Hot-swap tray: rails, bezel, latch, lamps."""
    g = k.Geo()
    for s in (-1, 1):
        rail = k.box(.045, D + .06, H + .02, .014, 2, "graphite").at(s * (W / 2 + .025), .0, CZ)
        rail += k.Geo.join(k.disc(.026, "black_glass", 10, .0012).face("left" if s > 0 else "right").at(s * (W / 2 + .0475), .09, CZ + z) for z in (-.45, -.15, .15, .45))
        g += rail + k.box(.05, .10, .12, .016, 2, "orange").at(s * (W / 2 + .03), -.10, CZ + H / 2 - .09)
    side = k.label(.40, .20, "1 OF 3", bar="teal", lines=2, seed=8).ry(90) + k.barcode(.30, .07, 4).ry(90).at(.0, 0, -.36)
    g += side.face("left").at(W / 2 + .048, -.03, CZ + .26)
    bez = k.box(W + .12, D + .10, .25, .035, 3, "graphite").at(0, -.01, Z0 + .055)
    bez += k.led(.020, "led_amber").at(.44, -.21, Z0 + .10) + k.led(.020, "led_white").at(.44, -.21, Z0 + .03)
    g += bez + k.slab(k.rect2(.70, .125, .03, 3), .006, 0, mat="black_glass", back=False).at(-.04, -.2095, Z0 + .075)
    # gold contacts for an upper row of teeth
    g += k.row(k.box(.052, .022, .055, .005, 1, "gold_pin", taper=(1.2, 1)), 9, (.072, 0, 0)).at(-.04, -.220, Z0 + .110)
    top = k.box(W + .10, D + .04, .07, .02, 2, "graphite").at(0, 0, CZ + H / 2 + .025)
    return g + top + k.handle(.46, .10, .020, "steel").rx(-90).at(0, .02, CZ + H / 2 + .05)


def _rear():
    """Controller board and the connector that makes them one drive."""
    g = k.pcb(.74, .92, .016, seed=17, traces=16, parts=7).face("back").at(0, D / 2, CZ - .02) + k.chip_qfp(.20, 8, .03, text="0").stand("back").at(.08, D / 2 + .016, CZ + .12)
    g += k.box(.46, .10, .12, .012, 1, "graphite").at(-.06, D / 2 + .05, CZ - .52) + k.row(k.box(.016, .02, .05, 0, 1, "gold_pin"), 14, (.028, 0, 0)).at(-.06, D / 2 + .102, CZ - .52)
    return g + k.label(.26, .16, "DO NOT SEPARATE", bar="oxblood", lines=2, seed=5).face("back").at(-.20, D / 2 + .0175, CZ + .34)


def _lid(m):
    """What is left of the cover, bent down over the eye like a bad night's sleep."""
    o = [(-.405, -.04), (.405, .10), (.41, .20), (.36, .33), (.24, .415), (-.24, .415), (-.36, .33), (-.41, .20)]
    g = k.slab(o, .022, .006, mat="steel").at(0, -D / 2 + .004, CZ + .235)
    g += k.label(.34, .17, "1 OF 3", bar="orange", lines=1, seed=2).rot(y=-4).at(.02, -D / 2 - .018, CZ + .47)
    g += k.Geo.join(k.screw(.018).at(x, -D / 2 - .018, CZ + z) for x, z in ((-.30, .47), (.30, .47), (-.36, .25)))
    # moulded brow along the cut edge
    a, b = (-.40, -D / 2 - .02, CZ + .212), (.40, -D / 2 - .02, CZ + .350)
    m.parts["body"].add(g, k.segment(a, b, .026, .026, "graphite", "box", up=(0, -1, 0)))


def _jaw(m):
    """Ejector latch. Pull to remove. It would rather you did not."""
    at = (-.04, -.16, Z0 - .02)
    j = m.part("jaw", at, "body", pose=P)
    lev = k.box(.66, .10, .062, .018, 2, "orange").at(-.04, -.235, Z0 + .004) + k.box(.26, .03, .030, .008, 1, "graphite").at(-.04, -.29, Z0 + .004)
    j.add(lev + k.row(k.box(.052, .022, .040, .005, 1, "gold_pin", taper=(.7, 1)), 8, (.072, 0, 0)).at(-.04, -.222, Z0 + .050))


def _arms(m):
    """One plug, one socket. In a row of three it all makes sense."""
    for name, s in (("arm_L", 1), ("arm_R", -1)):
        sh, el, wr = (s * .52, .02, CZ + .26), (s * .80, .10, CZ - .02), (s * .98, -.16, CZ + .16)
        a = m.part(name, sh, "body", pose=P)
        g = k.limb([sh, el, wr], .062, .86, "steel", "graphite", "orange", style="tube") + k.cyl(.10, .06, .012, 16, "dark_steel").stand("left" if s > 0 else "right").at(s * .475, .02, CZ + .26)
        g += k.hand(.15, "fist", "graphite", "rubber").rot(x=18, z=s * 70).at(*wr) if s > 0 else k.hand(.15, "fist", "graphite", "rubber").mirror().rot(x=18, z=s * 70).at(*wr)
        x, y, z = wr[0] + s * .11, wr[1] - .03, wr[2] + .13
        if s > 0:
            con = k.box(.20, .12, .25, .020, 2, "oxblood") + k.box(.12, .055, .20, .008, 1, "graphite").at(.13, 0, 0) + k.row(k.box(.09, .012, .014, 0, 1, "gold_pin"), 6, (0, 0, .028)).at(.14, -.030, 0)
        else:
            con = k.box(.22, .13, .27, .020, 2, "bone") + k.quad(.070, .21, "black_glass").face("right").at(-.111, 0, 0) + k.box(.03, .14, .28, .008, 1, "oxblood").at(-.06, 0, 0)
        a.add(g, con.rot(y=-s * 6).at(x, y, z))
        end = (s * .34, D / 2 + .05, CZ - .40)
        m.part(f"cable_{'L' if s > 0 else 'R'}", end, "body", pose=P).add(
            k.cable(end, (x - s * .08, y + .06, z - .06), .030, a_dir=(s * .42, .42, -.25), b_dir=(-s * .02, .34, -.22), mat="oxblood" if s > 0 else "graphite", seg=8, n=14))


def _legs(m):
    for name, s, y in (("leg_L", 1, -.10), ("leg_R", -1, .06)):
        hip, knee = (s * .25, 0, Z0 - .05), (s * .30, y - .07, .42)
        g = k.joint(.085, .22, "graphite", "steel").at(*hip) + k.segment(hip, knee, .075, .065, "steel", "plate") + k.joint(.075, .20, "dark_steel", "orange").at(*knee)
        g += k.segment(knee, (s * .30, y, .10), .066, .085, "graphite", "box") + k.foot(.27, .42, .13, "graphite").rz(16).at(s * .31, y, 0)
        g += k.hazard(.20, .045).rot(x=-24).rz(16).at(s * .31 + .06, y - .213, .085)
        m.part(name, hip).add(g)
