class_name Ending1900
extends Diorama
## The date has rolled over and it is 1900: a mantelpiece, gas light, a clock that is right again,
## and several hundred cards of a very polite correspondence.

const COUNTER := [Vector3(-0.02, 1.98, 1.75), Vector3(-0.02, 1.86, 0.0)]
const ROOM := [Vector3(0.0, 1.95, 5.3), Vector3(0.0, 1.62, 0.0)]
const CARDS := [Vector3(-1.22, 2.05, 2.48), Vector3(-1.14, 1.80, 0.0)]
const HEARTH := [Vector3(0.1, 1.55, 4.4), Vector3(0.0, 1.45, 0.0)]
const FOV := 34.0
const SHIFT := 1.22            ## Everything stands left of the cards.
const SHELF := 1.62
const DIGIT := Vector2(0.15, 0.24)
const FLIP_AT := 1.8
const COLD := "#9FB4C4"
const WARM := "#FFC98A"
const EMBER := 1.7            ## How brightly the coals glow.

var _digits: Array[Label3D] = []
var _gas: Array[OmniLight3D] = []
var _mantles: Array[StandardMaterial3D] = []
var _fire: OmniLight3D
var _is_1900 := false
var _shot: Array = COUNTER
var _moving: Tween


static func open() -> Ending1900:
	var out := Ending1900.new()
	out.light({"sky": "#120E0A", "ambient": ["#8A6E50", 0.10], "key": [COLD, 0.55, Vector3(-34, 24, 0)], "fog": ["#1B130C", 0.0], "env": "junkyard", "exposure": 1.05})
	out.environment.adjustment_enabled = true
	out._build_wall()
	out._build_fireplace()
	out._build_shelf()
	out._build_gas()
	out.look_from(COUNTER[0], COUNTER[1], FOV, 0.52)
	return out


# --- The room ---------------------------------------------------------------------------------------

func _build_wall() -> void:
	plane(Vector2(16, 8), Vector3(0, 3.4, -0.62), Diorama.surface("cloth", 0.8, Color("#6E4A3A")))
	for i in 27:
		box(Vector3(0.10, 6.0, 0.01), Vector3(-7.8 + i * 0.6, 4.2, -0.61), "oxblood", Vector3.ZERO, null, 0.004)
	for i in 26:
		for row in 5:
			var at := Vector3(-7.5 + i * 0.6, 2.2 + row * 0.62 + (i % 2) * 0.31, -0.605)
			box(Vector3(0.11, 0.11, 0.004), at, "copper", Vector3(0, 0, 45), null, 0.002)
			box(Vector3(0.05, 0.05, 0.008), at, "oxblood", Vector3(0, 0, 45), null, 0.002)
	box(Vector3(16, 1.25, 0.10), Vector3(0, 0.62, -0.58), Diorama.surface("wood_bench", 0.5, Color("#6A4630")), Vector3.ZERO, null, 0.02)
	box(Vector3(16, 0.09, 0.18), Vector3(0, 1.27, -0.55), Diorama.surface("wood_bench", 0.5, Color("#7C5438")), Vector3.ZERO, null, 0.03)
	floor_plane(Diorama.surface("wood_bench", 0.4, Color("#4A3222")))


func _build_fireplace() -> void:
	var stone := Diorama.surface("concrete", 0.7, Color("#B8A68A"))
	for side: float in [-1.0, 1.0]:
		box(Vector3(0.46, SHELF - 0.12, 0.50), Vector3(side * 1.45, (SHELF - 0.12) * 0.5, -0.32), stone, Vector3.ZERO, null, 0.03)
		box(Vector3(0.58, 0.14, 0.60), Vector3(side * 1.45, 0.07, -0.30), stone, Vector3.ZERO, null, 0.02)
		box(Vector3(0.30, 0.9, 0.03), Vector3(side * 1.45, 0.78, -0.06), "oxblood", Vector3.ZERO, null, 0.02)
	box(Vector3(3.36, 0.42, 0.46), Vector3(0, SHELF - 0.33, -0.33), stone, Vector3.ZERO, null, 0.03)
	box(Vector3(2.5, 1.2, 0.05), Vector3(0, 0.62, -0.57), "graphite", Vector3.ZERO, null, 0.01)
	box(Vector3(3.9, 0.12, 0.74), Vector3(0, SHELF - 0.06, -0.26), Diorama.surface("wood_bench", 0.6, Color("#8A5A3A")), Vector3.ZERO, null, 0.04)
	for i in 9:
		cyl(0.016, 0.42, Vector3(-0.64 + i * 0.16, 0.30, 0.02), "dark_steel")
	box(Vector3(1.5, 0.04, 0.05), Vector3(0, 0.51, 0.02), "brass", Vector3.ZERO, null, 0.01)
	var coal := _coal()
	for i in 22:
		var lump := 0.13 + fmod(i * 0.037, 0.06)
		box(Vector3(lump, lump * 0.8, lump * 0.9), Vector3(-0.60 + fmod(i * 0.37, 1.2), 0.22 + fmod(i * 0.53, 0.20), -0.16 - fmod(i * 0.31, 0.22)), coal, Vector3(i * 47.0, i * 83.0, i * 29.0), null, lump * 0.28)
	_fire = lamp(Vector3(0, 0.55, 0.10), "#FF8A3C", 0.0, 4.0)
	animate(func(t: float) -> void:
		coal.emission_energy_multiplier = EMBER + sin(t * 3.1) * 0.35 + sin(t * 7.7) * 0.2
		if _is_1900:
			_fire.light_energy = 2.0 + sin(t * 3.1) * 0.22 + sin(t * 7.7) * 0.14)


## Black lumps with the fire showing through the cracks.
static func _coal() -> StandardMaterial3D:
	var noise := FastNoiseLite.new()
	noise.noise_type = FastNoiseLite.TYPE_CELLULAR
	noise.frequency = 0.03
	var heat := Gradient.new()
	heat.offsets = PackedFloat32Array([0.0, 0.50, 0.74, 1.0])
	heat.colors = PackedColorArray([Color.BLACK, Color("#1C0400"), Color("#C2330A"), Color("#FFA040")])
	var cracks := NoiseTexture2D.new()
	cracks.seamless = true
	cracks.noise = noise
	cracks.color_ramp = heat
	var out := StandardMaterial3D.new()
	out.albedo_color = Color("#120D0A")
	out.roughness = 0.95
	out.emission_enabled = true
	out.emission_texture = cracks
	out.uv1_triplanar = true
	out.uv1_scale = Vector3.ONE * 3.4
	return out


## From left to right: the correspondence, the clock with the date, a candlestick and somebody's portrait.
func _build_shelf() -> void:
	var y := SHELF
	box(Vector3(0.98, 0.50, 0.26), Vector3(0, y + 0.25, -0.22), Diorama.surface("wood_bench", 0.9, Color("#5E3B26")), Vector3.ZERO, null, 0.03)
	box(Vector3(1.12, 0.07, 0.34), Vector3(0, y + 0.035, -0.22), "brass", Vector3.ZERO, null, 0.02)
	for i in 4:
		var x := -0.33 + i * 0.22
		box(Vector3(DIGIT.x + 0.03, DIGIT.y + 0.03, 0.02), Vector3(x, y + 0.27, -0.085), "graphite", Vector3.ZERO, null, 0.012)
		_digits.append(words("1999"[i], Vector3(x, y + 0.27, -0.070), 0.21, UI.PAPER, "mono"))
		box(Vector3(DIGIT.x + 0.03, 0.006, 0.006), Vector3(x, y + 0.27, -0.068), "graphite", Vector3.ZERO, null, 0.001)
	cyl(0.29, 0.16, Vector3(0, y + 0.76, -0.22), "brass", Vector3(90, 0, 0))
	var face := StandardMaterial3D.new()
	face.albedo_color = UI.PAPER
	face.roughness = 0.5
	cyl(0.25, 0.01, Vector3(0, y + 0.76, -0.135), face, Vector3(90, 0, 0))
	for i in 12:
		var arm := group(Vector3(0, y + 0.76, -0.126), Vector3(0, 0, i * 30.0))
		box(Vector3(0.012, 0.045, 0.004), Vector3(0, 0.205, 0), "graphite", Vector3.ZERO, arm, 0.002)
	for numeral: Array in [["XII", Vector2(0, 1)], ["III", Vector2(1, 0)], ["VI", Vector2(0, -1)], ["IX", Vector2(-1, 0)]]:
		words(numeral[0], Vector3(numeral[1].x * 0.150, y + 0.76 + numeral[1].y * 0.150, -0.127), 0.062, UI.INK, "heavy")
	for hand: Array in [[0.0, 0.18, 0.012], [2.0, 0.13, 0.018]]:
		var arm := group(Vector3(0, y + 0.76, -0.120), Vector3(0, 0, hand[0]))
		box(Vector3(hand[2], hand[1], 0.004), Vector3(0, hand[1] * 0.45, 0), "graphite", Vector3.ZERO, arm, 0.002)
	_build_cards(y)
	_build_portrait(y)
	for x: float in [0.78, -1.78]:
		_candle(Vector3(x, y, -0.18))


func _build_cards(y: float) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 1900
	for i in 9:
		var at := Vector3(-0.72 - i * 0.115, y + 0.15, -0.12 - (i % 3) * 0.07)
		var card := group(at, Vector3(-9 - rng.randf() * 7.0, rng.randf_range(-16, 16), rng.randf_range(-4, 4)))
		box(Vector3(0.36, 0.27, 0.010), Vector3.ZERO, "paper", Vector3.ZERO, card, 0.004)
		if i % 3 == 0:
			words("I remain,\nyours faithfully", Vector3(0, 0.01, 0.008), 0.040, Color("#3A2A1C"), "italic", Vector3.ZERO, card)
	for i in 14:
		box(Vector3(0.36, 0.010, 0.27), Vector3(1.62 + rng.randf_range(-0.02, 0.02), y + 0.006 + i * 0.011, -0.16), "paper" if i % 4 != 0 else "yellowed", Vector3(0, rng.randf_range(-9, 9), 0), null, 0.003)


## The Mainframe, sitting for its picture. It has asked for the moustache.
func _build_portrait(y: float) -> void:
	var frame := group(Vector3(1.22, y + 0.36, -0.30), Vector3(-7, -6, 0))
	box(Vector3(0.62, 0.72, 0.05), Vector3.ZERO, "brass", Vector3.ZERO, frame, 0.03)
	box(Vector3(0.50, 0.60, 0.02), Vector3(0, 0, 0.024), "sepia", Vector3.ZERO, frame, 0.01)
	box(Vector3(0.32, 0.27, 0.02), Vector3(0, 0.05, 0.040), "putty", Vector3.ZERO, frame, 0.03)
	box(Vector3(0.25, 0.19, 0.01), Vector3(0, 0.06, 0.052), "black_glass", Vector3.ZERO, frame, 0.03)
	box(Vector3(0.18, 0.12, 0.02), Vector3(0, -0.17, 0.040), "putty_dark", Vector3.ZERO, frame, 0.02)
	for side: float in [-1.0, 1.0]:
		box(Vector3(0.026, 0.05, 0.004), Vector3(side * 0.05, 0.09, 0.060), "paper", Vector3.ZERO, frame, 0.004)
		box(Vector3(0.085, 0.026, 0.006), Vector3(side * 0.042, 0.022, 0.062), "yellowed", Vector3(0, 0, side * -18), frame, 0.010)


func _candle(at: Vector3) -> void:
	cyl(0.10, 0.03, at + Vector3(0, 0.015, 0), "brass")
	cyl(0.022, 0.22, at + Vector3(0, 0.13, 0), "brass")
	cyl(0.055, 0.03, at + Vector3(0, 0.25, 0), "brass")
	cyl(0.030, 0.26, at + Vector3(0, 0.39, 0), "bone")
	_flame(at + Vector3(0, 0.565, 0), 0.030, 0.35, 2.2)


func _build_gas() -> void:
	for side: float in [-1.0, 1.0]:
		var at := Vector3(side * 2.05, 2.95, -0.30)
		box(Vector3(0.16, 0.30, 0.04), at + Vector3(0, -0.30, -0.27), "brass", Vector3.ZERO, null, 0.03)
		cable([at + Vector3(0, -0.34, -0.26), at + Vector3(0, -0.40, -0.10), at + Vector3(0, -0.26, 0), at + Vector3(0, -0.12, 0)], 0.018, "brass")
		cyl(0.11, 0.05, at + Vector3(0, -0.12, 0), "brass")
		_flame(at + Vector3(0, 0.04, 0), 0.13, 1.5, 5.5)


## A light that is out until the century turns.
func _flame(at: Vector3, radius: float, energy: float, reach: float) -> void:
	var glass := StandardMaterial3D.new()
	glass.albedo_color = Color("#E9D8B4")
	glass.emission_enabled = true
	glass.emission = Color(WARM)
	glass.emission_energy_multiplier = 0.0
	ball(radius, at, glass, null, 1.5)
	var light := lamp(at + Vector3(0, 0.02, 0.10), WARM, 0.0, reach)
	light.set_meta("full", energy)
	_gas.append(light)
	_mantles.append(glass)


# --- The century turns ------------------------------------------------------------------------------

func turn_to(index: int) -> void:
	match index:
		0:
			if is_inside_tree() and not Settings.val("reduce_motion"):
				var tween := create_tween()
				tween.tween_interval(Settings.time(FLIP_AT))
				tween.tween_callback(roll_over)
			else:
				roll_over()
		1: _glide(ROOM, 4.5, SHIFT)
		2: _glide(CARDS, 5.0, 0.72)
		3: _glide(HEARTH, 5.0, SHIFT * 0.86)
		4: _glide(ROOM, 6.0, SHIFT)


## Ninety-nine becomes nothing at all, and the gas comes on.
func roll_over() -> void:
	if _is_1900:
		return
	_is_1900 = true
	for i in _digits.size():
		_digits[i].text = "1900"[i]
	Audio.play("voltage", 0.6)
	if Game.main != null and is_inside_tree():
		Game.main.glitch(0.7, 0.45)
	var share := func(t: float) -> void: _set_gaslight(t)
	if not is_inside_tree() or Settings.val("reduce_motion"):
		share.call(1.0)
	else:
		create_tween().tween_method(share, 0.0, 1.0, Settings.time(2.4))


func _set_gaslight(t: float) -> void:
	key_light.light_color = Color(COLD).lerp(Color("#FFD9A8"), t)
	key_light.light_energy = lerpf(0.55, 0.42, t)
	environment.ambient_light_energy = lerpf(0.10, 0.36, t)
	environment.adjustment_saturation = lerpf(1.0, 0.62, t)
	environment.adjustment_contrast = lerpf(1.0, 1.06, t)
	for i in _gas.size():
		# One after another, as somebody goes round with a taper.
		var lit := clampf(t * 2.2 - i * 0.28, 0.0, 1.0)
		_gas[i].light_energy = lit * float(_gas[i].get_meta("full"))
		_mantles[i].emission_energy_multiplier = lit * 2.4
	_fire.light_energy = t * 2.0


func _glide(shot: Array, seconds: float, shift: float) -> void:
	roll_over()
	if _moving != null:
		_moving.kill()
	var from := _shot
	var from_shift := camera.h_offset
	_shot = shot
	if not is_inside_tree() or Settings.val("reduce_motion"):
		_look(shot[0], shot[1], shift)
		return
	_moving = create_tween()
	_moving.tween_method(func(t: float) -> void:
		_look((from[0] as Vector3).lerp(shot[0], t), (from[1] as Vector3).lerp(shot[1], t), lerpf(from_shift, shift, t)), 0.0, 1.0, Settings.time(seconds)).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)


func _look(eye: Vector3, aim: Vector3, shift: float) -> void:
	_eye = eye
	_aim = aim
	camera.h_offset = shift
	camera.look_at_from_position(eye, aim)


func answer() -> void:
	pass


func close() -> void:
	_glide(ROOM, 3.0, 0.0)
