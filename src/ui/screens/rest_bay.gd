class_name RestBay
extends Diorama
## The maintenance bay: a bed that charges you, a bench with a good lamp and a bin that shuts by itself.
## `attend` turns the light to one of the three; `use` sends the player's machine there.

const EYE := Vector3(0, 2.6, 9.4)
const AIM := Vector3(0, 0.98, 0)
const FOV := 34.0
const PLACES := {"repair": -3.3, "patch": 0.15, "remove": 3.45}
const HERO_HOME := Vector3(-1.4, 0, 0.12)
const HERO_AT := {"repair": Vector3(-3.35, 0.62, -0.35), "patch": Vector3(-0.75, 0, 0.3), "remove": Vector3(2.3, 0, 0.25)}
const DIM := 0.7
const BRIGHT := 5.5
const PLEASED := 3.0

var lid: Node3D
var socket: Node3D
var _look: Dictionary
var _spots := {}
var _attending := ""


static func create(region: String, character: String) -> RestBay:
	var out := RestBay.new()
	out._look = StallLooks.of(region)
	var air: Dictionary = (out._look.light as Dictionary).duplicate()
	air["ambient"] = [air.ambient[0], float(air.ambient[1]) * 0.75]
	air["key"] = [air.key[0], float(air.key[1]) * 0.5, Vector3(-38, 28, 0)]
	out.light(air)
	out._room()
	out._bed(out.group(Vector3(PLACES.repair, 0, -0.75)))
	out._bench(out.group(Vector3(PLACES.patch, 0, -0.95)))
	out._bin(out.group(Vector3(PLACES.remove, 0, -0.6)))
	out._wall_things()
	for job: String in PLACES:
		var x: float = PLACES[job]
		var spot := out.beam(Vector3(x * 0.92, 4.5, 2.2), Vector3(x, 0.55, -0.5), out._look.warm, DIM, 25.0, 9.0)
		spot.light_specular = 0.4
		out._spots[job] = spot
	out.add_hero(character, HERO_HOME, true, -12.0)
	out.motes(Color(Color(out._look.warm), 0.4), 36)
	out.look_from(EYE, AIM, FOV, 0.0, 11.5)
	return out


func fit(view: Vector2) -> void:
	var squeeze := maxf(1.0, (16.0 / 9.0) / (view.x / maxf(1.0, view.y)))
	camera.fov = rad_to_deg(atan(tan(deg_to_rad(FOV * 0.5)) * squeeze)) * 2.0


# --- Building ---------------------------------------------------------------------------------------

func _room() -> void:
	floor_plane(StallLooks.stuff(_look.floor))
	box(Vector3(40, 12, 0.2), Vector3(0, 5, -2.6), StallLooks.stuff(_look.wall), Vector3.ZERO, null, 0.02)
	box(Vector3(40, 0.9, 0.06), Vector3(0, 0.45, -2.47), StallLooks.stuff(_look.front), Vector3.ZERO, null, 0.02)
	box(Vector3(40, 0.07, 0.1), Vector3(0, 0.92, -2.46), _look.trim, Vector3.ZERO, null, 0.02)
	for i in 15:
		box(Vector3(0.05, 12, 0.05), Vector3(-10.5 + i * 1.5, 5.9, -2.49), _look.trim, Vector3.ZERO, null, 0.015)
	# Conduits, because this used to be somewhere that needed them.
	for i in 3:
		cyl(0.045 + i * 0.012, 40, Vector3(0, 3.72 + i * 0.15, -2.4), ["copper", "steel", "dark_steel"][i], Vector3(0, 0, 90))
	box(Vector3(11.6, 0.012, 3.4), Vector3(0.1, 0.006, 0.1), "rubber", Vector3.ZERO, null, 0.005)
	for i in 24:
		box(Vector3(0.24, 0.014, 0.07), Vector3(-5.5 + i * 0.48, 0.007, 1.76), "yellowed" if i % 2 else "graphite", Vector3.ZERO, null, 0.003)


## A charging cradle somebody has made comfortable.
func _bed(at: Node3D) -> void:
	box(Vector3(2.75, 0.16, 1.3), Vector3(0, 0.3, 0), "dark_steel", Vector3.ZERO, at, 0.03)
	for x: float in [-1.25, 1.25]:
		for z: float in [-0.52, 0.52]:
			cyl(0.05, 0.24, Vector3(x, 0.12, z), "steel", Vector3.ZERO, at)
	box(Vector3(2.6, 0.24, 1.2), Vector3(0, 0.49, 0), "bone", Vector3.ZERO, at, 0.1)
	box(Vector3(1.55, 0.27, 1.27), Vector3(0.52, 0.51, 0), surface("cloth", 0.7, Color("#8E3A2C")), Vector3.ZERO, at, 0.1)
	box(Vector3(0.3, 0.29, 1.29), Vector3(-0.17, 0.52, 0), surface("cloth", 0.7, Color("#EFE7D2")), Vector3.ZERO, at, 0.08)
	box(Vector3(0.6, 0.2, 0.84), Vector3(-0.9, 0.68, 0), "paper", Vector3(0, 6, 9), at, 0.09)
	box(Vector3(0.14, 1.35, 1.34), Vector3(-1.42, 0.68, 0), StallLooks.stuff(_look.back), Vector3.ZERO, at, 0.05)
	socket = group(Vector3(-0.95, 1.72, -1.66), Vector3.ZERO, at)
	box(Vector3(0.46, 0.56, 0.1), Vector3.ZERO, "putty", Vector3.ZERO, socket, 0.03)
	for i in 2:
		box(Vector3(0.1, 0.1, 0.04), Vector3(-0.1 + i * 0.2, 0.08, 0.05), "graphite", Vector3.ZERO, socket, 0.01)
	ball(0.035, Vector3(0, -0.14, 0.06), "led_amber", socket)
	sag(Vector3(-0.85, 1.75, -1.6), Vector3(0.75, 0.62, 0.1), 0.35, 0.028, "rubber", at)
	box(Vector3(0.18, 0.12, 0.12), Vector3(0.8, 0.68, 0.1), "graphite", Vector3(0, 0, -20), at, 0.03)


func _bench(at: Node3D) -> void:
	box(Vector3(2.9, 0.13, 1.15), Vector3(0, 1.08, 0), StallLooks.stuff(["wood_bench", 0.5, "#E2C6A2"]), Vector3.ZERO, at, 0.03)
	for x: float in [-1.32, 1.32]:
		box(Vector3(0.11, 1.02, 0.95), Vector3(x, 0.51, 0), "dark_steel", Vector3.ZERO, at, 0.02)
	box(Vector3(2.6, 0.07, 0.8), Vector3(0, 0.3, 0), "steel", Vector3.ZERO, at, 0.015)
	prop("cardboard_box", Vector3(0.75, 0.33, 0.0), 1.5, 14, at)
	prop("tape_recorder", Vector3(-0.65, 0.33, 0.05), 1.3, -10, at)
	prop("desk_lamp", Vector3(1.05, 1.145, -0.2), 1.6, -38, at)
	prop("multimeter", Vector3(-1.05, 1.145, 0.1), 1.05, 24, at)
	# A card held in a little vice, waiting for its patch.
	var vice := group(Vector3(0.12, 1.15, 0.12), Vector3(-14, -8, 0), at)
	box(Vector3(0.62, 0.1, 0.3), Vector3(0, 0.05, 0), "graphite", Vector3.ZERO, vice, 0.02)
	box(Vector3(0.5, 0.7, 0.04), Vector3(0, 0.44, 0), "teal", Vector3.ZERO, vice, 0.03)
	box(Vector3(0.42, 0.28, 0.02), Vector3(0, 0.56, 0.022), "bone", Vector3.ZERO, vice, 0.01)
	box(Vector3(0.42, 0.2, 0.02), Vector3(0, 0.27, 0.022), "paper", Vector3.ZERO, vice, 0.01)
	for i in 7:
		box(Vector3(0.03, 0.05, 0.05), Vector3(-0.15 + i * 0.05, 0.12, 0.01), "gold_pin", Vector3.ZERO, vice, 0.004)
	cyl(0.02, 0.5, Vector3(-0.5, 1.17, 0.36), "oxblood", Vector3(90, 0, 60), at)
	cyl(0.009, 0.3, Vector3(-0.24, 1.17, 0.21), "steel", Vector3(90, 0, 60), at)
	_tools(group(Vector3(0.0, 2.35, -1.42), Vector3.ZERO, at))
	_chair(group(Vector3(1.62, 0, 1.2), Vector3(0, -32, 0), at))


## A pegboard with an outline for every tool, and one outline too many.
func _tools(at: Node3D) -> void:
	box(Vector3(2.7, 1.25, 0.06), Vector3.ZERO, StallLooks.stuff(_look.back), Vector3.ZERO, at, 0.02)
	for x in 13:
		for y in 6:
			ball(0.017, Vector3(-1.2 + x * 0.2, -0.5 + y * 0.2, 0.03), "graphite", at, 0.4)
	for i in 4:
		var x := -1.05 + i * 0.27
		var long := 0.34 - i * 0.03
		cyl(0.045, 0.24, Vector3(x, 0.3, 0.08), ["oxblood", "teal", "yellowed", "orange"][i] if i < 3 else "graphite", Vector3.ZERO, at)
		cyl(0.014, long, Vector3(x, 0.18 - long * 0.5, 0.08), "steel", Vector3.ZERO, at)
	ring(0.17, 0.035, Vector3(0.22, 0.24, 0.08), "steel", Vector3(90, 0, 0), at)
	box(Vector3(0.09, 0.62, 0.04), Vector3(0.22, -0.22, 0.08), "steel", Vector3.ZERO, at, 0.015)
	box(Vector3(0.34, 0.15, 0.13), Vector3(0.68, 0.3, 0.1), "dark_steel", Vector3.ZERO, at, 0.03)
	cyl(0.035, 0.66, Vector3(0.68, -0.06, 0.1), "rust", Vector3.ZERO, at)
	box(Vector3(0.2, 0.42, 0.008), Vector3(1.1, 0.02, 0.034), "graphite", Vector3(0, 0, 8), at, 0.02)


## With somebody's cardigan over the back.
func _chair(at: Node3D) -> void:
	for x: float in [-0.27, 0.27]:
		cyl(0.028, 0.6, Vector3(x, 0.3, 0.24), "steel", Vector3.ZERO, at)
		cyl(0.028, 1.35, Vector3(x, 0.67, -0.27), "steel", Vector3.ZERO, at)
	box(Vector3(0.64, 0.07, 0.6), Vector3(0, 0.62, 0), "teal", Vector3.ZERO, at, 0.03)
	box(Vector3(0.6, 0.36, 0.05), Vector3(0, 1.16, -0.27), "teal", Vector3.ZERO, at, 0.03)
	var wool := surface("cloth", 1.2, Color("#C9A961"))
	box(Vector3(0.74, 0.62, 0.09), Vector3(0, 1.08, -0.21), wool, Vector3(3, 0, 0), at, 0.045)
	box(Vector3(0.74, 0.52, 0.09), Vector3(0, 1.12, -0.35), wool, Vector3(-4, 0, 0), at, 0.045)
	for x: float in [-0.4, 0.4]:
		box(Vector3(0.16, 0.66, 0.15), Vector3(x, 0.98, -0.28), wool, Vector3(0, 0, x * 16), at, 0.06)


## The lid opens when somebody comes near, and shuts when it has been fed.
func _bin(at: Node3D) -> void:
	box(Vector3(1.24, 1.25, 1.05), Vector3(0, 0.67, 0), StallLooks.stuff(_look.front), Vector3.ZERO, at, 0.07)
	box(Vector3(1.34, 0.12, 1.15), Vector3(0, 1.3, 0), "graphite", Vector3.ZERO, at, 0.04)
	box(Vector3(1.12, 0.02, 0.92), Vector3(0, 1.365, 0), "black_glass", Vector3.ZERO, at, 0.004)
	for x: float in [-0.48, 0.48]:
		cyl(0.1, 0.09, Vector3(x, 0.1, 0.42), "rubber", Vector3(0, 0, 90), at)
	box(Vector3(0.74, 0.34, 0.03), Vector3(0, 0.82, 0.53), "bone", Vector3.ZERO, at, 0.02)
	words("OUT TRAY", Vector3(0, 0.88, 0.55), 0.098, UI.INK, "display", Vector3.ZERO, at)
	words("No returns.", Vector3(0, 0.73, 0.55), 0.09, UI.INK_SOFT, "medium", Vector3.ZERO, at)
	box(Vector3(0.5, 0.06, 0.16), Vector3(0, 0.12, 0.6), "steel", Vector3.ZERO, at, 0.02)
	lid = group(Vector3(0, 1.38, -0.54), Vector3.ZERO, at)
	box(Vector3(1.32, 0.1, 1.12), Vector3(0, 0.05, 0.55), StallLooks.stuff(_look.front), Vector3.ZERO, lid, 0.05)
	box(Vector3(0.44, 0.05, 0.07), Vector3(0, 0.12, 1.0), "steel", Vector3.ZERO, lid, 0.02)
	for i in 4:
		box(Vector3(0.3, 0.42, 0.012), Vector3(-0.72 + i * 0.09, 0.03 + i * 0.012, 0.72 + i * 0.05), ["paper", "putty", "bone", "paper"][i], Vector3(90, 20 + i * 31, 0), at, 0.004)


func _wall_things() -> void:
	# Painted, not written.
	var board := group(Vector3(3.35, 2.85, -2.44))
	box(Vector3(1.5, 0.82, 0.05), Vector3.ZERO, "pcb_green", Vector3.ZERO, board, 0.03)
	box(Vector3(0.36, 0.42, 0.02), Vector3(-0.47, 0.1, 0.03), "bone", Vector3.ZERO, board, 0.01)
	words("0", Vector3(-0.47, 0.1, 0.045), 0.42, UI.INK, "display", Vector3.ZERO, board)
	words("DAYS SINCE", Vector3(0.21, 0.18, 0.04), 0.128, UI.PAPER, "heavy", Vector3.ZERO, board)
	words("LAST INCIDENT", Vector3(0.21, 0.02, 0.04), 0.128, UI.PAPER, "heavy", Vector3.ZERO, board)
	words("Well done everybody", Vector3(0, -0.27, 0.04), 0.13, UI.PAPER, "italic", Vector3.ZERO, board)
	_calendar(group(Vector3(-2.75, 2.16, -2.44), Vector3(0, 0, -2)))
	# One line for each night. They ran out of wall.
	for i in 31:
		var fifth := i % 5 == 4
		var x := 4.85 + (i / 5) * 0.3 + (i % 5) * 0.045 - (0.09 if fifth else 0.0)
		box(Vector3(0.012, 0.3 if fifth else 0.24, 0.01), Vector3(x - (i / 15) * 0.9, 2.95 - (i / 15) * 0.4, -2.495), "bone", Vector3(0, 0, 58 if fifth else i * 7 % 9 - 4), null, 0.002)
	var aid := group(Vector3(-4.75, 2.35, -2.36))
	box(Vector3(0.78, 0.58, 0.2), Vector3.ZERO, "bone", Vector3.ZERO, aid, 0.04)
	words("FIRST AID", Vector3(0, 0.1, 0.11), 0.14, UI.SOLDER, "heavy", Vector3.ZERO, aid)
	words("1 fuse, 1 mint", Vector3(0, -0.1, 0.11), 0.09, UI.INK_SOFT, "medium", Vector3.ZERO, aid)
	_kettle(group(Vector3(4.95, 1.2, -1.9)))
	prop("hanging_lamp", Vector3(0.1, 3.05, -0.6), 1.5, 0)
	ball(0.13, Vector3(0.1, 3.28, -0.6), "led_white")
	lamp(Vector3(0.1, 2.85, -0.3), _look.warm, 1.6, 5.0).light_specular = 0.3


func _calendar(at: Node3D) -> void:
	box(Vector3(0.72, 0.9, 0.02), Vector3.ZERO, "paper", Vector3.ZERO, at, 0.004)
	box(Vector3(0.72, 0.2, 0.024), Vector3(0, 0.35, 0.002), "oxblood", Vector3.ZERO, at, 0.004)
	words("JANUARY", Vector3(0, 0.35, 0.018), 0.13, UI.PAPER, "heavy", Vector3.ZERO, at)
	for i in 31:
		box(Vector3(0.05, 0.055, 0.006), Vector3(-0.27 + (i % 7) * 0.09, 0.16 - (i / 7) * 0.12, 0.012), "putty_dark", Vector3.ZERO, at, 0.002)
	ring(0.066, 0.012, Vector3(-0.27, 0.16, 0.02), "oxblood", Vector3(90, 0, 0), at)


func _kettle(at: Node3D) -> void:
	box(Vector3(1.15, 0.07, 0.7), Vector3(0, 0, 0), StallLooks.stuff(_look.counter), Vector3.ZERO, at, 0.02)
	cyl(0.2, 0.3, Vector3(-0.1, 0.2, 0), "steel", Vector3.ZERO, at, 0.15)
	ball(0.15, Vector3(-0.1, 0.35, 0), "steel", at, 0.4)
	ball(0.03, Vector3(-0.1, 0.43, 0), "graphite", at)
	ring(0.17, 0.03, Vector3(-0.1, 0.4, 0), "graphite", Vector3(90, 0, 0), at)
	cyl(0.03, 0.2, Vector3(-0.31, 0.27, 0), "steel", Vector3(0, 0, 48), at)
	cyl(0.08, 0.13, Vector3(0.28, 0.1, 0.05), "oxblood", Vector3.ZERO, at, 0.09)


# --- Reactions --------------------------------------------------------------------------------------

## Turns the light to one of the places, or back to all of them with "".
func attend(job: String) -> void:
	if job == _attending:
		return
	_attending = job
	var seconds := 0.05 if Settings.val("reduce_motion") else 0.18
	var tween := create_tween().set_parallel()
	for place: String in _spots:
		tween.tween_property(_spots[place], "light_energy", BRIGHT if place == job else (DIM if job != "" else DIM * 2.0), seconds)
	tween.tween_property(lid, "rotation_degrees:x", -72.0 if job == RestJobs.REMOVE else 0.0, seconds).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	if not Settings.val("reduce_motion"):
		var lean: float = 0.0 if job == "" else PLACES[job]
		move_camera(EYE + Vector3(lean * 0.05, 0, 0), AIM + Vector3(lean * 0.13, 0, 0), 0.3)


## Goes there and does it. `then` is called when it has happened.
func use(job: String, then := Callable()) -> void:
	attend(job)
	hero.set_rest_mood(PLEASED)
	if Settings.val("reduce_motion"):
		hero.position = HERO_AT[job]
		_happen(job)
		if then.is_valid():
			then.call()
		return
	var from := hero.position
	var goal: Vector3 = HERO_AT[job]
	var tween := create_tween()
	tween.tween_method(func(t: float) -> void:
		hero.position = from.lerp(goal, t) + Vector3(0, sin(t * PI) * 0.75, 0), 0.0, 1.0, Settings.time(0.34)).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tween.tween_callback(_happen.bind(job))
	tween.tween_interval(Settings.time(0.45))
	if then.is_valid():
		tween.tween_callback(then)


## Where the machine is when the game was closed after the job was done.
func show_used(job: String) -> void:
	hero.position = HERO_AT[job]
	hero.set_rest_mood(PLEASED)
	attend(job)


func _happen(job: String) -> void:
	match job:
		RestJobs.REPAIR:
			Audio.play("rest_repair")
			lamp(socket.position + Vector3(PLACES.repair, 0, -0.3), "#A7D98A", 2.4, 3.0)
			_nap()
		RestJobs.PATCH:
			Audio.play("rest_patch")
			hero.cast()
			_sparks(Vector3(PLACES.patch + 0.12, 1.55, -0.75))
		RestJobs.REMOVE:
			Audio.play("card_delete")
			hero.attack(0.3)
			create_tween().tween_property(lid, "rotation_degrees:x", 0.0, 0.09).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_IN)
			shake(0.6)


## Fourteen minutes, shortened.
func _nap() -> void:
	if Settings.val("reduce_motion"):
		return
	var bright := environment.tonemap_exposure
	var tween := create_tween()
	tween.tween_property(environment, "tonemap_exposure", bright * 0.22, Settings.time(0.18))
	tween.tween_interval(Settings.time(0.2))
	tween.tween_property(environment, "tonemap_exposure", bright, Settings.time(0.25))


func _sparks(at: Vector3) -> void:
	if Settings.val("reduce_motion"):
		return
	if not Settings.val("reduce_flashing"):
		var flash := lamp(at + Vector3(0, 0.1, 0.4), "#FFD9A0", 7.0, 4.0)
		var fade := flash.create_tween()
		fade.tween_property(flash, "light_energy", 0.0, 0.3)
		fade.tween_callback(flash.queue_free)
	for i in 16:
		var bit := ball(0.02, at, "led_amber")
		var push := Vector3(randf_range(-0.9, 0.9), randf_range(0.3, 1.1), randf_range(0.1, 0.9))
		var tween := bit.create_tween()
		tween.tween_method(func(t: float) -> void: bit.position = at + push * t + Vector3(0, -1.5 * t * t, 0), 0.0, 1.0, randf_range(0.3, 0.5))
		tween.tween_callback(bit.queue_free)
