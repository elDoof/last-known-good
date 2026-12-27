"""DEFENDER PRIME: the antivirus that appointed itself emperor. Shield of firewall, crest of installers, licence long expired."""
import math

from mathutils import Euler, Vector

import kit as k
from models._mj import floor, grip

SHOT = dict(az=20, el=6, lens=60)
P = k.Pose(x=2, y=2, z=5, about=(0, 0, 1.7))
HEAD = k.Pose(x=5, y=-3, z=17, about=(0, 0, 3.05))


def build():
    m = k.Model("defender_prime", "boss")
    m.part("body", (0, .05, 1.70), pose=P).add(_torso(), _breastplate(), _honours(), _skirt(), _pauldrons())
    _head(m)
    _shield_arm(m)
    _lance_arm(m)
    _legs(m)
    _cape(m)
    m.marker("fx_cast", (.9, -1.2, 2.9))
    m.marker("fx_hit", (0, -.8, 2.5))
    return m


def _heater(w, h, n=7):
    """Shield outline, point down, centred so that the shoulders sit at +.42h."""
    hw, right = w / 2, []
    for i in range(n + 1):
        t = i / n
        right.append((hw * math.sin(t * math.pi / 2) ** .85, h * (-.58 + .74 * t ** 1.25)))
    right += [(hw * 1.02, h * .30), (hw, h * .42), (hw * .55, h * .385)]
    return right + [(0, h * .44)] + [(-x, z) for x, z in reversed(right[1:])]


# ---------------------------------------------------------------- body
def _torso():
    g = k.box(1.40, .84, 1.20, .10, 3, "putty", taper=(1.14, 1.04)).at(0, 0, 2.42) + k.box(1.16, .74, .30, .05, 2, "graphite").at(0, 0, 1.74)
    g += k.cyl(.30, .26, .03, 20, "graphite").at(0, .02, 2.98) + k.Geo.join(k.torus(.27, .035, 20, 6, "rubber").at(0, .02, 3.06 + i * .055) for i in range(2))
    g += k.vents(.70, .40, 7, "putty").face("back").at(0, .43, 2.35) + k.mains_inlet(.24, .20).face("back").at(.42, .43, 1.98)
    belt = k.box(1.34, .90, .15, .035, 2, "oxblood").at(0, 0, 1.79) + k.slab(k.rect2(.34, .26, .03, 3), .05, .012, mat="brass", back=False).at(0, -.45, 1.79)
    cross = k.quad(.20, .040, "oxblood", lift=.0515)
    belt += (cross.ry(45) + cross.ry(-45)).at(0, -.45, 1.79)
    # two programs that asked for permission
    for x, sd in ((.37, 8), (.55, -6)):
        w = k.slab(k.rect2(.25, .23, .015, 2), .030, .006, mat="putty_dark", back=False) + k.quad(.23, .045, "pcb_navy", 0, .085, .031) + k.quad(.035, .030, "oxblood", .093, .085, .032)
        bar = k.quad(.055, .011, "graphite", lift=.032)
        for ex in (-.055, .055):
            w += (bar.ry(45) + bar.ry(-45)).at(ex, 0, .015)
        w += k.quad(.09, .012, "graphite", 0, -.050, .032) + k.tube([(0, .010, .115), (0, .012, .20)], .010, 5, "steel", 0)
        belt += w.ry(sd).at(x, -.475 - (x - .37) * .12, 1.545 - (x - .37) * .2)
    return g + belt


def _breastplate():
    y, z = -.40, 2.50
    out = _heater(1.56, 1.42)
    g = k.slab(out, .12, .035, seg=2, mat="putty", back=False) + k.slab(out, .15, .018, [k.inset2(out, .060)], 1, "brass", False)
    # the seal: everything is fine
    seal = k.ringcyl(.355, .295, .05, .012, 32, "brass", True).stand("front") + k.disc(.300, "pcb_navy", 32, .012)
    seal += k.slab([(-.050, -.170), (.235, .175), (.165, .235), (-.050, -.020), (-.125, .060), (-.205, -.010)], .055, .012, mat="led_green", back=False)
    g += seal.at(0, -.12, .175)
    bar = k.slab(k.rect2(.86, .165, .025, 3), .030, .008, mat="graphite", back=False)
    bar += k.row(k.box(.066, .020, .105, .006, 1, "led_amber"), 9, (.078, 0, 0)).at(-.045, -.032, 0) + k.quad(.066, .105, "black_glass", .345, 0, .031)
    g += bar.at(0, -.12, -.300) + k.print_text("SCANNING  99%", .078, "graphite").at(0, -.12, -.445)
    return g.at(0, y, z)


def _honours():
    """Medals. All of them are from the same magazine."""
    g = k.Geo()
    for i, (c, r) in enumerate((("oxblood", .070), ("teal", .070), ("orange", .070))):
        x = .43 + i * .135
        star = [(r * (.95 if j % 2 == 0 else .42) * math.sin(math.radians(j * 36)), r * (.95 if j % 2 == 0 else .42) * math.cos(math.radians(j * 36))) for j in range(10)][::-1]
        med = k.quad(.075, .13, c, 0, .10, .004) + k.quad(.020, .13, "label", 0, .10, .005) + k.cyl(r, .018, .005, 18, "brass").stand("front") + k.slab(star, .010, .002, mat="gold_pin", back=False).at(0, -.018, 0)
        g += med.ry((-3, 2, -4)[i]).at(x, -.525, 2.80 - i * .012)
    return g


def _skirt():
    """Memory modules, riveted to a strap. Discipline is a kind of uniform."""
    g = k.Geo()
    for i in range(13):
        a = -120 + i * 20
        r = math.radians(a)
        if abs(a) < 10:
            continue
        stick = k.ram_stick(.60, .185, 5, "pcb_navy" if i % 2 else "pcb_green").at(0, 0, -.09).ry(90)
        stick += k.box(.21, .035, .07, .012, 1, "brass").at(0, -.004, .29)
        g += stick.rx(-7).rz(a).at(math.sin(r) * .66, -math.cos(r) * .47, 1.42)
    return g + k.ram_stick(.72, .22, 6, "pcb_green").at(0, 0, -.11).ry(90).rx(-5).at(0, -.50, 1.36) + k.box(.25, .04, .08, .012, 1, "brass").at(0, -.49, 1.71)


def _pauldrons():
    """Banded shoulders, each band a cassette lid."""
    g = k.Geo()
    for s in (-1, 1):
        for i, (r, dx, dz, w) in enumerate(((.46, .92, 2.92, .36), (.415, 1.14, 2.83, .24), (.36, 1.30, 2.70, .20))):
            path = [(0, r * math.cos(math.radians(a)), r * .86 * math.sin(math.radians(a))) for a in range(-14, 200, 18)]
            tilt = s * (16 + i * 16)
            g += (k.sweep(k.rect2(w, .055, .020, 2), path, "putty", sharp=40) + k.sweep(k.rect2(.050, .080, .015, 1), path, "brass", sharp=40).at(s * w * .5, 0, 0)).ry(tilt).at(s * dx, .02, dz - .10)
        g += k.bolt(.075, .05, "brass").face("front").at(s * .93, -.445, 2.82)
    return g


# ---------------------------------------------------------------- head
def _head(m):
    h = m.part("head", (0, .02, 3.08), "body", pose=HEAD)
    z, y = 3.52, -.42
    tube = k.crt(.96, .84, .78, "putty", controls=False, vent=False, chin=.06, bulge=.035).at(0, y, z)
    h.add(tube.without("screen"), _helmet(z), _crest(z))
    s = m.part("screen_face", (0, y, z), "head", pose=HEAD)
    s.add(tube.only("screen"))
    m.face("screen_face", "angry")


def _helmet(z):
    """Brass, cheek guards and all. The nose guard is a design decision nobody questioned."""
    cheek = k.round2([(.20, -.52), (.36, -.50), (.545, -.26), (.555, .30), (.40, .30), (.385, -.16), (.30, -.27), (.17, -.30)], .025, 2)
    side = k.slab(cheek, .13, .022, mat="brass").at(0, -.45, z) + k.Geo.join(k.bolt(.026, .016, "dark_steel").at(x, -.582, z + dz) for x, dz in ((.475, .22), (.475, -.18), (.30, -.42)))
    side += k.slab(k.round2([(-.50, -.34), (.38, -.40), (.46, .30), (-.50, .30)], .05, 2), .045, .014, mat="brass").face("left").at(.515, 0, z)
    g = side.both()
    g += k.slab([(-.59, .29), (.59, .29), (.59, .49), (0, .57), (-.59, .49)], .17, .026, mat="brass").at(0, -.45, z)
    g += k.slab([(-.54, .335), (.54, .335), (.54, .455), (0, .52), (-.54, .455)], .182, .003, mat="pcb_navy", back=False).at(0, -.45, z)
    g += k.slab(k.round2([(-.085, .31), (0, .10), (.085, .31)], .012, 2), .19, .020, mat="brass").at(0, -.44, z)
    g += k.disc(.060, "led_red", 16).at(0, -.640, z + .425) + k.ringcyl(.082, .059, .022, .005, 18, "brass", True).stand("front").at(0, -.632, z + .425)
    bowl = k.hull([(-.56, -.42, z + .36), (.56, -.42, z + .36), (-.56, .42, z + .36), (.56, .42, z + .36), (-.46, -.32, z + .60), (.46, -.32, z + .60), (-.46, .32, z + .60), (.46, .32, z + .60)], .05, 3, "brass")
    neck = k.sweep(k.rect2(.045, .40, .015, 1), [(-.56, .10, z - .22), (-.52, .46, z - .26), (0, .60, z - .28), (.52, .46, z - .26), (.56, .10, z - .22)], "brass", up=(0, 0, 1), sharp=40)
    return g + bowl + neck


def _crest(z):
    """Installation set, eleven disks, all of them disk one."""
    g = k.sweep(k.rect2(.17, .10, .02, 1), [(.56 * math.sin(math.radians(a)), 0, .56 * math.cos(math.radians(a))) for a in range(-76, 77, 19)], "graphite", up=(0, -1, 0), sharp=40).at(0, .02, z + .10)
    for i in range(11):
        a = -75 + i * 15
        disk = k.floppy(.355, ("oxblood", "oxblood", "orange")[i % 3], shutter=False).ry(180)
        g += disk.at(0, (-.045 if i % 2 else .015), .80).ry(a).at(0, .02, z + .08)
    return g


# ---------------------------------------------------------------- arms
def _arm(sh, el, wr):
    g = k.joint(.17, .30, "graphite", "brass").at(*sh) + k.segment(sh, el, .125, .110, "graphite", "box") + k.joint(.130, .27, "graphite", "brass", axis="y").at(*el)
    return g + k.segment(el, wr, .150, .115, "putty", "box") + k.segment([el[i] * .30 + wr[i] * .70 for i in range(3)], [el[i] * .16 + wr[i] * .84 for i in range(3)], .152, .146, "brass", "box")


def _curve(x):
    return .30 * x * x


def _shield():
    """A wall of fire, by the letter. Centre at the origin, facing -Y."""
    hw, hh = .60, 1.12
    line = [(-hw + 2 * hw * i / 8, _curve(-hw + 2 * hw * i / 8), 0) for i in range(9)]
    g = k.sweep(k.rect2(.06, 2 * hh - .04), line, "putty_dark", up=(0, 0, 1), sharp=30)
    rows, rh = 11, (2 * hh - .16) / 11
    for j in range(rows):
        z, off = -hh + .08 + rh * (j + .5), (j % 2) * .5
        for i in range(4 + j % 2):
            x0, x1 = max(-hw + .05, -hw + .05 + (i - off) * .275), min(hw - .05, -hw + .05 + (i + 1 - off) * .275)
            if x1 - x0 < .06:
                continue
            x, w = (x0 + x1) / 2, x1 - x0
            mat = ("oxblood", "rust", "oxblood", "orange", "rust", "oxblood", "oxblood")[(i * 3 + j * 5) % 7]
            g += k.box(w * .94, .075, rh * .86, .014, 1, mat).rz(math.degrees(math.atan(.60 * x))).at(x, _curve(x) - .040 - .008 * ((i * 7 + j * 3) % 3), z)
    top = [(x, y, hh) for x, y, _ in line]
    rim = [(x, y, -hh) for x, y, _ in line] + [(hw, _curve(hw), -hh * .33), (hw, _curve(hw), hh * .33)] + top[::-1] + [(-hw, _curve(hw), hh * .33), (-hw, _curve(hw), -hh * .33)]
    g += k.sweep(k.rect2(.11, .11, .025, 2), rim, "steel", closed=True, up=(0, -1, 0), sharp=40)
    plate = k.slab(k.rect2(.84, .20, .03, 3), .035, .010, mat="graphite", back=False) + k.print_text("FIREWALL", .150, "label", lift=.036)
    boss = k.lathe([(.36, 0), (.36, .05), (.33, .09), (.275, .09), (.275, .06)], 32, "steel", edge=(1, 2), sharp=45).stand("front") + k.disc(.285, "black_glass", 32, .062)
    boss += k.Geo.join(k.ringcyl(r, r - .008, .004, .001, 28, "screen_green", True).stand("front").at(0, -.062, 0) for r in (.09, .18, .265)) + k.quad(.53, .006, "screen_green", 0, 0, .064) + k.quad(.006, .53, "screen_green", 0, 0, .064)
    boss += k.Geo.join(k.disc(r, "led_red", 10, .068).at(x, 0, z) for x, z, r in ((.13, .11, .020), (-.15, .04, .015), (.05, -.17, .015)))
    boss += k.Geo.join(k.bolt(.022, .014, "dark_steel").at(.345 * math.cos(a), -.05, .345 * math.sin(a)) for a in (.78, 2.36, 3.93, 5.5))
    g += plate.at(0, -.082, hh - .27) + boss.at(0, -.070, -.02)
    return g + k.label(.84, .34, "EXPIRED 1999", bar="oxblood", lines=1, seed=3).ry(-7).at(.04, -.112, -.76)


def _shield_arm(m):
    sh, el, wr = P((-1.06, .02, 2.80)), (-1.52, .00, 2.26), (-1.40, -.50, 2.00)
    a = m.part("arm_R", sh, "body")
    turn, at = dict(x=-3, y=2, z=9), (-1.36, -.80, 1.52)
    a.add(_arm(sh, el, wr), _shield().rot(**turn).at(*at), k.hand(.27, "fist", "graphite", "rubber").aim((.2, -1, -.1), 0).at(*wr))
    a.add(k.box(.60, .06, .12, .02, 1, "dark_steel").at(-1.38, -.71, 1.96))
    hub = Euler([math.radians(turn[a]) for a in "xyz"]).to_matrix() @ Vector((0, -.142, -.02)) + Vector(at)
    r = m.part("reel_radar", tuple(hub), "arm_R", rot=(turn["x"], turn["y"], turn["z"]))
    sweep = [(0, 0)] + [(.262 * math.sin(math.radians(d)), .262 * math.cos(math.radians(d))) for d in (0, -11, -22, -33, -44, -55)]
    r.add_local(k.poly(sweep, "led_green", .002), k.disc(.022, "brass", 12, .008))


def _lance():
    """Definition update, 4.2 metres, intramuscular. Stands on z=0."""
    g = k.cyl(.050, 2.62, .008, 14, "dark_steel").at(0, 0, .03) + k.cyl(.17, .06, .02, 24, "graphite") + k.cyl(.062, .50, .010, 14, "rubber").at(0, 0, 2.05)
    g += k.Geo.join(k.cyl(.060, .05, .010, 14, "brass").at(0, 0, z) for z in (.55, 1.20, 1.85))
    g += k.slab(k.rect2(.56, .16, .07, 4), .06, .015, mat="graphite").face("top").at(0, 0, 2.60)
    z0 = 2.64
    g += k.cyl(.125, .72, .010, 20, "led_green").at(0, 0, z0 + .16) + k.cyl(.130, .09, .010, 20, "rubber").at(0, 0, z0 + .07)
    g += k.ringcyl(.158, .138, 1.00, .008, 22, "clear_tint").at(0, 0, z0) + k.cyl(.165, .07, .02, 22, "brass").at(0, 0, z0 + .97)
    g += k.Geo.join(k.quad(.11 if i % 3 == 0 else .065, .012, "graphite", 0, 0, .159).at(0, 0, z0 + .20 + i * .075).rz(d) for i in range(10) for d in (0, 75))
    g += k.cyl(.075, .16, .01, 16, "brass", r2=.034).at(0, 0, z0 + 1.03) + k.cyl(.019, .62, .002, 8, "steel", r2=.010).at(0, 0, z0 + 1.18)
    return g + k.sphere(.026, 10, 7, "led_green").at(0, 0, z0 + 1.82)


def _lance_arm(m):
    sh, el, wr = P((1.06, .02, 2.80)), (1.46, .26, 2.22), (1.70, .06, 2.34)
    a = m.part("arm_L", sh, "body")
    lean = (.055, .035, 1)
    a.add(_arm(sh, el, wr), _lance().aim(lean, 0).at(1.62, -.16, .012), grip(.062, .30, "graphite", "graphite", -1).aim(lean, 0).at(1.735, -.085, 2.32))
    flag = k.slab([(0, -.15), (.62, .02), (0, .17)], .012, 0, mat="oxblood") + k.print_text("FREE TRIAL", .080, "label", align="LEFT", lift=.013).at(.030, 0, .015)
    a.add(flag.rot(y=3, z=24).at(1.87, -.03, 2.40))


# ---------------------------------------------------------------- legs and cape
def _legs(m):
    for name, s, y in (("leg_L", 1, -.26), ("leg_R", -1, .12)):
        hip, knee, ank = (s * .38, .02, 1.56), (s * .47, y * .55 - .06, .98), (s * .50, y + .02, .30)
        g = k.joint(.19, .36, "graphite", "brass").at(*hip) + k.segment(hip, knee, .185, .160, "graphite", "box") + k.joint(.165, .38, "graphite", "brass").at(*knee)
        g += k.segment((knee[0], knee[1], knee[2] - .06), ank, .225, .165, "putty", "box")
        # greave with a padlock at the knee
        shin = k.slab(k.round2([(-.11, -.30), (.11, -.30), (.17, .26), (0, .36), (-.17, .26)], .02, 2), .05, .015, mat="brass", back=False) + k.quad(.045, .42, "pcb_navy", 0, -.02, .051)
        g += shin.rx(8 if s > 0 else 3).at(s * .49, y * .8 - .215, .64)
        lock = k.box(.23, .10, .19, .03, 2, "brass") + k.torus(.070, .021, 12, 7, "steel", 180).rx(90).at(0, 0, .09) + k.disc(.026, "black_glass", 12).at(0, -.05, .015) + k.quad(.020, .06, "black_glass", 0, -.02).at(0, -.05, 0)
        g += lock.at(knee[0], knee[1] - .20, knee[2] + .02)
        g += k.box(.44, .74, .10, .03, 2, "graphite").at(s * .51, y - .10, .05) + k.box(.36, .52, .13, .045, 2, "putty", taper=(.80, .72), shift=(0, .06)).at(s * .51, y - .09, .155)
        g += k.Geo.join(k.box(.42, .075, .16, .02, 1, "oxblood").at(s * .51, y + dy, .145) for dy in (-.22, .02))
        g += k.row(k.box(.10, .13, .085, .03, 2, "putty"), 3, (.125, 0, 0)).at(s * .51, y - .41, .125)
        m.part(name, hip).add(g)


def _cape(m):
    """The virus definitions, all of them, worn since the last update."""
    for name, s in (("tail_cape_L", 1), ("tail_cape_R", -1)):
        g = k.Geo()
        for i, x in enumerate((.16, .50, .84)):
            w = .06 * math.sin(i * 2.1 + s)
            pts = [(s * x * .92, .36, 3.03), (s * x * 1.03, .60, 2.86), (s * (x * 1.12 + w), .76, 2.20), (s * (x * 1.26 - w), .92 - i * .05, 1.25), (s * (x * 1.42 + w), 1.10 - i * .07, .42), (s * x * 1.55, 1.34 - i * .06, .035), (s * x * 1.62, 1.78 - i * .12 + .1 * (i % 2), .020)]
            g += k.paper_strip(pts, .43, "oxblood", "label", rows=2, holes=True, up=(0, 1, 0), sub=3, seed=31 + i * 3 + s, t=.006)
        g += k.box(.30, .10, .12, .03, 2, "brass").at(s * .80, .36, 3.02)
        m.part(name, (s * .45, .42, 3.00), "body").add(floor(g, .008))
