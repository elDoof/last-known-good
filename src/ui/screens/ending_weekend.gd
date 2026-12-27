class_name EndingWeekend
extends Diorama
## The machines' first Saturday: a promenade, a street clock that has run out of jobs, deck chairs and the sea.
## It is the only bright place in the game. The day passes as the calendar is torn off.

const EYE := Vector3(0.0, 2.05, 11.0)
const AIM := Vector3(0.0, 1.62, 0.0)
const FOV := 39.0
const SHIFT := -1.78           ## Everything stands right of the calendar.
const QUAY := -1.9             ## Where the paving ends.
const SEA := -0.75
const HAND_ANGLES := [20.0, 95.0, 160.0, 215.0, 290.0, 330.0]
const CLOCK := Vector3(-2.15, 0, -0.6)
const FLAGS := ["orange", "paper", "teal", "yellowed", "oxblood"]
## Sky, sunlight, its strength, its angles, surrounding light, its strength, lamps.
const HOURS := [
	["#1C2532", "#8FA9C4", 0.35, Vector3(-38, 40, 0), "#5D7088", 0.30, 1.0],
	["#C9DDD6", "#FFDFAE", 2.5, Vector3(-24, -48, 0), "#D8DCCB", 0.62, 0.0],
	["#6FBBD0", "#FFF1D2", 2.0, Vector3(-52, -22, 0), "#CFE3E2", 0.70, 0.0],
	["#93C6C4", "#FFE2A8", 2.4, Vector3(-38, 36, 0), "#DCD9BE", 0.60, 0.0],
	["#EE9E62", "#FFA658", 2.3, Vector3(-14, 62, 0), "#C98F7E", 0.55, 0.9],
]
const HOUR_SECONDS := 2.6

var _hour := 0.0
var _sea: StandardMaterial3D
var _hands: Array[Node3D] = []
var _lamps: Array[OmniLight3D] = []
var _face_light: StandardMaterial3D
var _passing: Tween
var _fin: Node3D


static func open(hero_id: String) -> EndingWeekend:
	var out := EndingWeekend.new()
	out.parallax = true
	out.light({"sky": HOURS[0][0], "ambient": [HOURS[0][4], HOURS[0][5]], "key": [HOURS[0][1], HOURS[0][2], HOURS[0][3]], "fog": [HOURS[0][0], 0.0035], "env": "junkyard", "exposure": 1.25})
	out._build_ground()
	out._build_clock()
	out._build_bunting()
	out._build_beach()
	out._build_company(hero_id)
	out.look_from(EYE, AIM, FOV, SHIFT)
	out._set_hour(0.0)
	return out


# --- The place --------------------------------------------------------------------------------------

func _build_ground() -> void:
	box(Vector3(46, 0.6, 12), Vector3(0, -0.3, QUAY + 6.0), _stone(Color("#DCC090")), Vector3.ZERO, null, 0.04)
	box(Vector3(46, 0.14, 0.42), Vector3(0, 0.05, QUAY + 0.2), _stone(Color("#EFDDB4")), Vector3.ZERO, null, 0.04)
	for x in range(-9, 10):
		box(Vector3(0.03, 0.01, 11.0), Vector3(x * 1.6, 0.004, QUAY + 6.0), "putty_dark", Vector3.ZERO, null, 0.004)
	_sea = StandardMaterial3D.new()
	_sea.roughness = 0.16
	_sea.metallic = 0.25
	var ripple := FastNoiseLite.new()
	ripple.frequency = 0.03
	var normal := NoiseTexture2D.new()
	normal.seamless = true
	normal.as_normal_map = true
	normal.bump_strength = 5.0
	normal.noise = ripple
	_sea.normal_enabled = true
	_sea.normal_texture = normal
	_sea.normal_scale = 0.6
	_sea.uv1_scale = Vector3(26, 13, 1)
	plane(Vector2(160, 80), Vector3(0, SEA, -42), _sea, Vector3(-90, 0, 0))
	animate(func(t: float) -> void: _sea.uv1_offset = Vector3(t * 0.010, t * 0.022, 0))
	# The far side: a low coast of old cases.
	for i in 26:
		var tall := 0.5 + fmod(i * 7.3, 1.7)
		box(Vector3(2.4 + fmod(i * 3.7, 3.0), tall, 1.0), Vector3(-46 + i * 3.6, SEA + tall * 0.5, -66 - fmod(i * 5.0, 6.0)), "putty_dark", Vector3.ZERO, null, 0.1)


## Sun-warmed paving. The library's concrete is too grey for a Saturday.
static func _stone(tint: Color) -> StandardMaterial3D:
	var out := StandardMaterial3D.new()
	out.albedo_color = tint
	out.roughness = 0.95
	out.normal_enabled = true
	out.normal_texture = load("res://assets/textures/concrete_normal.webp")
	out.uv1_triplanar = true
	out.uv1_scale = Vector3.ONE * 0.4
	return out


## The Scheduler's clock. Its hands point every way until there is nothing left to do.
func _build_clock() -> void:
	var post := group(CLOCK)
	cyl(0.30, 0.16, Vector3(0, 0.08, 0), "graphite", Vector3.ZERO, post)
	cyl(0.07, 2.9, Vector3(0, 1.5, 0), "graphite", Vector3.ZERO, post)
	ring(0.16, 0.05, Vector3(0, 2.2, 0), "brass", Vector3.ZERO, post)
	cyl(0.66, 0.34, Vector3(0, 3.45, 0), "graphite", Vector3(90, 0, 0), post)
	ring(0.68, 0.09, Vector3(0, 3.45, 0.17), "brass", Vector3(90, 0, 0), post)
	_face_light = StandardMaterial3D.new()
	_face_light.albedo_color = UI.PAPER
	_face_light.emission_enabled = true
	_face_light.emission = Color("#FFE2B0")
	cyl(0.58, 0.02, Vector3(0, 3.45, 0.18), _face_light, Vector3(90, 0, 0), post)
	for i in 12:
		var arm := group(Vector3(0, 3.45, 0.195), Vector3(0, 0, i * 30.0), post)
		box(Vector3(0.035, 0.11 if i % 3 == 0 else 0.06, 0.01), Vector3(0, 0.49, 0), "graphite", Vector3.ZERO, arm, 0.004)
	for i in HAND_ANGLES.size():
		var hand := group(Vector3(0, 3.45, 0.205 + i * 0.006), Vector3(0, 0, HAND_ANGLES[i]), post)
		var long := 0.44 - (i % 3) * 0.09
		box(Vector3(0.045 - (i % 3) * 0.008, long, 0.008), Vector3(0, long * 0.5 - 0.05, 0), "orange" if i == 0 else "graphite", Vector3.ZERO, hand, 0.004)
		_hands.append(hand)
	cyl(0.05, 0.05, Vector3(0, 3.45, 0.24), "brass", Vector3(90, 0, 0), post)
	words("QUEUE EMPTY", Vector3(0, 2.62, 0.142), 0.15, UI.INK, "mono", Vector3.ZERO, post)
	box(Vector3(1.05, 0.24, 0.05), Vector3(0, 2.62, 0.11), "paper", Vector3.ZERO, post, 0.02)


func _build_bunting() -> void:
	var ends := [Vector3(-9.0, 4.3, -1.2), Vector3(CLOCK.x, 4.15, CLOCK.z), Vector3(3.1, 4.4, -1.3), Vector3(9.5, 4.2, -1.2)]
	cyl(0.05, 4.4, Vector3(3.1, 2.2, -1.3), "graphite")
	for part in 3:
		var from: Vector3 = ends[part]
		var to: Vector3 = ends[part + 1]
		sag(from, to, 0.55, 0.012, "graphite")
		for i in range(1, 12):
			var t := i / 12.0
			var at := from.lerp(to, t) - Vector3(0, 0.55 * 4.0 * t * (1.0 - t), 0)
			if i % 4 == 2:
				ball(0.07, at - Vector3(0, 0.08, 0), _face_light)
				_lamps.append(lamp(at - Vector3(0, 0.1, 0), "#FFCB85", 0.0, 3.4))
			else:
				var flag := _put(_triangle(), at, FLAGS[(i + part) % FLAGS.size()], Vector3(0, 0, sin(i * 2.1) * 7.0), null)
				animate(func(time: float) -> void: flag.rotation.x = sin(time * 1.7 + at.x * 1.3) * 0.22)


static func _triangle() -> PrismMesh:
	var out := PrismMesh.new()
	out.size = Vector3(0.27, -0.34, 0.012)
	return out


# --- Things to do on a Saturday ---------------------------------------------------------------------

func _build_beach() -> void:
	_parasol(Vector3(3.45, 0, 0.0))
	_deck_chair(Vector3(3.75, 0, 0.55), -24.0, "teal")
	_deck_chair(Vector3(-0.35, 0, -1.15), 14.0, "orange")
	prop("boombox", Vector3(-0.95, 0, 0.5), 1.35, 200)
	# The calculator, with its feet in the water, and the thing that lets it win.
	var small := group(Vector3(1.25, 0.12, QUAY + 0.2), Vector3(0, 158, 0))
	box(Vector3(0.40, 0.56, 0.11), Vector3(0, 0.30, 0), "putty", Vector3(-8, 0, 0), small, 0.04)
	box(Vector3(0.30, 0.12, 0.02), Vector3(0, 0.46, 0.06), "black_glass", Vector3(-8, 0, 0), small, 0.01)
	for i in 9:
		box(Vector3(0.07, 0.06, 0.03), Vector3(-0.1 + i % 3 * 0.1, 0.32 - i / 3 * 0.09, 0.075), "orange" if i == 8 else "keycap_dark", Vector3(-8, 0, 0), small, 0.01)
	for side: float in [-0.09, 0.09]:
		var leg := cyl(0.018, 0.42, Vector3(side, -0.12, 0.16), "graphite", Vector3(24, 0, 0), small)
		animate(func(t: float) -> void: leg.rotation.x = 0.42 + sin(t * 2.4 + side * 20.0) * 0.28)
	_fin = group(Vector3(2.6, SEA, -5.0))
	var fin := PrismMesh.new()
	fin.size = Vector3(0.75, 0.62, 0.09)
	fin.left_to_right = 0.86
	_put(fin, Vector3(0, 0.26, 0), "graphite", Vector3.ZERO, _fin)
	animate(func(t: float) -> void:
		_fin.position = Vector3(2.2 + sin(t * 0.32) * 2.4, SEA + sin(t * 1.4) * 0.05, -5.0 + cos(t * 0.32) * 1.1)
		_fin.rotation.y = 0.0 if cos(t * 0.32) > 0.0 else PI)


func _parasol(at: Vector3) -> void:
	cyl(0.035, 2.5, at + Vector3(0, 1.25, 0), "bone", Vector3(0, 0, -6))
	var top := group(at + Vector3(0.13, 2.45, 0), Vector3(0, 0, -6))
	const PIECES := 10
	for i in PIECES:
		var tool := SurfaceTool.new()
		tool.begin(Mesh.PRIMITIVE_TRIANGLES)
		var a := TAU * i / PIECES
		var b := TAU * (i + 1) / PIECES
		for point: Vector3 in [Vector3(0, 0.42, 0), Vector3(cos(a), 0, sin(a)) * 1.35, Vector3(cos(b), 0, sin(b)) * 1.35]:
			tool.add_vertex(point)
		tool.generate_normals()
		var cloth := StandardMaterial3D.new()
		cloth.albedo_color = UI.ORANGE if i % 2 == 0 else UI.PAPER
		cloth.cull_mode = BaseMaterial3D.CULL_DISABLED
		cloth.roughness = 0.9
		_put(tool.commit(), Vector3.ZERO, cloth, Vector3.ZERO, top)


func _deck_chair(at: Vector3, turn: float, stripe: String) -> void:
	var chair := group(at, Vector3(0, turn, 0))
	for side: float in [-0.36, 0.36]:
		box(Vector3(0.05, 1.45, 0.06), Vector3(side, 0.55, -0.12), "bone", Vector3(-42, 0, 0), chair, 0.015)
		box(Vector3(0.05, 1.05, 0.06), Vector3(side * 0.86, 0.36, -0.06), "bone", Vector3(48, 0, 0), chair, 0.015)
	for i in 6:
		box(Vector3(0.113, 1.18, 0.012), Vector3(-0.283 + i * 0.113, 0.54, -0.02), stripe if i % 2 == 0 else "paper", Vector3(-42, 0, 0), chair, 0.004)


## Whoever got here, and whoever else turned up.
func _build_company(hero_id: String) -> void:
	add_hero(hero_id, Vector3(0.85, 0, 0.9), true, -44.0)
	hero.set_rest_mood(3.0)
	for guest: Array in [["sentry_av", Vector3(2.45, 0, -0.75), false, 30.0, 1.0], ["feral_inkjet", Vector3(-0.35, 0.52, -1.0), true, -30.0, 0.62],
			["swollen_cap", Vector3(3.72, 0.44, 0.5), false, 24.0, 0.62], ["bios_clerk", Vector3(-3.9, 0, 0.6), true, -10.0, 0.9], ["popup", Vector3(7.1, 0, -0.9), false, 20.0, 0.8]]:
		if not ResourceLoader.exists("res://assets/models/enemies/%s.glb" % guest[0]):
			continue
		var rig := ModelRig.create("enemies", guest[0], guest[2])
		rig.position = guest[1]
		rig.rotation_degrees.y = guest[3]
		rig.scale = Vector3.ONE * float(guest[4])
		rig.set_rest_mood(3.0)
		add_child(rig)


# --- The day ----------------------------------------------------------------------------------------

func turn_to(index: int) -> void:
	if index == 0:
		_settle_hands()
		return
	_pass_time(minf(index, HOURS.size() - 1))
	if index == 1:
		Audio.play("lore_found")
		hero.mood(3.0, 2.0)


## Every hand comes round to the same place, one after another.
func _settle_hands() -> void:
	if not is_inside_tree() or Settings.val("reduce_motion"):
		_point_hands(1.0)
		return
	var tween := create_tween()
	tween.tween_interval(Settings.time(1.4))
	tween.tween_callback(Audio.play.bind("charge", 0.7))
	tween.tween_method(_point_hands, 0.0, 1.0, Settings.time(1.6)).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func _point_hands(share: float) -> void:
	for i in _hands.size():
		var goal := 360.0 if HAND_ANGLES[i] > 180.0 else 0.0
		_hands[i].rotation_degrees.z = lerpf(HAND_ANGLES[i], goal, share)


func _pass_time(to: float) -> void:
	_point_hands(1.0)
	if _passing != null:
		_passing.kill()
	if not is_inside_tree() or Settings.val("reduce_motion"):
		_set_hour(to)
		return
	_passing = create_tween()
	_passing.tween_method(_set_hour, _hour, to, Settings.time(HOUR_SECONDS)).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)


## Any moment of the day, by blending the two hours around it.
func _set_hour(at: float) -> void:
	_hour = at
	var from: Array = HOURS[int(floorf(at))]
	var to: Array = HOURS[mini(int(floorf(at)) + 1, HOURS.size() - 1)]
	var t := at - floorf(at)
	var sky := Color(from[0]).lerp(Color(to[0]), t)
	environment.background_color = sky
	environment.fog_light_color = sky
	key_light.light_color = Color(from[1]).lerp(Color(to[1]), t)
	key_light.light_energy = lerpf(from[2], to[2], t)
	key_light.rotation_degrees = (from[3] as Vector3).lerp(to[3], t)
	environment.ambient_light_color = Color(from[4]).lerp(Color(to[4]), t)
	environment.ambient_light_energy = lerpf(from[5], to[5], t)
	_sea.albedo_color = sky.lerp(Color("#0F5F70"), 0.72)
	var lamps := lerpf(from[6], to[6], t)
	_face_light.emission_energy_multiplier = 0.15 + lamps * 1.6
	for light in _lamps:
		light.light_energy = lamps * 0.9


func answer() -> void:
	pass


func close() -> void:
	_pass_time(HOURS.size() - 1.0)
