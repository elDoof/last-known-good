class_name CacheCrate
extends Diorama
## A crate at the end of a corridor, and the part inside it. `open` takes the lid off and lifts the part out.

const EYE := Vector3(0.2, 2.35, 8.2)
const AIM := Vector3(0, 1.5, 0)
const FOV := 34.0
const SHIFT := 1.12          ## Pushes the crate left of the middle, next to the text.
const BOX := Vector3(2.5, 1.35, 1.6)
const TOP := 1.55            ## Height of the lid above the floor.
const HERO_AT := Vector3(-2.35, 0, 0.7)
const RISE := Vector3(0, 2.62, 0.35)
const PEANUTS := 34
const PLEASED := 3.0

var lid: Node3D
var part: Node3D
var _crate: Node3D
var _look: Dictionary
var _glow: OmniLight3D
var _peanuts: Array[Node3D] = []


## `id` may be empty: somebody else got here first.
static func create(region: String, character: String, id: String) -> CacheCrate:
	var out := CacheCrate.new()
	out._look = StallLooks.of(region)
	var air: Dictionary = (out._look.light as Dictionary).duplicate()
	air["ambient"] = [air.ambient[0], float(air.ambient[1]) * 0.65]
	air["key"] = [air.key[0], float(air.key[1]) * 0.45, Vector3(-36, 30, 0)]
	air["rim"] = [air.rim[0], float(air.rim[1]) * 0.45, air.rim[2]]
	out.light(air)
	out._room()
	out._crate = out.group(Vector3.ZERO, Vector3(0, -14, 0))
	out._box(out._crate)
	out._lid(out._crate)
	out._fill(id)
	out.beam(Vector3(0.6, 5.2, 3.0), Vector3(0, 1.0, 0), out._look.warm, 7.5, 27.0, 11.0).light_specular = 0.4
	out._glow = out.lamp(Vector3(0, 1.75, 0.2), "#FFD9A0", 0.0, 5.0)
	out.add_hero(character, HERO_AT, true, 16.0)
	out.motes(Color(Color(out._look.warm), 0.45), 46)
	out.look_from(EYE, AIM, FOV, SHIFT, 10.5)
	return out


func fit(view: Vector2) -> void:
	var squeeze := maxf(1.0, (16.0 / 9.0) / (view.x / maxf(1.0, view.y)))
	camera.fov = rad_to_deg(atan(tan(deg_to_rad(FOV * 0.5)) * squeeze)) * 2.0


# --- Building ---------------------------------------------------------------------------------------

func _room() -> void:
	floor_plane(StallLooks.stuff(_look.floor))
	box(Vector3(40, 12, 0.2), Vector3(0, 5, -3.2), StallLooks.stuff(_look.wall), Vector3.ZERO, null, 0.02)
	box(Vector3(40, 0.5, 0.12), Vector3(0, 0.25, -3.05), _look.trim, Vector3.ZERO, null, 0.03)
	for i in 17:
		box(Vector3(0.09, 12, 0.09), Vector3(-12.0 + i * 1.5, 5.9, -3.06), _look.trim, Vector3.ZERO, null, 0.02)
	words("STORES", Vector3(-1.9, 3.35, -2.86), 0.9, Color(UI.PAPER, 0.75), "display")
	words("Shelf 9. Ask first.", Vector3(-2.2, 2.78, -2.86), 0.192, Color(UI.PAPER, 0.75), "medium")
	_shelf(group(Vector3(3.0, 0, -2.4)))
	_shelf(group(Vector3(-5.6, 0, -2.3)))
	prop("plastic_crate", Vector3(-4.3, 0, -0.7), 2.7, 24)
	prop("cardboard_box", Vector3(-4.35, 0.72, -0.7), 2.0, -12)
	prop("cardboard_box", Vector3(2.55, 0, -0.9), 2.5, 32)
	for i in 5:
		box(Vector3(0.36, 0.09, 2.0), Vector3(-1.15 + i * 0.575, 0.15, 0), surface("wood_bench", 0.6, Color("#C9A27A")), Vector3(0, -14, 0), null, 0.015)
	for z: float in [-0.8, 0.0, 0.8]:
		box(Vector3(2.8, 0.1, 0.16), Vector3(0, 0.05, z).rotated(Vector3.UP, deg_to_rad(-14)), surface("wood_bench", 0.6, Color("#A98560")), Vector3(0, -14, 0), null, 0.015)


func _shelf(at: Node3D) -> void:
	for x: float in [-1.0, 1.0]:
		box(Vector3(0.08, 3.4, 0.6), Vector3(x, 1.7, 0), "dark_steel", Vector3.ZERO, at, 0.015)
	for y: float in [0.5, 1.45, 2.4]:
		box(Vector3(2.0, 0.06, 0.64), Vector3(0, y, 0), "steel", Vector3.ZERO, at, 0.01)
	var things := ["tape_recorder", "multimeter", "boombox", "cardboard_box", "pocket_cassette", "scope_instrument"]
	for i in 6:
		prop(things[i], Vector3(-0.5 + (i % 2) * 0.95, [0.53, 1.48, 2.43][i / 2], 0.02), 1.15, -20 + i * 13, at)


## Planks on a frame, with corners somebody has tried before.
func _box(at: Node3D) -> void:
	var plank := surface("wood_bench", 0.55, Color(1.75, 1.5, 1.2))
	var frame := surface("wood_bench", 0.55, Color(1.25, 1.05, 0.82))
	for row in 4:
		var y := 0.2 + BOX.y * (row + 0.5) / 4.0
		var tall := BOX.y / 4.0 - 0.022
		for side: float in [-1.0, 1.0]:
			box(Vector3(BOX.x, tall, 0.07), Vector3(0, y, side * BOX.z * 0.5), plank, Vector3.ZERO, at, 0.012)
			box(Vector3(0.07, tall, BOX.z), Vector3(side * BOX.x * 0.5, y, 0), plank, Vector3.ZERO, at, 0.012)
	box(Vector3(BOX.x - 0.1, 0.05, BOX.z - 0.1), Vector3(0, 0.24, 0), "graphite", Vector3.ZERO, at)
	for x: float in [-1.0, 1.0]:
		for z: float in [-1.0, 1.0]:
			box(Vector3(0.17, BOX.y + 0.03, 0.17), Vector3(x * BOX.x * 0.5, 0.2 + BOX.y * 0.5, z * BOX.z * 0.5), frame, Vector3.ZERO, at, 0.02)
			for y: float in [0.3, 0.2 + BOX.y - 0.1]:
				box(Vector3(0.21, 0.13, 0.21), Vector3(x * BOX.x * 0.5, y, z * BOX.z * 0.5), "dark_steel", Vector3.ZERO, at, 0.02)
	var front := BOX.z * 0.5 + 0.045
	words("THIS WAY UP", Vector3(-0.3, 1.18, front), 0.18, UI.INK, "display", Vector3(0, 0, 1), at)
	# The arrow disagrees.
	box(Vector3(0.07, 0.42, 0.006), Vector3(0.78, 0.95, front), "graphite", Vector3.ZERO, at, 0.002)
	for side: float in [-1.0, 1.0]:
		box(Vector3(0.07, 0.24, 0.006), Vector3(0.78 + side * 0.075, 0.79, front), "graphite", Vector3(0, 0, side * -45), at, 0.002)
	box(Vector3(0.82, 0.5, 0.008), Vector3(-0.6, 0.68, front), "paper", Vector3(0, 0, -2), at, 0.002)
	words("TO: THE OCCUPANT", Vector3(-0.6, 0.79, front + 0.008), 0.09, UI.INK, "heavy", Vector3(0, 0, -2), at)
	words("FROM: STORES", Vector3(-0.63, 0.66, front + 0.008), 0.085, UI.INK, "medium", Vector3(0, 0, -2), at)
	words("signed for, 1 Jan 1900", Vector3(-0.6, 0.54, front + 0.008), 0.078, UI.OXBLOOD, "italic", Vector3(0, 0, -2), at)


func _lid(at: Node3D) -> void:
	lid = group(Vector3(0, TOP + 0.06, 0), Vector3.ZERO, at)
	for i in 5:
		box(Vector3(BOX.x + 0.2, 0.08, (BOX.z + 0.2) / 5.0 - 0.02), Vector3(0, 0, (i - 2) * (BOX.z + 0.2) / 5.0), surface("wood_bench", 0.55, Color(1.8, 1.55, 1.25)), Vector3.ZERO, lid, 0.012)
	for x: float in [-0.95, 0.95]:
		box(Vector3(0.2, 0.06, BOX.z + 0.16), Vector3(x, 0.06, 0), surface("wood_bench", 0.55, Color(1.25, 1.05, 0.82)), Vector3.ZERO, lid, 0.012)
	var tape := box(Vector3(0.24, 0.012, BOX.z + 0.24), Vector3(0.1, 0.05, 0), "orange", Vector3.ZERO, lid, 0.003)
	tape.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


## Packing peanuts, and a part lying in them if there still is one.
func _fill(id: String) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 9
	for i in PEANUTS:
		var at := Vector3(rng.randf_range(-1.05, 1.05), 1.28 + rng.randf_range(-0.05, 0.1), rng.randf_range(-0.6, 0.6))
		var bit := ball(rng.randf_range(0.09, 0.14), at, ["bone", "paper", "putty"][i % 3], _crate, 0.7)
		bit.visible = false
		_peanuts.append(bit)
	if id != "":
		part = HardwareInstall.board(self, id, Vector3(0, 0.85, 0.1))
		part.visible = false


# --- Opening ----------------------------------------------------------------------------------------

## The crate looks up when pointed at.
func attend(on: bool) -> void:
	if Settings.val("reduce_motion") or not lid.visible:
		return
	var tween := create_tween().set_parallel().set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tween.tween_property(lid, "position:y", TOP + (0.17 if on else 0.06), 0.12)
	tween.tween_property(lid, "rotation_degrees:z", 2.5 if on else 0.0, 0.12)
	tween.tween_property(_glow, "light_energy", 1.4 if on else 0.0, 0.12)


## Takes the lid off, then calls `then` once the part is in the air.
func open(then := Callable()) -> void:
	hero.set_rest_mood(PLEASED)
	if Settings.val("reduce_motion"):
		show_open()
		if then.is_valid():
			then.call()
		return
	var tween := create_tween()
	for turn: float in [2.5, -2.0]:
		tween.tween_property(_crate, "rotation_degrees:z", turn, Settings.time(0.05))
	tween.tween_property(_crate, "rotation_degrees:z", 0.0, Settings.time(0.04))
	tween.tween_callback(_pop)
	tween.tween_method(func(t: float) -> void:
		lid.position = Vector3(0, TOP + 0.06, 0).lerp(Vector3(3.6, 0.7, -1.4), t) + Vector3(0, sin(t * PI) * 2.6, 0)
		lid.rotation_degrees = Vector3(t * 60.0, t * 40.0, -t * 250.0), 0.0, 1.0, Settings.time(0.42)).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	if part != null:
		tween.parallel().tween_property(part, "position", RISE, Settings.time(0.5)).set_delay(Settings.time(0.12)).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tween.parallel().tween_property(part, "rotation_degrees", Vector3(-4, -16, 0), Settings.time(0.5)).from(Vector3(-70, 40, 0)).set_delay(Settings.time(0.12)).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tween.tween_callback(func() -> void: lid.visible = false)
	tween.tween_interval(Settings.time(0.35))
	if then.is_valid():
		tween.tween_callback(then)


func _pop() -> void:
	Audio.play("hit_heavy")
	Audio.play("hardware_get" if part != null else "task_end")
	shake(0.8)
	_reveal()
	create_tween().tween_property(_glow, "light_energy", 3.4 if part != null else 0.6, 0.1)
	for i in 14:
		var from := Vector3(randf_range(-0.7, 0.7), 1.5, randf_range(-0.3, 0.5))
		var push := Vector3(randf_range(-1.7, 1.7), randf_range(2.2, 4.4), randf_range(0.2, 1.8))
		var bit := ball(randf_range(0.07, 0.11), from, ["bone", "paper"][i % 2], null, 0.7)
		var tween := bit.create_tween()
		tween.tween_method(func(t: float) -> void:
			var at := from + push * t + Vector3(0, -6.0 * t * t, 0)
			bit.position = Vector3(at.x, maxf(at.y, 0.07), at.z), 0.0, 1.05, randf_range(0.65, 0.85))


func _reveal() -> void:
	for bit in _peanuts:
		bit.visible = true
	if part != null:
		part.visible = true


## The crate as it is after it has been opened: lid leaning on the wall, part gone or held up.
func show_open(with_part := true) -> void:
	_reveal()
	lid.position = Vector3(1.75, 0.95, -0.7)
	lid.rotation_degrees = Vector3(0, 0, -74)
	if part != null:
		part.position = RISE
		part.rotation_degrees = Vector3(-4, -16, 0)
		part.visible = with_part
	hero.set_rest_mood(PLEASED)
	_glow.light_energy = 1.2
