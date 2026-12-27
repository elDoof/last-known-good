"""Disk icons, the dearer shelves."""
import math

import kit as k
from items.disks_common import flat_bar, pose
from items.shapes import TICK, bold_cd, bold_floppy, cassette, flexi, handset, item, note, ring, scaled, star


@item("disk_trial")
def trial():
    """Tear-off calendar, thirty days."""
    g = k.slab(k.rect2(.46, .44, .03, 3), .05, .012, seg=2, mat="paper", back=False) + k.slab(k.rect2(.46, .11, (0, 0, .03, .03), 3, 0, .165), .056, .008, seg=1, mat="oxblood", back=False)
    g += k.print_text("30", .30, "graphite").at(0, -.051, -.055) + k.Geo.join(k.box(.035, .05, .085, .010, 1, "steel").at(x, -.045, .225) for x in (-.12, .12))
    return pose(bold_floppy("orange", "bone", None, "steel", g))


@item("disk_driver_pack")
def driver_pack():
    """Three disks in a strap, gear on the front one."""
    gear = k.slab(k.gear2(.20, 10, .24), .05, .012, [k.circle2(.075, 20)], 2, "brass", False)
    g = bold_floppy("teal", "label", None).ry(9).at(.10, .24, .06) + bold_floppy("graphite", "label", None).ry(3).at(.04, .12, .03)
    g += bold_floppy("pcb_navy", "bone", None, "steel", gear)
    return pose(g, -5)


@item("disk_ram_doubler")
def ram_doubler():
    """One memory module and its reflection."""
    def stick(m, chip):
        s = k.slab(k.rect2(.62, .165, .012, 2), .024, .005, seg=1, mat=m, back=False)
        s += k.Geo.join(k.box(.105, .028, .095, .008, 1, chip).at(-.225 + i * .15, -.034, .018) for i in range(4))
        return s + k.Geo.join(k.box(.040, .008, .034, 0, 1, "gold_pin").at(-.27 + i * .06, -.026, -.062) for i in range(10))
    g = stick("pcb_navy", "graphite").at(-.02, -.010, .115) + stick("lavender", "bone").at(.03, 0, -.115)
    return pose(bold_floppy("pcb_green", "label", None, "gold_pin", g))


@item("disk_internet_trial")
def internet_trial():
    """Promotional disc, halfway out of its sleeve."""
    burst = k.slab(star(14, .215, .80), .045, .010, seg=1, mat="orange") + k.print_text("FREE", .125, "bone").ry(-10).at(0, -.046, 0)
    sleeve = k.box(.98, .06, .92, .010, 1, "teal") + k.quad(.98, .09, "bone", 0, -.36, .0312)
    sleeve += k.text("900", .40, .03, "bone").at(-.04, -.030, .14) + k.print_text("HOURS", .15, "bone").at(-.12, -.031, -.17)
    disc = bold_cd("steel", "lavender", .47).at(.17, .012, .27)
    return pose(disc + sleeve.at(-.06, 0, -.10) + burst.at(.35, -.045, -.36))


@item("disk_crack")
def crack():
    """Cassette with a tune on it and a split straight through the shell."""
    g = cassette("graphite", "bone", "teal")
    split = [(.36, .36), (.45, .36), (.34, .18), (.44, .10), (.27, -.08), (.36, -.16), (.22, -.36), (.15, -.36), (.24, -.17), (.15, -.07), (.31, .11), (.22, .19)]
    g += k.slab(split, .034, .003, seg=1, mat="toner", back=False).at(0, -.078, 0)
    return pose(g + note(.56, "oxblood").at(-.36, -.13, -.02), -9)


@item("disk_blank")
def blank():
    """Nothing on it. Even the shutter is the same colour."""
    return pose(bold_floppy("bone", "paper", None, "putty"))


@item("disk_mailing_list")
def mailing_list():
    """A stack of envelopes."""
    env = lambda m: k.slab(k.rect2(.54, .34, .015, 2), .020, .005, seg=1, mat=m, back=False)  # noqa: E731
    front = env("paper") + k.poly([(-.262, .160), (0, -.040), (.262, .160), (.262, .135), (0, -.075), (-.262, .135)][::-1], "graphite", .0215)
    front += k.slab(k.circle2(.052, 18, 0, -.055), .034, .010, seg=2, mat="oxblood", back=False)
    g = env("yellowed").ry(8).at(.05, 0, .055) + env("bone").ry(-6).at(-.04, -.018, .035) + front.at(0, -.038, -.025)
    return pose(bold_floppy("sepia", "teal", None, "steel", g))


@item("disk_unerase")
def unerase():
    """An arrow going back the way it came."""
    r, t, n = .155, .036, 22
    arc = [math.radians(-125 + 262 * i / n) for i in range(n + 1)]
    band = [((r + t) * math.cos(a), (r + t) * math.sin(a)) for a in arc] + [((r - t) * math.cos(a), (r - t) * math.sin(a)) for a in reversed(arc)]
    a = arc[-1]
    tip = [(r * math.cos(a) + x * math.cos(a) - y * math.sin(a), r * math.sin(a) + x * math.sin(a) + y * math.cos(a)) for x, y in ((-.105, -.01), (.105, -.01), (0, .15))]
    arrow = k.slab(band, .034, .008, seg=1, mat="oxblood", back=False) + k.slab(tip, .034, .008, seg=1, mat="oxblood", back=False)
    lines = k.Geo.join(flat_bar(w, .034, x, z, m, .006) for w, x, z, m in ((.20, .28, .13, "graphite"), (.20, .28, .05, "putty_dark"), (.20, .28, -.03, "putty"), (.20, .28, -.11, "putty")))
    return pose(flexi("yellowed", "bone", arrow.at(-.17, 0, -.01) + lines), -4)


@item("disk_task_kit")
def batch_file():
    """A prompt, waiting."""
    pts = [(-.30, .16), (-.24, .20), (-.02, .015), (-.02, -.015), (-.24, -.20), (-.30, -.16), (-.115, 0)]
    g = k.slab(pts, .026, .006, seg=1, mat="led_amber", back=False) + flat_bar(.27, .060, .165, -.17, "led_amber", .026)
    return pose(bold_floppy("graphite", "black_glass", None, "dark_steel", g))


@item("disk_last_known_good")
def last_known_good():
    """The good one: brass shell, one large tick."""
    tick = k.slab(scaled(TICK, .76, -.01, -.035), .060, .007, seg=1, mat="bone", back=False)
    g = bold_floppy("brass", "oxblood", None, "gold_pin", tick)
    rim = k.slab(k.rect2(.88, .66, .05, 3, 0, .165), .016, .005, [k.rect2(.80, .58, .03, 3, 0, .165)], 1, "gold_pin", False).at(0, -.05, 0)
    return pose(g + rim)


@item("disk_daylight_patch")
def daylight_patch():
    """Clock, half day and half night, one hour adrift."""
    n, r = 18, .215
    half = lambda s: [(s * r * math.sin(math.pi * i / n), r * math.cos(math.pi * i / n)) for i in range(n + 1)]  # noqa: E731
    g = k.slab(half(-1), .030, .006, seg=1, mat="orange", back=False) + k.slab(half(1), .030, .006, seg=1, mat="pcb_navy", back=False)
    g += ring(.235, .200, .045, "bone") + k.Geo.join(k.quad(.022, .042, "bone", 0, .165, .032).ry(a) for a in range(0, 360, 30))
    g += k.box(.034, .020, .165, .006, 1, "bone").at(0, 0, .065).at(0, -.045, 0) + k.box(.034, .020, .125, .006, 1, "bone").at(0, 0, .05).ry(105).at(0, -.050, 0) + k.cyl(.030, .025, .006, 14, "bone").stand("front").at(0, -.035, 0)
    return pose(bold_floppy("pcb_navy", "teal", None, "steel", g))


@item("disk_source_code")
def source_code():
    """Curly brackets with everything in them."""
    s = k.text("{", .54, .045, "led_amber", "mono", res=3).at(-.235, 0, .015) + k.text("}", .54, .045, "led_amber", "mono", res=3).at(.235, 0, .015)
    rows = ((.20, -.03, .13, "bone"), (.13, .02, .045, "teal"), (.19, .0, -.04, "bone"), (.12, -.05, -.125, "orange"))
    return pose(flexi("oxblood", "toner", s + k.Geo.join(flat_bar(w, .042, x, z, m, .016) for w, x, z, m in rows)), -4)


@item("disk_caller_id")
def caller_id():
    """Who is it."""
    phone = handset(.50, "graphite").ry(-30).scale(1, .62, 1).at(-.13, -.045, -.06)
    bubble = k.slab(k.circle2(.135, 26, .20, .075), .030, .008, seg=1, mat="orange", back=False) + k.slab([(.10, -.01), (.19, -.05), (.06, -.13)], .026, .004, seg=1, mat="orange", back=False)
    return pose(bold_floppy("putty", "bone", None, "steel", phone + bubble + k.text("?", .24, .02, "bone").at(.20, -.030, .075)))


@item("disk_compressed_archive")
def compressed_archive():
    """Far too much disk, held in by a belt."""
    n = 24
    zs = [-.50 + i / n for i in range(n + 1)]
    wide = lambda z, w: w - .15 * math.exp(-(z / .19) ** 2) - .05 * max(0, (abs(z) - .38) / .12) ** 2  # noqa: E731
    side = lambda w, lo, hi: [(wide(z, w), z) for z in zs if lo <= z <= hi]  # noqa: E731
    outline = lambda w, lo, hi: side(w, lo, hi) + [(-x, z) for x, z in reversed(side(w, lo, hi))]  # noqa: E731
    g = k.slab(outline(.54, -.5, .5), .40, .055, seg=4, mat="teal").at(0, .20, 0)
    g += k.slab(outline(.38, .12, .42), .030, .010, seg=2, mat="label", back=False).at(0, -.195, 0) + k.Geo.join(flat_bar(q, .035, 0, z, "graphite", .006).at(0, -.224, 0) for q, z in ((.44, .33), (.34, .25)))
    g += k.slab(k.rect2(.44, .22, .02, 2, -.02, -.29), .030, .008, [k.rect2(.10, .14, .01, 1, .10, -.29)], 1, "steel", False).at(0, -.195, 0)
    belt = k.box(.86, .50, .155, .05, 3, "oxblood")
    belt += k.slab(k.rect2(.27, .23, .035, 3), .045, .012, [k.rect2(.17, .13, .015, 2)], 2, "brass").at(-.04, -.245, 0) + k.box(.14, .04, .035, .010, 1, "brass").at(-.04, -.285, 0)
    tail = k.slab([(0, -.06), (.24, -.06), (.31, 0), (.24, .06), (0, .06)], .035, .010, seg=1, mat="oxblood").ry(18).at(.10, -.255, -.01)
    return pose(g + belt + tail)
