# Modelling kit

Scripted Blender 5.3. You write one Python file per creature, the kit does bevels, wear, joints, export and photography.
Look at `docs/shots/models/_kit_*.png` first: they show every detailed part and every material (not the bare primitives). Then read `models/popup.py`
(small enemy) or `models/southbridge.py` (boss) as working examples.

## Run it

Always start Blender through `bl.sh`. It queues, so that several shells together never run more than three copies.

```
BL=tools/blender/bl.sh
$BL tools/blender/build.py -- popup --draft --preview --samples 40 --out /some/scratch/dir   # while working
$BL tools/blender/build.py -- popup --preview --views                                        # finished: GLB + shots
$BL tools/blender/build.py -- popup --draft --preview --fit .4 --at 0 -.3 1.2 --out DIR       # close-up (metres)
$BL tools/blender/sampler.py -- fit board case body materials                                # part sheets
$BL tools/blender/kitdoc.py                                                                   # refresh the reference below
.tools/godot/Godot.app/Contents/MacOS/Godot --headless --path . -s $PWD/tools/blender/verify_glb.gd -- $PWD/assets/models/enemies
```

`--draft` skips the export and only warns when over budget. Without it, going over budget or using an unknown material
or part name fails the build. Timing on the shared M1 Pro: geometry, bake and GLB 1-2.5 s; 1024 px at 40 samples 10-12 s,
at 96 samples 12-17 s; a 640x480 card at 64 samples about 5 s. The first Cycles run after a Blender update compiles
kernels for about a minute. Several ids in one call are faster than several calls.

## Conventions

- **Axes** are Blender's: Z up, front is **-Y**, the creature's own left is **+X** (viewer's right). Metres. Floor is z=0.
  The exporter turns this into Godot's Y up, facing +Z.
- **Geo is immutable.** Every method returns a new one: `k.led(.02).at(.1, FY, .9)`. Join with `+`, `sum()` or `k.Geo.join(...)`.
- **Mountable parts** (labels, vents, lamps, lenses, ports, fans, screens, text, slabs) face -Y with their wall at y=0.
  Put one on the front of a box with `.at(x, front_y, z)`; for other sides call `.face("left" | "right" | "top" | "back" | "bottom")` first.
- **Standing parts** (capacitors, chips, coils, heatsinks, claws, hands, antennas, plugs) grow up from z=0.
  `.stand(side)` grows them out of another side; `.aim((dx, dy, dz))` points them anywhere.
- **Order matters**: shape, `.scale`, `.rot`, then `.at`. Rotations are degrees about the world origin (or `about=`).
- **Tags**: `crt(...)` and `fan(...)` return several things at once. Pick with `.only("screen")`, `.without("screen")`,
  `.only("rotor")`, `.only("shroud")`.
- **Parts** are the animated nodes: `m.part(name, pivot, parent)`. Names must start with a contract prefix (`body head jaw
  eye arm_L arm_R leg_ fan reel tail_ antenna screen lamp float_ orbit_ cable_ prop_`). The pivot is the joint.
  Everything you `add()` is in world space. Nodes export with zero rest rotation unless you pass `rot`; keep `rot` for spinners and dial needles.
- **Spinners**: `m.part("fan_x", centre, "body", rot=(...))` then `add_local(rotor)`. They spin about their local Y in
  Blender, local **Z in Godot**. Put the static shroud in the body: `body.geo = body.geo + fan.place(shroud)`.
- **Pose**: build upright, then lean the lot: `P = k.Pose(x=6, y=-7, about=(0, 0, .5))` and `m.part(..., pose=P)`.
  Leave legs unposed so feet stay on the floor. `P((x, y, z))` converts a point.
- **Screens**: the glass must be its own `screen*` part (UV 0-1, V down in Godot). `m.face("screen_face", "smug")` draws a preview
  face only; Godot draws the real one. Looks: angry smug grin worried blank window eye text yn, or pass your own list of strings.
- **Markers**: `m.marker("fx_cast", pos)` and `fx_hit` become empty nodes for effects.
- **Materials** are names from ART_BIBLE section 3, given as `mat="putty"`. `.mat("rust", "steel")` repaints.
- **Budgets**: enemy, character and elite 25k triangles, minion 12k, boss 60k. Heights are checked per kind.

What ends up in the GLB: one mesh per part, one surface per material in that part, face-weighted normals, UV0 (screens 0-1,
all other parts planar in metres), and vertex colour: **R** ambient occlusion, **G** worn-edge mask, **B** height 0-1.

## Worked example

```python
"""Swollen Cap: a capacitor that has been told to calm down."""
import kit as k

SHOT = dict(az=24, el=8)                       # preview camera; any argument of k.shoot()
P = k.Pose(x=5, y=-6, about=(0, 0, .3))        # leans at you


def build():
    m = k.Model("swollen_cap", "enemy")
    body = m.part("body", (0, 0, .45), pose=P)
    body.add(k.capacitor(.36, 1.05, "oxblood", bulge=1, seg=28).rz(75).at(0, 0, .40))
    body.add(k.label(.30, .18, "105 C", bar="orange", lines=2).rot(y=8).at(.03, -.405, .74))
    eyes = m.part("eye_pair", (0, -.37, 1.10), "body", pose=P)
    eyes.add(k.eye_lamps(.26, .07, "led_amber", tilt=18, slit=.6).at(0, -.392, 1.10))
    jaw = m.part("jaw", (0, -.33, .92), "body", pose=P)
    jaw.add(k.box(.34, .10, .07, .015, 2, "dark_steel").at(0, -.38, .90), k.teeth(.30, 6, .06, .03).at(0, -.40, .93))
    for name, s in (("arm_L", 1), ("arm_R", -1)):
        sh, el, wr = (s * .36, 0, .95), (s * .62, -.10, .74), (s * .56, -.38, .82)
        hand = k.hand(.20, "fist", "graphite", "rubber").mirror() if s < 0 else k.hand(.20, "fist", "graphite", "rubber")
        m.part(name, sh, "body", pose=P).add(k.limb([sh, el, wr], .06, mat="steel"), hand.aim((0, -.5, 1)).at(*wr))
        leg = k.limb([(s * .18, 0, .42), (s * .22, -.06, .22), (s * .22, 0, .06)], .05, mat="steel")
        m.part(f"leg_{name[-1]}", (s * .18, 0, .42)).add(leg, k.foot(.18, .28, .09).at(s * .22, 0, 0))
    m.marker("fx_cast", (0, -.6, 1.0))
    return m
```

Card art uses the same parts without a Model:

```python
import sys; sys.path.insert(0, "<project>/tools/blender")
import kit as k
k.reset()
k.place(k.tower(open_side="left").rz(-18), "case")        # loose geometry
m = popup.build(); m.realise(); m.dress()                 # or a creature; move it with m.objects["body"].location
k.card_shot("card.png", paper="teal", light="drama")      # 640x480 PNG, before the three-ink print pass
```

Papers: putty warm oxblood teal green brass magenta grey ink orange lavender frost, or a hex colour.
Lights: catalogue dusk daylight sodium drama. The lighting turns with the camera, so the key is always upper left.

## Do

- Decide the silhouette and the joke first. Check the 200 px version before adding detail.
- Start from the device, exaggerate one part (REDLINE's fan, the inkjet's tray jaw), then give it a pose with weight.
- Make the face the brightest or highest-contrast thing. Lit eyes on `black_glass` or `graphite` always read.
- Break symmetry: odd eye, one replaced panel, missing screw (`skip=`), tape, a leg on a floppy disk.
- Use several large calm surfaces and put detail in two or three clusters. Beige first, orange last.
- Vary radius: 3-6 cm bevels on big boss blocks, 1-2 cm on enemy cases, 2-4 mm on small parts.
- Look at a close-up of the face and at `--views`. Heroes are seen from behind too.

## Do not

- Do not leave a bare `box` as a visible limb or body. Taper it, give it a joint, vent, label or seam.
- Do not float parts. If something hovers, give it a spring, bracket or cable.
- Do not put eyes under a deep brow: they vanish from the front. Do not let a raised hand cross the face.
- Do not build faces from `steel` or `dark_steel` when they sit inside a case. Metal in shadow is black; use `putty_dark`.
- Do not use `led_*` on large areas. Bright red washes to pink.
- Do not spend triangles on text (about 40 a letter flat, 250 and up extruded), 24-segment rings, or cable segments nobody sees.
  Over budget? The error lists the heaviest constructors.
- Do not use more than about six materials in one part. Every material in a part is a draw call.
- Do not let hanging cables or paper dip below z=0: the whole model is then judged to float.

## Reference

Generated from the code by `kitdoc.py`.

<!-- reference:start -->

### Outlines and solids (`prims`)

- `rect2(w, h, r=0.0, n=3, cx=0.0, cz=0.0)` Rounded rectangle. r may be one radius or four (bl, br, tr, tl).
- `circle2(r, n=20, cx=0.0, cz=0.0, start=0.0)` Circle or regular polygon with n points.
- `gear2(r, teeth=12, depth=0.15)` Gear outline; depth is the tooth height as a fraction of r.
- `dshape2(w, h, r=0.008, slant=0.12, n=3)` D-sub shell outline: rounded trapezoid, wide edge up.
- `round2(pts, r, n=3)` Round every corner of a polygon with radius r.
- `inset2(pts, d)` Offset a CCW polygon inwards by d (negative grows it).
- `box(w, d, h, r=0.008, seg=None, mat="putty", taper=(1.0, 1.0), shift=(0.0, 0.0))` Rounded box centred on the origin. taper scales the top face in x,y; shift slides it.
- `slab(outline, depth, r=0.004, holes=(), seg=2, mat="putty", back=True, face_mat=None)` Extrude a 2D outline with bevelled rims and optional holes.
- `lathe(profile, seg=24, mat="putty", arc=360.0, edge=(), sharp=50.0)` Spin a profile [(radius, z), ...] about Z. List it bottom to top along the outside.
- `cyl(r, h, bev=0.004, seg=24, mat="steel", r2=None, cap_mat=None)` Bevelled cylinder (or cone, with r2 the top radius) standing on z=0.
- `ringcyl(r, r_in, h, bev=0.004, seg=24, mat="steel", mounted=False)` Bevelled hollow cylinder standing on z=0. mounted=True drops the hidden underside (half the cost).
- `sphere(r, seg=20, rings=12, mat="putty", squash=1.0)` Ball centred on the origin; squash scales its height.
- `dome(r, h, seg=20, rings=5, mat="glass", base=True)` Spherical cap: radius r at z=0, height h.
- `capsule(r, h, seg=16, rings=4, mat="rubber")` Pill of total height h standing on z=0.
- `torus(R, r, seg=24, tseg=8, mat="rubber", arc=360.0)` Ring of radius R and thickness r lying flat; arc below 360 makes a hook.
- `curve_pts(pts, sub=6, closed=False)` Catmull-Rom resample through the given points.
- `bezier_pts(a, b, a_dir, b_dir, n=12)` Points of a cubic from a to b; a_dir/b_dir are the outgoing handles at each end.
- `sweep(profile, path, mat="rubber", closed=False, caps=True, up=None, size=None, twist=0.0, src="sweep", sharp=70.0)` Sweep a 2D profile along a path with parallel-transport frames.
- `tube(pts, r, seg=8, mat="rubber", sub=6, closed=False, caps=True, size=None)` Round tube through points (smoothed). sub=0 keeps the points as given.
- `loft(sections, mat="putty", caps=True, sharp=50.0)` Skin through sections [(outline, (x,y,z)), ...]; outlines lie in XY, equal point counts.
- `hull(points, r=0.01, seg=2, mat="putty")` Bevelled convex hull. The quickest route to fists, skulls and chunky plates.
- `text(s, size=0.1, depth=0.004, mat="graphite", font="sans", align="CENTER", res=2)` Extruded text. Mountable: back on y=0, reads from the front, vertically centred.
- `cut(geo, *cutters, rim=0.0, seg=1)` Boolean difference. Cut walls take the cutter's material. rim bevels the hard edges.
- `lumpy(geo, amp=0.02, scale=4.0, seed=0)` Push vertices along a smooth noise field. Good for melted, swollen or fluffy things.
- `blob(balls, res=0.03, mat="fur", smooth=2)` Melt spheres [((x,y,z), r), ...] into one skin with a voxel remesh of about res metres.

### Repeat, pose, bevel (`geo`)

- `row(geo, n, step)` n copies spaced by step (x,y,z), centred on the origin.
- `grid(geo, nx, ny, step_x, step_y)` nx by ny copies, centred on the origin.
- `ring(geo, n, axis="z", start=0.0, arc=360.0)` n copies turned about an axis. Offset the geometry from the axis first.
- `bevel(geo, width=0.006, seg=2, angle=30.0)` Bevel all edges sharper than angle. For hulls and boolean results.

### Fittings, prints, connectors, cables (`parts_fit`)

- `quad(w, h, mat="label", x=0.0, z=0.0, lift=0.0008)` Flat rectangle decal.
- `poly(pts, mat="label", lift=0.0008)` Flat polygon decal from CCW (x, z) points.
- `disc(r, mat="black_glass", n=10, lift=0.0008)` Flat disc decal; dark ones read as drilled holes.
- `print_text(s, size=0.05, mat="graphite", font="sans", align="CENTER", lift=0.00128)` Flat printed text, about 40 triangles a letter.
- `label(w, h, title=None, ink="graphite", mat="label", lines=2, bar=None, seed=0, font="sans")` Sticker: base, optional coloured title bar, text, and rows of unreadable small print.
- `barcode(w, h, seed=0, ink="graphite", mat="label")` Printed barcode sticker.
- `hazard(w, h, stripe=None, colors=("orange", "graphite"), depth=0.0012)` Diagonal hazard stripes on a thin plate.
- `screw(r=0.011, mat="steel", drive="cross")` Pan-head screw with a cross, slot or hex recess.
- `screws(w, h, r=0.011, mat="steel", drive="cross", skip=())` Four corner screws. skip lists corner indices to leave as empty holes.
- `bolt(r=0.02, h=0.014, mat="dark_steel")` Hex bolt with washer.
- `led(r=0.012, mat="led_red", bezel="graphite")` Domed indicator lamp in a collar.
- `lens(r=0.08, depth=None, rim="graphite", glass="black_glass", ring_mat="steel", pupil=None)` Camera lens: stepped barrel, inner rings and curved glass. pupil adds a lit iris.
- `vents(w, h, n=6, mat="putty", hole="black_glass", vertical=False, frame=True, depth=0.008)` Louvred vent: dark recess, slats, moulded frame.
- `slots(w, h, n=8, mat="black_glass", slant=0.0)` Flat dark cooling slots, two triangles each plus rounded ends. The cheap vent.
- `grille(r=0.1, holes=5, mat="putty", hole="black_glass", dome_h=0.012)` Round speaker grille with a hex pattern of holes on a shallow raised disc.
- `knob(r=0.03, h=0.03, mat="graphite", mark="paper")` Ribbed rotary knob with a pointer line.
- `button(w=0.05, h=0.03, d=0.012, mat="putty_dark", r=0.005)` Push button in a dark surround.
- `rocker(w=0.04, h=0.07, on=True, mat="graphite")` Rocker mains switch, tilted on or off.
- `handle(w=0.2, h=0.05, r=0.009, mat="dark_steel")` Bent carry handle standing off the wall by h.
- `tape_strip(w, h, mat="cloth_dark", seed=0)` Gaffer-tape patch with torn ends.
- `sevenseg(chars="8", h=0.12, lit="led_red", off="graphite", case="black_glass", pad=0.18)` Seven-segment display block. chars may hold digits and a few letters (see SEGS).
- `dsub(pins=9, scale=1.0, male=True, shell="steel", body="graphite")` D-sub connector: flange, shell, rows of pins, jack screws.
- `usb(scale=1.0, tongue="bone")` USB-style plug: folded steel shell with tongue and contacts, sticking out of the wall.
- `usb_port(scale=1.0)` Matching socket for usb().
- `rj45(scale=1.0, mat="graphite")` Network socket with two link lamps.
- `din(pins=5, r=0.035)` Round DIN socket.
- `jack(r=0.018, mat="teal")` Audio jack socket with a coloured collar.
- `mains_inlet(w=0.12, h=0.1)` IEC-style power inlet.
- `sag_pts(a, b, sag=0.1, n=10)` Hanging-cable points between a and b.
- `cable(a, b, r=0.01, sag=0.1, a_dir=None, b_dir=None, mat="rubber", seg=7, n=12)` Cable from a to b: hanging, or leaving each end along a_dir / b_dir.
- `bundle(a, b, mats=("oxblood", "graphite", "yellowed"), r=0.007, spread=0.02, sag=0.08, a_dir=None, b_dir=None, seed=0)` Loose bundle of coloured wires.
- `ribbon(pts, w=0.12, wires=10, up=(0, 0, 1), mat="ribbon", stripe="oxblood", sub=6, t=0.004, twist=0.0)` Flat ribbon cable through points, ridged per conductor, first wire striped.
- `paper_strip(pts, w=0.3, mat="paper", ink="graphite", rows=2, holes=True, up=(0, 0, 1), sub=5, seed=0, t=0.003)` Sheet of paper through points with printed rows on its upper side and tractor-feed holes.
- `idc(w=0.13, h=0.035, d=0.05, mat="graphite")` Ribbon-cable header connector, cable entering from +Z, mating face at z=0.
- `plug(r=0.03, l=0.09, mat="graphite", tip="gold_pin", pins=0)` Cable plug standing on its mating face: tip down at z=0, strain relief at the top.
- `clamp(l=0.22, mat="orange", metal="copper", open_deg=16.0)` Jump-lead clamp standing on its handles: cable end at z=0, jaws at the top.
- `gauge(r=0.1, lo=-130, hi=130, red_from=0.72, title="", rim="steel", dial="paper", ticks=11, needle=None)` Round dial with printed scale and danger zone. Use dial_needle() for a separate animated needle; needle 0-1 bakes one in.
- `dial_needle(r=0.1, lo=-130, hi=130, value=0.9, mat="oxblood")` Needle for gauge(); origin at the dial centre, turns about Y.
- `antenna(h=0.4, r=0.008, sections=3, mat="steel", tip="oxblood", base="graphite")` Telescopic antenna standing on a swivel base.
- `spring(r=0.03, h=0.12, turns=6, wire=0.005, mat="steel", seg=10)` Coil spring standing on z=0.
- `pipe(pts, r=0.03, mat="copper", flanges=True, sub=5, seg=12)` Pipe through points with a bolted flange at both ends.

### Board components (`parts_board`)

- `chip_dip(pins=16, l=None, w=0.1, h=0.045, mat="graphite", pin_mat="steel", text=None, leg=0.045)` DIP chip lying flat, long side on X, bent pins down to z=0. pins is the total count.
- `chip_qfp(w=0.18, pins=10, h=0.03, mat="graphite", pin_mat="steel", text=None)` Square flat chip, gull-wing pins on four sides (pins per side).
- `capacitor(r=0.04, h=0.12, sleeve="graphite", stripe="label", bulge=0.0, legs=0.0, seg=16)` Electrolytic can: shrink sleeve with minus stripe, crimped rim, scored vent. bulge 0-1 swells it.
- `ceramic(r=0.03, mat="orange", legs=0.05)` Disc capacitor on two wire legs.
- `resistor(l=0.09, r=0.016, bands=("oxblood", "graphite", "orange", "brass"), mat="sepia", span=None)` Axial resistor lying along X just above z=0, wires bent down.
- `coil(r=0.09, core=0.035, turns=14, wire=None, mat="copper", core_mat="graphite", wseg=8)` Toroidal choke lying flat: ring core wound with thick copper.
- `solenoid(r=0.06, h=0.2, turns=9, wire=None, mat="copper", core_mat="graphite", bobbin=True, seg=14)` Upright copper winding on a bobbin.
- `coil_along(pts, r=0.05, turns=20, wire=0.012, mat="copper", core_mat="graphite", seg=9, wseg=4, size=None, sub=6)` Copper winding around a curved core: hydra necks, tails, tentacles. size(t) scales the radius.
- `inductor(w=0.12, h=0.09, text="R22", mat="graphite")` Moulded square choke with side terminals.
- `heatsink(w=0.3, d=0.3, h=0.15, fins=9, mat="steel", base=0.2, taper=1.0, notch=0.0)` Extruded fin heatsink, fins along Y. notch cuts a cross channel (0-0.5 of depth).
- `finstack(r=0.14, h=0.2, fins=8, mat="steel", t=None, square=False, pipes=2)` Horizontal cooling plates threaded on copper pipes.
- `pcb(w=0.6, h=0.5, t=0.012, mat="pcb_green", outline=None, traces=14, parts=0, seed=0, holes=True, back=True)` Circuit board. Mountable: solder side on y=0, component side facing -Y at y=-t.
- `ram_stick(w=0.5, h=0.12, chips=8, mat="pcb_green", label_text=None)` Memory module, component side facing -Y, gold contacts along the bottom, bottom at z=0.
- `slot(w=0.55, d=0.05, h=0.06, mat="graphite", latches=True)` Expansion or memory slot standing on the board, long side on X.
- `pin_header(nx=5, ny=2, pitch=0.026, h=0.07, mat="graphite")` Block of square gold pins.
- `jumper_cap(s=0.03, mat="teal")` Little two-pin jumper.
- `crystal(w=0.09, mat="steel")` Metal-can oscillator.
- `coin_cell(r=0.07, text="+")` Backup battery in a clip holder.
- `transistor(s=0.05, mat="graphite", legs=0.05)` Power transistor with a steel tab.
- `solder_blob(r=0.02)` Cone of solder on z=0; also a good foot for wire legs.

### Cases, monitors, fans, media, keys (`parts_case`)

- `screen_glass(w, h, bulge=0.03, mat="screen_amber", n=10, r=0.12)` Curved tube face with UV 0-1, facing -Y, rim at y=0. Tagged 'screen'.
- `crt(w=0.5, h=0.42, d=0.42, mat="putty", glass="screen_amber", bezel="putty_dark", back=0.55, controls=True, vent=True, bulge=0.03, chin=0.12, r=0.025)` Monitor, centre of the front frame at the origin, front face at y=0, tube going back to y=d.
- `fan(size=0.24, d=0.05, blades=7, frame="graphite", blade="putty_dark", hub_label="label", shroud=True, pitch=32.0, thick=0.0035)` Axial fan facing -Y, centred on the axis, back at y=0.
- `fan_guard(r=0.11, rings=4, wire=0.003, mat="steel")` Concentric wire finger guard, facing -Y.
- `bay_blank(w=0.36, h=0.085, mat="putty", kind="blank")` Drive-bay cover. kind: blank, optical, floppy, vent.
- `tower(w=0.42, d=0.7, h=0.9, mat="putty", bays=("optical", "optical", "blank"), open_side=None, r=0.012, feet=True, floppy=True, power=True, vent=True, rear=True)` PC tower standing on z=0 (feet included), front at y=-d/2.
- `tower_rear(w=0.4, h=0.85)` Rear panel dressing: supply vent and inlet, port cluster, expansion covers.
- `psu(w=0.3, d=0.28, h=0.17)` Power supply block standing on z=0; fan hole faces -Y.
- `floppy(s=0.18, mat="graphite", label_mat="label", title=None, ink="oxblood", shutter=True)` 3.5 inch disk facing -Y, centred, shutter at the bottom.
- `cd(r=0.12, mat="steel", tint="lavender", title=None)` Optical disc facing -Y, centred on its axis.
- `tape_reel(r=0.2, d=0.05, fill=0.7, mat="bone", tape="oxblood", spokes=3)` Open tape reel facing -Y, centred on its axis (use in a reel* part).
- `platter(r=0.2, discs=2, gap=0.03, mat="steel", hub="dark_steel")` Hard-drive platter stack standing on z=0, axis up. Mirror finish.
- `actuator(l=0.22, arms=2, gap=0.03, mat="steel")` Drive actuator: pivot at the origin (axis Z), arms reaching to -Y, coil behind.
- `drive_case(w=0.4, d=0.56, h=0.1, mat="steel", lid=False)` Hard-drive casting, open top, long side on Y, standing on z=0.
- `keycap(char=None, s=0.06, w=1.0, mat="keycap", ink="graphite", h=None)` Sculpted keycap standing on z=0, legend readable from the front. w is the width in units.
- `keyboard_rows(rows=("QWERTY", "ASDFGH", "ZXCVBN"), s=0.06, stagger=0.25, seed=0, missing=(), mat="keycap")` Block of keycaps, first row at the back, centred. missing lists (row, col) gaps.
- `mouse_body(l=0.24, mat="putty")` Ball mouse pointing to -Y, standing on z=0.
- `speaker_box(w=0.26, d=0.2, h=0.4, mat="putty_dark")` Desktop speaker standing on z=0, cone faces -Y.
- `cone(r=0.1, mat="graphite", surround="rubber", cap="graphite")` Loudspeaker driver facing -Y.

### Creature parts (`parts_body`)

- `joint(r=0.04, w=None, mat="graphite", cap="steel", axis="x")` Pivot barrel centred on the origin with a cap bolt on both sides.
- `segment(a, b, r0=0.03, r1=0.025, mat="graphite", style="tube", up=(0, -1, 0))` One bone from a to b. style: tube, plate (two side plates), piston, box, cone, blade (slotted actuator-arm plate, flat side towards up).
- `limb(points, r=0.035, taper=0.75, mat="graphite", joint_mat="graphite", cap="steel", style="tube", axis="x", first=True, last=False, up=(0, -1, 0))` Jointed limb through points: a segment per span, a pivot barrel at each point.
- `gooseneck(pts, r=0.022, mat="dark_steel", ribs=None, sub=6)` Flexible corrugated neck through points.
- `claw(l=0.16, r=0.03, curl=60.0, mat="steel", seg=8, flat=0.7)` Curved talon growing up from z=0 and curling towards -Y.
- `gripper(l=0.18, fingers=3, r=0.022, spread=28.0, mat="dark_steel", tip="rubber")` Claw hand growing up from z=0: palm plus hooked fingers.
- `hand(s=0.14, pose="fist", mat="orange", palm="graphite", fingers=3)` Chunky glove: wrist at the origin, fingers up +Z, palm facing -Y, thumb on +X (mirror for the other).
- `pincer(l=0.24, w=0.12, mat="orange", inner="steel", open_deg=24.0)` Crab pincer growing up from z=0, opening in X.
- `teeth(w=0.3, n=7, h=0.05, d=0.03, mat="bone", jag=0.35, seed=1)` Row of wedge teeth pointing up from z=0, spread along X, uneven by jag.
- `foot(w=0.12, l=0.18, h=0.05, mat="graphite", sole="rubber")` Blocky foot on z=0, toe to -Y, ankle above the origin.
- `pad(r=0.03, h=0.03, mat="rubber")` Round rubber foot on z=0.
- `wheel(r=0.1, w=0.05, mat="rubber", rim="steel", spokes=5)` Wheel centred on the origin, axle along X.
- `caster(h=0.12, r=None, mat="dark_steel")` Office-chair caster, swivel plate on top at z=h, wheel touching z=0, trailing to +Y.
- `tread(l=0.5, r=0.09, w=0.14, links=26, mat="rubber", wheel_mat="dark_steel")` Tank tread running along Y, bottom at z=0, centred on X.
- `gear(r=0.08, teeth_n=12, t=0.02, mat="brass", holes=4)` Spur gear facing -Y.
- `eye_lamps(gap=0.1, r=0.025, mat="led_red", tilt=18.0, slit=0.5)` Pair of slanted lamp eyes facing -Y. slit 0-1 closes the lids; tilt > 0 is angry.

### Studio (`studio`)

- `reset()` Empty scene. Call once at the start of every script.
- `place(geo, name="set")` Turn loose geometry into one studio-dressed object (card art, set dressing).
- `strike()` Remove camera, lights and paper so the same subject can be shot again.
- `shoot(path, res=(1024, 1024), paper="putty", light="catalogue", az=28.0, el=11.0, lens=70.0, target=None, fit=1.14, dist=None, fstop=None, blur=1.0, roll=0.0, samples=96, transparent=False, engine="CYCLES", exposure=0.0)` Light and photograph the scene.
- `card_shot(path, paper="putty", res=(640, 480), fit=0.92, blur=1.6, samples=64, az=24.0, el=16.0, **kw)` Card illustration framing: tight crop, softer backdrop, 4:3. Build the scene with place() and Model.realise().dress(), then call this. The three-ink print pass happens later, on the PNG.
- `portrait(model, path, **kw)` Standard preview of a realised model.

### Geo methods (all return a new Geo)

- `.join(*geos)`
- `.xf(m)`
- `.at(x=0.0, y=0.0, z=0.0)`
- `.rot(x=0.0, y=0.0, z=0.0, about=None)`
- `.rx(d)`
- `.ry(d)`
- `.rz(d)`
- `.scale(x=1.0, y=None, z=None)`
- `.mirror(axis="x")`
- `.both(axis="x")` This geometry plus its mirror image.
- `.face(side)` Turn a mountable part (modelled facing -Y, wall at y=0) towards another side.
- `.stand(side)` Turn a standing part (modelled on z=0, growing up) so it grows out of another side.
- `.aim(direction, roll=0.0)` Turn a standing part so its +Z points along direction.
- `.ground()`
- `.centre()`
- `.mat(new, old = None)` Repaint every face, or only faces using material old.
- `.tag(name)`
- `.only(name)`
- `.without(name)`
- `.warp(fn)` Move every vertex with fn((N,3) array) -> (N,3) array. Subdivide first if needed.
- `.bend(degrees, length)` Bend geometry growing along +Z over `length` forwards (towards -Y).
- `.subdivide(cuts=2)`
- `.bounds()`
<!-- reference:end -->
