class_name ShopStall
extends Diorama
## The Vendor's stall. Laid out in design pixels (1920x1080 around the middle of the screen) so that the cards and
## boxes the interface draws stand exactly on its shelves at every window size.

const EYE := Vector3(0, 2.2, 9)
const FOV := 34.0
const DESIGN := Vector2(1920, 1080)
const SHELVES := [430.0, 850.0]      ## Where goods stand, in design pixels from the top.
const LEFT := 612.0
const RIGHT := 1908.0
const COUNTER_TOP := 0.5
const TILL := Vector2(306, 925)
const BELL := Vector2(578, 944)

var vendor: Vendor
var bell: Node3D
var _look: Dictionary


static func create(region: String) -> ShopStall:
	var out := ShopStall.new()
	out._look = StallLooks.of(region)
	out.light(out._look.light)
	out._calm_reflections()
	out._wall()
	out._shelves()
	out._counter()
	out._awning()
	out._clutter(region)
	out.vendor = Vendor.create(out, spot(TILL.x, TILL.y, 1.15), region)
	out.vendor.rotation_degrees.y = 9.0
	out._lights()
	out.motes(Color(Color(out._look.warm), 0.35), 40)
	out.look_from(EYE, Vector3(0, EYE.y, 0), FOV, 0.0, 10.4)
	return out


# --- Design pixels ----------------------------------------------------------------------------------

## World units per design pixel at a depth.
static func unit_at(z: float) -> float:
	return tan(deg_to_rad(FOV * 0.5)) * (EYE.z - z) / (DESIGN.y * 0.5)


static func spot(px: float, py: float, z := 0.0) -> Vector3:
	var unit := unit_at(z)
	return Vector3((px - DESIGN.x * 0.5) * unit, EYE.y - (py - DESIGN.y * 0.5) * unit, z)


## Narrow windows keep the whole width in view instead of cutting off the sides.
func fit(view: Vector2) -> void:
	var squeeze := maxf(1.0, (DESIGN.x / DESIGN.y) / (view.x / maxf(1.0, view.y)))
	camera.fov = rad_to_deg(atan(tan(deg_to_rad(FOV * 0.5)) * squeeze)) * 2.0


## A slab whose front face covers a rectangle of design pixels at depth `z`.
func _slab(from: Vector2, to: Vector2, z: float, thick: float, material: Variant, radius := 0.02) -> MeshInstance3D:
	var a := spot(from.x, from.y, z)
	var b := spot(to.x, to.y, z)
	return box(Vector3(b.x - a.x, a.y - b.y, thick), (a + b) * 0.5 - Vector3(0, 0, thick * 0.5), StallLooks.stuff(material), Vector3.ZERO, null, radius)


# --- Building ---------------------------------------------------------------------------------------

## The Vendor's face sits behind glass. A bright sky in it would hide the expression.
func _calm_reflections() -> void:
	if environment.sky != null:
		(environment.sky.sky_material as PanoramaSkyMaterial).energy_multiplier = float(_look.get("gloss", 0.3))


func _wall() -> void:
	box(Vector3(40, 14, 0.2), Vector3(0, 4, -2.5), StallLooks.stuff(_look.wall), Vector3.ZERO, null, 0.02)
	for i in 22:
		box(Vector3(0.07, 14, 0.07), Vector3(-12.0 + i * 1.15, 4, -2.38), _look.trim, Vector3.ZERO, null, 0.02)
	box(Vector3(40, 0.16, 0.12), Vector3(0, 3.1, -2.36), _look.trim, Vector3.ZERO, null, 0.03)


func _shelves() -> void:
	_slab(Vector2(LEFT, 40), Vector2(RIGHT, 930), -0.55, 0.12, _look.back)
	var y := 66.0
	while y < 900.0:
		_slab(Vector2(LEFT, y), Vector2(RIGHT, y + 5), -0.545, 0.02, _look.groove, 0.004)
		y += 33.0
	for top: float in SHELVES:
		_slab(Vector2(LEFT - 4, top), Vector2(RIGHT + 4, top + 9), 0.07, 0.66, _look.board, 0.015)
		_slab(Vector2(LEFT - 4, top + 1), Vector2(RIGHT + 4, top + 47), 0.1, 0.05, _look.rail, 0.012)
		_slab(Vector2(LEFT - 4, top + 2), Vector2(RIGHT + 4, top + 5), 0.115, 0.03, "steel", 0.006)
		_slab(Vector2(LEFT - 4, top + 42), Vector2(RIGHT + 4, top + 46), 0.125, 0.04, "steel", 0.006)
	for x: float in [LEFT - 16, RIGHT + 2]:
		_slab(Vector2(x, 30), Vector2(x + 16, 960), 0.13, 0.75, "dark_steel", 0.02)
		for i in 13:
			_slab(Vector2(x + 6, 100 + i * 62), Vector2(x + 10, 128 + i * 62), 0.135, 0.02, "black_glass", 0.003)


func _counter() -> void:
	box(Vector3(40, 0.11, 1.95), Vector3(0, COUNTER_TOP - 0.055, 1.32), StallLooks.stuff(_look.counter), Vector3.ZERO, null, 0.04)
	box(Vector3(40, 3, 0.1), Vector3(0, COUNTER_TOP - 1.61, 2.16), StallLooks.stuff(_look.front), Vector3.ZERO, null, 0.02)
	box(Vector3(40, 0.05, 0.05), Vector3(0, COUNTER_TOP - 0.16, 2.22), _look.trim, Vector3.ZERO, null, 0.015)
	bell = group(spot(BELL.x, BELL.y, 1.55))
	cyl(0.17, 0.035, Vector3(0, 0.03, 0), "graphite", Vector3.ZERO, bell)
	ball(0.15, Vector3(0, 0.05, 0), "brass", bell, 0.86)
	cyl(0.022, 0.09, Vector3(0, 0.2, 0), "steel", Vector3.ZERO, bell)
	ball(0.035, Vector3(0, 0.245, 0), "steel", bell)


func _awning() -> void:
	const WIDE := 66.0
	for i in 44:
		var x := -520.0 + i * WIDE
		var colour: String = _look.awning[i % 2]
		var cloth := _slab(Vector2(x, 20), Vector2(x + WIDE - 1, 82), 1.0, 0.04, colour, 0.01)
		var unit := unit_at(1.0)
		var hem := cyl(WIDE * unit * 0.497, 0.04, spot(x + WIDE * 0.5, 82, 0.98), colour, Vector3(90, 0, 0))
		for part: MeshInstance3D in [cloth, hem]:
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


## What stands around the stall. Mostly for wide screens; the interface covers the middle.
func _clutter(region: String) -> void:
	prop("cardboard_box", Vector3(-5.6, 0.5, 0.1), 2.6, 18)
	prop("cardboard_box", Vector3(-5.5, 1.42, 0.0), 2.1, -14)
	prop("plastic_crate", Vector3(5.75, 0.5, 0.2), 2.9, -12)
	prop("plastic_crate", Vector3(5.8, 1.27, 0.2), 2.7, 7)
	prop("crt_tv" if region != "cooling" else "aircon_unit", Vector3(5.75, 1.98, 0.2), 2.2, -22)
	_hang_sign()
	# The clock stopped with everything else.
	var clock := group(spot(98, 190, -2.2))
	cyl(0.42, 0.08, Vector3.ZERO, "graphite", Vector3(90, 0, 0), clock)
	cyl(0.37, 0.09, Vector3.ZERO, "paper", Vector3(90, 0, 0), clock)
	box(Vector3(0.035, 0.2, 0.02), Vector3(-0.004, 0.09, 0.06), "graphite", Vector3(0, 0, 1), clock, 0.008)
	box(Vector3(0.025, 0.31, 0.02), Vector3(-0.016, 0.15, 0.07), "graphite", Vector3(0, 0, 6), clock, 0.008)


## Hooked over the edge of the counter on two wires.
func _hang_sign() -> void:
	const FRONT := 2.36
	var unit := unit_at(FRONT)
	var plate := group(spot(306, 1032, FRONT))
	for side: float in [-1.0, 1.0]:
		cyl(1.6 * unit, 34 * unit, Vector3(side * 190 * unit, 52 * unit, 0), "dark_steel", Vector3.ZERO, plate)
	box(Vector3(480 * unit, 78 * unit, 0.05), Vector3.ZERO, "bone", Vector3.ZERO, plate, 0.03)
	box(Vector3(466 * unit, 64 * unit, 0.055), Vector3.ZERO, _look.plate, Vector3.ZERO, plate, 0.02)
	var wide := UI.font("display").get_string_size(_look.sign, HORIZONTAL_ALIGNMENT_LEFT, -1, 100).x
	words(_look.sign, Vector3(0, 13 * unit, 0.04), minf(36.0, 43000.0 / wide) * unit, UI.PAPER, "display", Vector3.ZERO, plate)
	words(_look.small, Vector3(0, -15 * unit, 0.04), 21 * unit, UI.PAPER, "medium", Vector3.ZERO, plate)


func _lights() -> void:
	beam(spot(330, -60, 3.4), spot(300, 700, 1.0), _look.warm, 3.2, 34.0, 9.0).light_specular = 0.3
	for x: float in [800.0, 1260.0, 1720.0]:
		lamp(spot(x, 96, 0.75), _look.warm, 1.5, 3.4)
	lamp(spot(1260, 560, 0.9), _look.warm, 1.0, 4.4)


## The bell on the counter, struck.
func ring_bell() -> void:
	Audio.play("boot_beep", 1.9, -5.0)
	if Settings.val("reduce_motion"):
		return
	var tween := create_tween()
	tween.tween_property(bell, "scale", Vector3(1.06, 0.86, 1.06), 0.04)
	tween.tween_property(bell, "scale", Vector3.ONE, 0.22).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)
