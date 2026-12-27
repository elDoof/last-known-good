"""THE SCHEDULER: part time clock, part alarm clock, part octopus. It has you down for four o'clock. It is always four o'clock."""
import math

import kit as k

from models import _common as c

SHOT = dict(az=22, el=5, lens=60)
HEAD, HR = (0, -.16, 3.42), .66
P = k.Pose(x=5, y=-2, z=13, about=(0, 0, .6))


def build():
    m = k.Model("the_scheduler", "boss")
    m.part("body", (0, .05, .6), pose=P).add(_case(), _door(), _shoulders(), _tassets(), _back())
    _pendulum(m)
    _head(m)
    _hands_of_time(m)
    _arms(m)
    _feet(m)
    m.marker("fx_cast", P((0, -1.2, 3.0)))
    m.marker("fx_hit", P((0, -.6, 2.3)))
    return m


# ---------------------------------------------------------------- case
def _case():
    """Longcase body in bone enamel, with a time recorder built into the front."""
    g = k.box(1.12, .84, .24, .05, 3, "bone").at(0, .05, .66) + k.box(1.20, .92, .08, .03, 2, "graphite").at(0, .05, .54)
    g += k.box(.88, .66, 1.40, .05, 3, "bone", taper=(.90, .94)).at(0, .05, 1.46)
    for s in (-1, 1):
        g += k.cyl(.045, 1.22, .01, 12, "brass").at(s * .43, -.27, .84) + k.lathe([(.07, 0), (.075, .03), (.05, .06)], 12, "brass", sharp=40).at(s * .43, -.27, .80) + k.lathe([(.05, 0), (.075, .03), (.07, .06)], 12, "brass", sharp=40).at(s * .42, -.27, 2.02)
        rack = k.Geo()                                    # time cards in their racks, one per victim
        for i in range(5):
            z = 1.02 + i * .19
            rack += k.box(.34, .035, .055, .008, 1, "graphite").at(0, -.018, z) + k.slab(k.rect2(.27, .15, .006, 1), .006, 0, mat=("card_stock", "paper", "card_stock", "yellowed", "card_stock")[i]).at(0, -.022, z + .065) + k.quad(.20, .012, "graphite", 0, z + .100, .0295) + k.quad(.12, .012, "oxblood", -.04, z + .072, .0295)
        g += rack.face("left" if s > 0 else "right").rot(y=-s * 1.8).at(s * .43, .06, 0)
    return g


def _door():
    """Glass door. Behind it, the only thing here that enjoys its work."""
    y = -.285
    g = k.slab(k.rect2(.60, 1.02, .05, 3), .035, .010, [k.rect2(.46, .86, .03, 3)], mat="putty", back=False).at(0, y, 1.36) + k.quad(.48, .88, "black_glass", 0, 1.36).at(0, y + .004, 0)
    g += k.knob(.022, .025, "brass", "graphite").at(.265, y - .03, 1.36)
    g += k.slab(k.rect2(.66, .16, .02, 3), .05, .014, mat="graphite", back=False).at(0, y + .015, 1.985) + k.print_text("NEXT: YOU", .082, "yellowed", "mono").at(0, y - .036, 1.985)
    return g


def _pendulum(m):
    at = (0, -.31, 1.76)
    p = m.part("antenna_pendulum", at, "body", pose=P)
    p.add(k.box(.020, .012, .56, .003, 1, "brass").at(0, -.31, 1.48), k.cyl(.105, .035, .010, 26, "brass").stand("front").at(0, -.295, 1.17), k.disc(.075, "oxblood", 22, .0005).at(0, -.331, 1.17), k.print_text("TICK", .040, "paper").at(0, -.3315, 1.17), k.cyl(.02, .03, .003, 10, "steel").stand("front").at(0, -.30, 1.76))


def _shoulders():
    """Six shoulders, evenly spaced, like appointments."""
    g = k.lathe([(.46, 2.10), (.62, 2.18), (.66, 2.28), (.66, 2.46), (.60, 2.56), (.40, 2.64), (.24, 2.68), (.22, 2.80)], 36, ["graphite", "bone", "bone", "bone", "bone", "bone", "graphite"], sharp=40, edge=(1, 3)).scale(1, .72, 1).at(0, .05, 0)
    g += k.torus(.675, .020, 40, 6, "brass").scale(1, .72, 1).at(0, .05, 2.37)
    g += k.sevenseg("0400", .15, "led_red").at(0, -.415, 2.37) + k.label(.20, .10, "ON TIME", lines=1, seed=4, ink="oxblood").rot(y=-8, z=36).at(.42, -.315, 2.38)
    return g + k.gooseneck([(0, .03, 2.74), (0, .02, 2.90), (0, .0, 3.02)], .17, "dark_steel", 4)


def _tassets():
    """A skirt of days. All of them are taken."""
    g, months = k.Geo(), ("JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC")
    for i in range(14):
        a = -118 + i * 236 / 13
        rad = math.radians(a)
        x, y = math.sin(rad) * .70, -math.cos(rad) * .54 + .05
        page = c.day_page(.30, .36, str((i * 11) % 28 + 1), months[i % 12], ("oxblood", "teal", "graphite")[i % 3])
        g += page.at(0, 0, -.18).rot(x=-13 + (i % 3) * 4, y=((i * 29) % 9 - 4)).rot(z=math.degrees(math.atan2(math.sin(rad) / .54, math.cos(rad) / .70))).at(x, y, .80 + (i % 2) * .035)
    return g + k.torus(.62, .022, 40, 6, "brass").scale(1.06, .82, 1).at(0, .05, .80)


def _back():
    g = k.slab(k.rect2(.66, 1.06, .04, 3), .025, .008, mat="putty").face("back").at(0, .37, 1.42) + k.vents(.40, .30, 6, "putty").face("back").at(0, .395, 1.66)
    g += k.gear(.17, 18, .03, "brass", 5).face("back").at(-.10, .40, 1.22) + k.gear(.10, 12, .03, "steel", 4).face("back").at(.13, .40, 1.08) + k.gear(.07, 10, .03, "copper", 0).face("back").at(.10, .41, 1.30)
    return g + k.cable((0, .44, 1.0), (.55, 1.02, .04), .035, a_dir=(0, .32, 0), b_dir=(-.3, -.05, .20), mat="graphite", seg=8, n=11)


# ---------------------------------------------------------------- head
def _head(m):
    """The winding holes are eyes. The hands are a moustache. The mouth takes cards."""
    x, y, z = HEAD
    h = m.part("head", (0, .0, 2.96), "body", pose=P)
    drum = k.lathe([(HR * .72, -.50), (HR * .96, -.44), (HR * 1.02, -.36), (HR * 1.02, -.04), (HR * 1.0, 0)], 44, "bone", sharp=50, edge=(1, 2)).stand("front").at(x, y, z)
    h.add(drum, c.dial(HR, "bone", "graphite", True, "brass", True).at(x, y, z))
    back = k.lathe([(.18, 0), (.20, .03), (.10, .05), (.05, .16), (.05, .18)], 16, "brass", sharp=40).stand("back").at(x, y + .50, z) + k.slab(k.round2([(-.17, -.07), (.17, -.07), (.17, .07), (-.17, .07)], .06, 3), .03, .010, [k.circle2(.035, 10, -.09, 0), k.circle2(.035, 10, .09, 0)], mat="brass").at(x, y + .70, z)
    h.add(back, k.vents(.44, .20, 5, "bone").face("back").at(x, y + .45, z - .36))
    for s in (-1, 1):                                    # twin bells for ears
        bell = k.lathe([(.235, 0), (.245, .015), (.235, .05), (.19, .13), (.11, .18), (.03, .20), (.03, .24), (0, .25)], 26, "brass", sharp=60, edge=(0, 1))
        h.add((bell + k.cyl(.028, .16, .004, 10, "steel").at(0, 0, -.12)).ry(s * 32).at(x + s * .42, y + .22, z + HR * .95))
        h.add(k.limb([(x + s * .30, y + .40, z - .48), (x + s * .20, y + .30, z - .60)], .05, .9, "dark_steel"))
    ham = m.part("antenna_hammer", (x, y + .22, z + HR), "head", pose=P)
    ham.add(k.cyl(.016, .26, .003, 8, "steel").at(x, y + .22, z + HR - .02), k.cyl(.060, .17, .016, 16, "dark_steel").stand("left").at(x - .085, y + .22, z + HR + .25))
    for name, s in (("eye_L", 1), ("eye_R", -1)):
        at = (x + s * .235, y - .02, z + .185)
        hole = k.circle2(.052, 16, 0, .020)
        e = k.slab(k.circle2(.105, 24), .020, .006, mat="brass", back=False) + k.slab(hole, .004, 0, mat="black_glass", back=False).at(0, -.019, 0) + k.poly([(-.026, .0), (-.040, -.078), (.040, -.078), (.026, .0)], "black_glass", .0235)
        e += k.dome(.032, .018, 12, 3, "led_red", base=False).stand("front").at(0, -.022, .020)
        lid = k.slab([(-.125, .035), (.125, .035 + .055), (.125, .135), (-.125, .115)] if s > 0 else [(-.125, .035 + .055), (.125, .035), (.125, .115), (-.125, .135)], .035, .010, mat="graphite", back=False).at(0, -.016, 0)
        m.part(name, at, "head", pose=P).add((e + lid).at(*at))
    mz = z - .40
    h.add(k.slab(k.rect2(.40, .115, .03, 3), .045, .014, [k.rect2(.33, .046, .012, 2)], mat="graphite", back=False).at(x, y - .012, mz), k.quad(.34, .05, "black_glass", 0, 0, .016).at(x, y, mz))
    # the ticket hangs from the slot by itself; only the lower lip is hinged, from below, so that it opens outwards
    t = m.part("tail_ticket", (x, y - .05, mz), "head", pose=P)
    j = m.part("jaw", (x, y, mz - .10), "head", pose=P)
    card = k.slab(k.rect2(.25, .36, .008, 1), .007, 0, mat="yellowed") + k.quad(.25, .06, "oxblood", 0, -.15, .008) + k.Geo.join(k.quad(.19, .010, "graphite", 0, .06 - i * .042, .008) for i in range(4)) + k.print_text("LATE", .052, "paper").at(0, -.008, -.15)
    t.add(card.rot(x=-24).at(x, y - .115, mz - .15))
    j.add(k.slab(k.rect2(.36, .035, .014, 2), .050, .010, mat="graphite", back=False).at(x, y - .012, mz - .050))


def _hands_of_time(m):
    """Twenty past eight, which is a moustache. The minute hand does not stop for anybody."""
    x, y, z = HEAD
    m.parts["head"].add(c.clock_hand(.36, .075, "graphite", .16, .018).ry(-118).at(x, y - .045, z - .015))
    m.part("prop_minute", (x, y - .07, z - .015), "head", pose=P).add(c.clock_hand(.52, .058, "graphite", .20, .016).ry(120).at(x, y - .070, z - .015), k.cyl(.036, .05, .008, 14, "oxblood").stand("front").at(x, y - .06, z - .015))


# ---------------------------------------------------------------- arms
def _reach(sh, el, wr, s, pose, aim, roll=0, size=.24):
    return k.joint(.095, .16, "graphite", "brass", "y").at(*sh) + c.arm([sh, el, wr], s, .058, pose, size, "bone", "putty_dark", "dark_steel", "brass", aim=aim, roll=roll, joint="graphite", taper=.88)


def _arms(m):
    p = lambda name, sh: m.part(name, sh, "body", pose=P)
    # hand bell, already ringing
    sh, el, wr = (.52, -.06, 2.52), (1.16, .02, 2.78), (1.42, -.22, 3.42)
    bell = k.lathe([(.155, 0), (.165, .012), (.155, .04), (.105, .13), (.085, .21), (.04, .25), (.022, .27)], 24, "brass", sharp=60, edge=(0, 1)) + k.sphere(.036, 10, 7, "dark_steel").at(0, 0, -.015) + k.lathe([(.020, .26), (.030, .30), (.024, .42), (.034, .47), (0, .50)], 12, "oxblood", sharp=60)
    p("arm_L_1", sh).add(_reach(sh, el, wr, 1, "grip", (.10, -.10, 1)), bell.rot(x=180).rot(y=-28, x=10).at(1.36, -.36, 3.98))
    # a cron job, wound and ready
    sh, el, wr = (.62, -.06, 2.36), (1.34, -.14, 2.10), (1.56, -.74, 2.24)
    p("arm_L_2", sh).add(_reach(sh, el, wr, 1, "open", (.05, -1, .10), 180), _small_alarm().rot(z=10).at(1.58, -.94, 2.29))
    # rubber stamp
    sh, el, wr = (.52, -.08, 2.20), (1.02, -.44, 1.66), (.74, -1.02, 1.62)
    stamp = k.lathe([(.035, 0), (.050, .04), (.030, .10), (.032, .18), (.055, .23), (.045, .28), (0, .30)], 14, "oxblood", sharp=60).at(0, 0, .09) + k.box(.27, .16, .07, .014, 2, "sepia").at(0, 0, .055) + k.box(.25, .14, .025, .003, 1, "rubber").at(0, 0, .012)
    p("arm_L_3", sh).add(_reach(sh, el, wr, 1, "grip", (-.1, -1, -.05)), stamp.at(.72, -1.17, 1.33))
    # the big minute hand, used for pointing and for the other thing
    sh, el, wr = (-.52, -.06, 2.52), (-1.14, .0, 2.84), (-1.40, -.24, 3.34)
    p("arm_R_1", sh).add(_reach(sh, el, wr, -1, "grip", (-.10, -.12, 1)), c.clock_hand(1.24, .13, "graphite", .55, .045).rot(x=6, y=-13).at(-1.34, -.38, 3.10))
    # hourglass: nearly
    sh, el, wr = (-.62, -.06, 2.36), (-1.36, -.14, 2.06), (-1.52, -.76, 2.14)
    glass = k.lathe([(.115, 0), (.125, .06), (.105, .14), (.022, .235), (.105, .33), (.125, .41), (.115, .47)], 20, "clear_tint", sharp=80).at(0, 0, .03)
    sand = k.lathe([(.100, 0), (.095, .05), (.012, .13), (.006, .24)], 14, "yellowed", sharp=80).at(0, 0, .035) + k.lathe([(.008, .245), (.045, .285), (0, .287)], 12, "yellowed", sharp=80).at(0, 0, .03)
    frame = k.Geo.join(k.cyl(.155, .03, .008, 20, "sepia").at(0, 0, z) for z in (0, .50)) + k.ring(k.cyl(.012, .48, .002, 8, "brass").at(.135, 0, .025), 3, "z", 30)
    p("arm_R_2", sh).add(_reach(sh, el, wr, -1, "open", (-.05, -1, .10), 180), (glass + sand + frame).rot(y=-5).at(-1.53, -.96, 2.20))
    # your slot
    sh, el, wr = (-.52, -.08, 2.20), (-.98, -.46, 1.62), (-.70, -1.10, 1.76)
    ticket = k.slab(k.rect2(.34, .50, .02, 2), .012, .003, mat="paper") + k.quad(.34, .10, "teal", 0, .19, .013) + k.print_text("YOUR SLOT", .046, "paper").at(0, -.0125, .19) + k.print_text("NOW", .125, "oxblood").at(0, -.0125, .05) + k.Geo.join(k.quad(.24, .012, "graphite", 0, -.08 - i * .04, .013) for i in range(3)) + k.barcode(.24, .06, 3).at(0, -.0125, -.21)
    p("arm_R_3", sh).add(_reach(sh, el, wr, -1, "grip", (.02, -.35, 1)), ticket.rot(x=-10, y=-7, z=-8).at(-.70, -1.22, 2.10))


def _small_alarm():
    """Twin of the cron_job minion, at pocket size."""
    r = .17
    g = k.cyl(r * 1.05, .13, .02, 26, "oxblood").stand("front") + c.dial(r, "bone", "graphite", False, "brass").at(0, -.128, 0)
    g += c.clock_hand(.09, .024, "graphite", .1, .005).ry(-55).at(0, -.135, 0) + c.clock_hand(.13, .018, "graphite", .1, .005).ry(48).at(0, -.141, 0)
    for s in (-1, 1):
        g += k.dome(.075, .06, 14, 3, "brass").ry(s * 34).at(s * .115, -.065, r * .92) + k.cyl(.018, .08, .004, 8, "steel").rot(x=180).ry(-s * 24).at(s * .10, -.065, -r * .86)
    return (g + k.cyl(.010, .07, 0, 6, "steel").at(0, -.065, r)).at(0, .06, r + .09)


def _feet(m):
    """Ball and claw, like all serious furniture."""
    for name, x, y in (("leg_FL", .46, -.30), ("leg_FR", -.46, -.30), ("leg_BL", .46, .38), ("leg_BR", -.46, .38)):
        d = (math.copysign(.12, x), math.copysign(.12, y))
        g = k.tube([(x, y, .56), (x + d[0] * .9, y + d[1] * .9, .46), (x + d[0] * .7, y + d[1] * .7, .28), (x + d[0], y + d[1], .16)], .085, 12, "graphite", 4, size=lambda f: 1.1 - .45 * f)
        ball = k.sphere(.11, 16, 10, "brass").at(x + d[0], y + d[1], .11)
        claws = k.Geo.join(k.claw(.19, .034, 78, "graphite", 7).rot(x=140).rz(a).at(x + d[0] + math.sin(math.radians(a)) * .045, y + d[1] - math.cos(math.radians(a)) * .045, .245) for a in (-70, 0, 70, 180))
        m.part(name, (x, y, .56)).add(g, ball, claws)
