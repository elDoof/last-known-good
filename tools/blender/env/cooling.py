"""THE COOLING CHAMBERS: server halls that kept cooling after everybody left. The main burst; it froze as it fell."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import envkit as e  # noqa: E402
import envparts as p  # noqa: E402
import kit as k  # noqa: E402

FALL = (-2.7, 14.6)  # where the main burst


def snow_height():
    drifts = [e.mound(-7.2, 5, 2.6, 7, .75, .5, 1), e.mound(-7.4, 17, 3, 8, 1.0, .5, 2), e.mound(9.6, 9.5, 3.6, 4.5, 1.25, .5, 3), e.mound(4.5, 15.5, 5, 3, .8, .5, 4),
              e.mound(*FALL, 4.6, 3.4, 1.0, .3, 5), e.mound(-13, 30, 9, 8, 1.6, .4, 6), e.mound(14, 28, 11, 9, 2.0, .4, 7), e.mound(2.6, 6.6, 2.0, 1.1, .30, .5, 8), e.mound(-4.3, 7.6, 1.8, 1.4, .34, .5, 9)]
    return lambda x, y: max(f(x, y) for f in drifts)


def racks(env, snow):
    r = env.rng
    for i in range(3):
        env.master(f"rack_{i}", p.rack(1.5, 1.7, 4.2, i + 2, "graphite", False, .55) + k.Geo.join(p.icicle(.06, .3 + .5 * ((i * 7 + j * 5) % 9) / 9).at(-.7 + j * .175, -.86, 4.2) for j in range(9)))
    for row, x, rz, y0, n in ((0, -8.4, 90, 3.6, 17), (1, -13.2, 90, 9, 14), (2, 11.8, -90, 9.0, 13), (3, 17.0, -90, 12, 12)):
        for i in range(n):
            if r.random() < .08:
                continue
            y = y0 + i * 1.62
            env.put(f"rack_{r.randrange(3)}", (x + r.uniform(-.06, .06), y, -.02), (r.uniform(-.6, .6), 0, rz + r.uniform(-1, 1)))
    # One gave up and took its neighbour's space.
    env.put("rack_1", (8.0, 7.6, .55), (0, -64, -18))
    env.put("rack_2", (14.6, 7.0, 0), (0, -16, -80))


def mains(env):
    y = 16.5
    for z, r, m in ((5.3, .62, "steel"), (6.9, .5, "teal"), (3.9, .26, "copper")):
        for a, b in ((-34, FALL[0] - 1.1), (FALL[0] + 1.1, 38)) if z == 5.3 else ((-34, 38),):
            env.add("set_pipes", k.tube([(a, y, z), (b, y, z)], r, 12, m, 0))
            n = int((b - a) / 5.2)
            env.add("set_pipes", *[k.cyl(r * 1.42, .3, .03, 12, "dark_steel").stand("left").at(a + (i + .5) * (b - a) / n, y, z) for i in range(n)])
    for x in (-19, -10.5, 4.2, 13, 23):
        env.add("set_pipes", p.block(.34, .34, 7.6, "dark_steel", x=x, y=y + .9), p.block(.3, 2.0, .24, "dark_steel", x=x, y=y + .2, z=4.4), p.block(.3, 2.0, .24, "dark_steel", x=x, y=y + .2, z=6.2))
    # Torn ends of the burst main.
    for s in (-1, 1):
        env.add("set_pipes", k.lathe([(.62, 0), (.72, .22), (.58, .24), (.5, 0)], 12, "steel").stand("left" if s < 0 else "right").at(FALL[0] + s * 1.1, y, 5.3))
    wheel = k.torus(.5, .06, 16, 5, "oxblood") + k.ring(p.block(.9, .07, .06, "oxblood"), 2, arc=90) + k.cyl(.08, .5, 0, 6, "steel")
    env.add("set_pipes", wheel.stand("front").at(6.4, y - .8, 5.3), wheel.stand("front").at(-7.4, y - .6, 3.9))


def frozen_fall(env):
    """The landmark: what came out of the main, still falling."""
    x, y = FALL
    r = env.rng
    for i in range(30):
        a = r.uniform(0, math.tau)
        d = r.uniform(.1, 1.0)
        px, py = x + math.cos(a) * d * 1.5, y + 1.0 + math.sin(a) * d * .8
        top = 5.2 - d * r.uniform(.4, 1.6)
        w = r.uniform(.16, .42) * (1.25 - d * .5)
        lean = (px - x) * .32
        pts = [(px + lean, py - .4, -.1), (px + lean * .5, py - .2, top * .3), (px, py, top * .7), (px * .5 + x * .5, y + 1.7, top)]
        env.add("set_ice", k.tube(pts, w, 7, "ice" if r.random() < .75 else "snow", 3, size=lambda t: 1.5 - 1.05 * t))
    for _ in range(26):
        px, z = x + r.uniform(-1.9, 1.9), r.uniform(3.2, 5.0)
        env.put("icicle", (px, y + r.uniform(.4, 1.4), z), (0, 0, 0), (r.uniform(1.2, 2.4),) * 2 + (r.uniform(.8, 2.0),))
    env.mark("light_ice", (x + .2, y + 3.0, 2.6))
    env.mark("light_ice", (x - .4, y - 2.6, 1.0))


def fans(env):
    """The evaporator wall. Two of six still turn properly."""
    y = 46
    frame = p.fan_frame(4.5, 1.6, "graphite", 3, 30)
    env.master("evaporator", frame + p.block(10.4, 1.2, 1.4, "dark_steel", z=-6.4) + p.block(.7, 1.9, 12, "dark_steel", x=5.3, z=-6.4))
    for i in range(7):
        x = -34 + i * 10.6
        env.put("evaporator", (x, y, 6.4))
        env.spin(f"fan_wall_{i}", p.rotor(4.4, 7, "graphite", "dark_steel"), (x, y, 6.4), (0, i * 23, 0))
    env.add("far_wall", p.block(90, 2, 9, "graphite", y=y + 1.2, z=11.4))


def overhead(env):
    r = env.rng
    for y, z in ((8.0, 4.35), (12.5, 5.0), (24, 6.9)):
        tray = p.block(60, .9, .08, "dark_steel", x=1, y=y, z=z) + p.block(60, .05, .3, "dark_steel", x=1, y=y - .45, z=z)
        env.add("set_tray", tray, *[p.cable((-28 + i * 14, y + j * .16 - .2, z + .16), (-14 + i * 14, y + j * .16 - .2, z + .16), .07, .05 + .04 * j, ("graphite", "teal", "yellowed")[j], 4, 5) for i in range(4) for j in range(3)])
        for _ in range(46):
            s = r.uniform(.5, 1.5)
            env.put("icicle", (r.uniform(-14, 17), y - .45, z + .02), (0, 0, 0), (s, s, s * r.uniform(.5, 1.3)))
    for i, (x, y) in enumerate(((-10.5, 9.0), (-10.0, 17.0), (-12.0, 27))):
        env.node(f"shaft_{i}", p.shaft(15, .9, 2.4), (x, y, 10.5), (0, -38, 0))


def story(env, snow):
    # A capacitor snowman in a network-cable scarf. Somebody was bored here for a long time.
    x, y = -1.55, 5.9
    man = k.sphere(.46, 12, 8, "snow").at(0, 0, .38) + k.sphere(.32, 12, 8, "snow").at(0, 0, 1.0) + p.capacitor(.21, .42, "graphite", seg=12).at(0, 0, 1.4) + k.sphere(.23, 12, 8, "snow").at(0, 0, 1.38)
    man += k.Geo.join(k.sphere(.028, 6, 4, "shade").at(s * .085, -.215, 1.43) for s in (-1, 1)) + k.cyl(.03, .26, 0, 6, "oxblood", r2=.006).stand("front").at(0, -.2, 1.36)
    man += k.torus(.23, .05, 14, 6, "teal").at(0, 0, 1.2) + k.tube([(.12, -.24, 1.2), (.17, -.32, 1.0), (.15, -.34, .78)], .045, 6, "teal", 3) + p.block(.12, .08, .14, "clear_tint", x=.15, y=-.34, z=.66)
    man += k.tube([(.28, 0, 1.05), (.55, -.05, 1.3), (.74, -.1, 1.26)], .018, 5, "copper", 2) + k.tube([(-.28, 0, 1.05), (-.6, -.05, 1.15), (-.72, -.1, 1.36)], .018, 5, "copper", 2)
    env.add("set_story", man.rz(14).at(x, y, snow(x, y)))
    # And the last working heater, with rules.
    hx, hy = .35, 6.8
    heater = p.block(1.0, .3, .72, "bone", z=.1, r=.03) + p.q(.8, .46, "shade", 0, .46, -.15) + k.Geo.join(p.q(.76, .03, "led_amber", 0, .3 + i * .1, -.15, .02) for i in range(4))
    heater += p.block(.1, .4, .1, "graphite", x=-.4) + p.block(.1, .4, .1, "graphite", x=.4) + p.sign("", .72, .42, "paper", "graphite", "graphite", lines=["ONE HOUR", "EACH"]).rot(0, 4, 0).at(.1, -.18, 1.1)
    env.add("set_story", heater.rz(-16).at(hx, hy, snow(hx, hy)))
    env.mark("light_heater", (hx - .1, hy - .7, .5))
    env.add("set_story", (p.sign("", 2.0, .9, "bone", "graphite", "dark_steel", lines=["HALL 4", "DO NOT THAW"]).at(0, 0, 2.9) + p.pole(2.9, .05).at(0, .1, 0)).rot(0, -3, 16).at(-5.6, 8.6, 0))


def foreground(env):
    left = p.rack(.62, .7, 2.9, 5, "graphite", False, .5).rz(38).at(-.26, .1, -1.75)
    left += k.Geo.join(p.icicle(.028, .12 + .03 * (i * 5 % 7)).at(-.34 + i * .085, -.4 + i * .05, 1.12) for i in range(7))
    env.node("near_L", left, (0, 0, 0))
    env.node("near_L_low", k.lumpy(k.sphere(.42, 12, 7, "snow", .5), .06, 5, 4).at(.0, 0, -1.5), (0, 0, 0))
    right = p.pipe([(.12, 0, -1.6), (.12, 0, -.5), (.02, 0, -.1), (.14, 0, .4), (.3, 0, .9)], .1, "steel", 10, 4) + k.cyl(.17, .06, .01, 10, "dark_steel").at(.12, 0, -.72)
    env.node("near_R_low", k.lumpy(k.sphere(.36, 12, 7, "snow", .5), .05, 5, 2).at(.0, 0, -1.45), (0, 0, 0))
    env.node("near_R", right, (0, 0, 0))
    top = p.block(8, .3, .05, "dark_steel", z=.12) + k.Geo.join(p.icicle(.022 + .012 * (i % 3), .10 + .05 * ((i * 7) % 6)).at(-3.6 + i * .19 + .05 * math.sin(i * 3), -.1, .13) for i in range(39))
    env.node("near_T", top, (0, 0, 0))


def build():
    env = e.Env("cooling", 8)
    snow = snow_height()
    env.master("icicle", p.icicle())
    env.add("floor", e.sheet(-40, 44, -22, 60, 42, 34, lambda x, y: 0.0, "soil"))
    env.add("set_snow", e.sheet(-26, 28, 1.2, 40, 74, 54, lambda x, y: snow(x, y) - .035 - .015 * e.fbm(x, y, .8, 2), "snow"))
    racks(env, snow)
    mains(env)
    frozen_fall(env)
    fans(env)
    overhead(env)
    story(env, snow)
    foreground(env)
    env.mark("steam", (FALL[0] + 1.2, FALL[1] + .6, .3))
    env.mark("steam", (8.6, 8.6, .4))
    return env


if __name__ == "__main__":
    e.main(build)
