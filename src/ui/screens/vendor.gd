class_name Vendor
extends Node3D
## The Vendor: a till that used to work in a garden centre. A face, a cash drawer, a receipt printer, a plastic
## plant and two gardening gloves. Moves by itself; `say`, `cash`, `refuse` and `look_at_x` make it react.

## Degrees per arm: shoulder x, shoulder z, elbow x, elbow z. Negative x reaches forward, positive z outward.
const POSES := {
	"rest": [[-8.0, 9.0, -48.0, -30.0], [-8.0, 9.0, -48.0, -30.0]],
	"point": [[-8.0, 9.0, -48.0, -30.0], [-24.0, 62.0, -22.0, 34.0]],
	"shrug": [[-16.0, 24.0, -52.0, 74.0], [-16.0, 24.0, -52.0, 74.0]],
	"wave": [[-8.0, 9.0, -48.0, -30.0], [-10.0, 46.0, -6.0, 104.0]],
	"take": [[-40.0, 4.0, -34.0, -42.0], [-40.0, 4.0, -34.0, -42.0]],
}
const CALM := 0.0
const CROSS := 1.0
const HURT := 2.0
const PLEASED := 3.0
const DRAWER_OUT := 0.5
const GLOVE := "card_stock"

var slot: Node3D    ## The receipt comes out here.
var drawer: Node3D
var _head: Node3D
var _face: MeshInstance3D
var _arms: Array[Dictionary] = []
var _pose := "rest"
var _pose_left := 0.0
var _mood_left := 0.0
var _talking := 0.0
var _shaking := 0.0
var _look := Vector2.ZERO
var _look_goal := Vector2.ZERO
var _time := 0.0
var _blink_in := 2.0


static func create(d: Diorama, at: Vector3, region: String) -> Vendor:
	var out := Vendor.new()
	out.position = at
	d.add_child(out)
	out._build_body(d)
	out._build_head(d)
	for side: float in [-1.0, 1.0]:
		out._build_arm(d, side)
	out._dress(d, region)
	return out


# --- Building ---------------------------------------------------------------------------------------

func _build_body(d: Diorama) -> void:
	d.box(Vector3(1.86, 0.4, 1.2), Vector3(0, 0.23, 0), "putty_dark", Vector3.ZERO, self, 0.05)
	for x: float in [-0.74, 0.74]:
		d.cyl(0.08, 0.05, Vector3(x, 0.02, 0.46), "rubber", Vector3.ZERO, self)
	drawer = d.group(Vector3(0, 0.23, 0), Vector3.ZERO, self)
	d.box(Vector3(1.66, 0.3, 0.07), Vector3(0, 0, 0.6), "yellowed", Vector3.ZERO, drawer, 0.03)
	d.box(Vector3(0.62, 0.07, 0.05), Vector3(0, 0.03, 0.65), "graphite", Vector3.ZERO, drawer, 0.02)
	d.cyl(0.045, 0.05, Vector3(0.66, 0.02, 0.64), "brass", Vector3(90, 0, 0), drawer)
	d.box(Vector3(1.52, 0.04, 0.96), Vector3(0, -0.11, 0.1), "graphite", Vector3.ZERO, drawer, 0.01)
	for i in 5:
		d.box(Vector3(0.03, 0.18, 0.96), Vector3(-0.74 + i * 0.37, -0.04, 0.1), "graphite", Vector3.ZERO, drawer, 0.01)
	for i in 16:
		var nut := d.cyl(0.055, 0.035, Vector3(-0.6 + (i % 4) * 0.37 + (i * 7 % 5) * 0.03, -0.06 + (i / 8) * 0.03, 0.26 + (i * 11 % 6) * 0.045), ["steel", "brass", "copper"][i % 3], Vector3(i * 23 % 40, 0, i * 17 % 30), drawer)
		(nut.mesh as CylinderMesh).radial_segments = 6
	d.box(Vector3(1.72, 0.5, 1.02), Vector3(0, 0.66, -0.06), "yellowed", Vector3.ZERO, self, 0.08)
	d.box(Vector3(0.52, 0.17, 0.02), Vector3(-0.5, 0.56, 0.455), "oxblood", Vector3.ZERO, self, 0.008)
	d.words("TILL 4", Vector3(-0.5, 0.56, 0.468), 0.13, UI.PAPER, "heavy", Vector3.ZERO, self)
	var keys := d.group(Vector3(0, 0.94, 0.2), Vector3(33, 0, 0), self)
	d.box(Vector3(1.6, 0.1, 0.7), Vector3.ZERO, "putty", Vector3.ZERO, keys, 0.04)
	for row in 4:
		for col in 9:
			var colour: String = "teal" if col == 0 else ("oxblood" if col == 8 and row < 2 else ("pcb_green" if col == 8 else ("keycap_dark" if col == 7 else "keycap")))
			d.box(Vector3(0.13, 0.07, 0.12), Vector3(-0.66 + col * 0.165, 0.07, -0.24 + row * 0.155), colour, Vector3.ZERO, keys, 0.025)


func _build_head(d: Diorama) -> void:
	_head = d.group(Vector3(0, 1.2, -0.24), Vector3.ZERO, self)
	d.box(Vector3(0.8, 0.26, 0.32), Vector3(0, -0.05, 0), "graphite", Vector3.ZERO, _head, 0.03)
	d.box(Vector3(1.72, 0.9, 0.58), Vector3(0, 0.48, 0), "yellowed", Vector3.ZERO, _head, 0.09)
	# Four bars around the screen, so the face can be taller than the window it looks out of.
	d.box(Vector3(1.4, 0.62, 0.02), Vector3(0, 0.49, 0.282), "black_glass", Vector3.ZERO, _head, 0.004)
	_face = d.screen(Vector2(1.26, 0.78), Vector3(0, 0.49, 0.297), "amber", "face", Vector3.ZERO, _head)
	for side: float in [-1.0, 1.0]:
		d.box(Vector3(1.52, 0.14, 0.08), Vector3(0, 0.49 + side * 0.36, 0.3), "graphite", Vector3.ZERO, _head, 0.03)
		d.box(Vector3(0.11, 0.8, 0.08), Vector3(side * 0.705, 0.49, 0.3), "graphite", Vector3.ZERO, _head, 0.03)
	d.box(Vector3(1.76, 0.07, 0.26), Vector3(0, 0.93, 0.26), "putty_dark", Vector3(7, 0, 0), _head, 0.03)
	# The printer sits to one side, to leave room for the plant.
	d.box(Vector3(1.32, 0.18, 0.44), Vector3(0.17, 1.0, -0.02), "putty_dark", Vector3.ZERO, _head, 0.04)
	d.box(Vector3(1.24, 0.02, 0.12), Vector3(0.17, 1.09, 0.02), "black_glass", Vector3.ZERO, _head, 0.006)
	d.box(Vector3(1.24, 0.05, 0.02), Vector3(0.17, 1.11, 0.09), "steel", Vector3.ZERO, _head, 0.004)
	slot = d.group(Vector3(0.17, 1.1, 0.06), Vector3.ZERO, _head)
	_build_plant(d, d.group(Vector3(-0.68, 0.93, 0.0), Vector3.ZERO, _head))
	d.lamp(Vector3(0, 0.5, 0.75), "#FFB347", 0.35, 1.5, _head).light_specular = 0.0


## Plastic. It waters it anyway.
func _build_plant(d: Diorama, pot: Node3D) -> void:
	d.cyl(0.085, 0.17, Vector3(0, 0.085, 0), "copper", Vector3.ZERO, pot, 0.12)
	d.cyl(0.13, 0.04, Vector3(0, 0.17, 0), "copper", Vector3.ZERO, pot)
	d.cyl(0.11, 0.02, Vector3(0, 0.185, 0), "rubber", Vector3.ZERO, pot)
	for i in 5:
		var a := TAU * i / 5.0 + 0.4
		var leaf := d.ball(0.1, Vector3(cos(a) * 0.08, 0.29 + (i % 2) * 0.08, sin(a) * 0.05), "pcb_green", pot, 1.0)
		leaf.scale = Vector3(0.42, 1.15, 0.22)
		leaf.rotation = Vector3(sin(a) * 0.5, -a, -cos(a) * 0.75)
	d.cyl(0.012, 0.2, Vector3(0, 0.28, 0), "pcb_green", Vector3.ZERO, pot)


func _build_arm(d: Diorama, side: float) -> void:
	var shoulder := d.group(Vector3(0.95 * side, 0.9, 0.12), Vector3.ZERO, self)
	d.ball(0.11, Vector3.ZERO, "graphite", shoulder)
	d.cyl(0.055, 0.42, Vector3(0, -0.23, 0), "steel", Vector3.ZERO, shoulder)
	var elbow := d.group(Vector3(0, -0.46, 0), Vector3.ZERO, shoulder)
	d.ball(0.085, Vector3.ZERO, "graphite", elbow)
	d.cyl(0.05, 0.34, Vector3(0, -0.19, 0), "steel", Vector3.ZERO, elbow)
	var hand := d.group(Vector3(0, -0.36, 0), Vector3.ZERO, elbow)
	d.cyl(0.095, 0.13, Vector3(0, -0.02, 0), "pcb_green", Vector3.ZERO, hand, 0.115)
	d.box(Vector3(0.23, 0.22, 0.11), Vector3(0, -0.17, 0), GLOVE, Vector3.ZERO, hand, 0.05)
	for finger in 4:
		d.box(Vector3(0.052, 0.16, 0.065), Vector3(-0.087 + finger * 0.058, -0.33 + absf(finger - 1.5) * 0.015, 0), GLOVE, Vector3.ZERO, hand, 0.025)
	d.box(Vector3(0.06, 0.15, 0.065), Vector3(-0.14 * side, -0.18, 0.02), GLOVE, Vector3(0, 0, -38 * side), hand, 0.028)
	_arms.append({"shoulder": shoulder, "elbow": elbow, "hand": hand, "side": side, "now": POSES.rest[0].duplicate()})


## Every region gets the same till, dressed for the weather.
func _dress(d: Diorama, region: String) -> void:
	match region:
		"motherboard":
			for side: float in [-1.0, 1.0]:
				d.box(Vector3(0.2, 0.17, 0.05), Vector3(side * 0.12, 0.03, 0.31), "pcb_navy", Vector3(0, 0, side * 12), _head, 0.05)
			d.box(Vector3(0.08, 0.09, 0.07), Vector3(0, 0.03, 0.32), "pcb_navy", Vector3.ZERO, _head, 0.02)
		"junkyard":
			d.cyl(0.34, 0.025, Vector3(-0.68, 1.37, 0), "sepia", Vector3(4, 0, 10), _head)
			d.cyl(0.19, 0.16, Vector3(-0.665, 1.45, 0), "sepia", Vector3(4, 0, 10), _head, 0.16)
			d.cyl(0.195, 0.045, Vector3(-0.673, 1.395, 0), "oxblood", Vector3(4, 0, 10), _head)
		"cooling":
			# Knitted, wound around the chin, with one end across the keys.
			for i in 9:
				var x := -0.84 + i * 0.21
				d.box(Vector3(0.23, 0.2, 0.72), Vector3(x, 0.03 + sin(i * 1.1) * 0.014, 0.02), "oxblood" if i % 2 == 0 else "bone", Vector3(0, 0, sin(i * 2.0) * 3.0), _head, 0.07)
			for i in 4:
				d.box(Vector3(0.26, 0.17, 0.08), Vector3(0.5 + i * 0.012, -0.08 - i * 0.092, 0.46 + i * 0.125), "bone" if i % 2 == 0 else "oxblood", Vector3(-54, 0, 4), _head, 0.035)
			for i in 5:
				d.cyl(0.013, 0.09, Vector3(0.44 + i * 0.05, -0.43, 0.925), "bone", Vector3(-40, 0, 4), _head)
		"blackmarket":
			for side: float in [-1.0, 1.0]:
				d.box(Vector3(0.26, 0.09, 0.05), Vector3(side * 0.12, 0.35, 0.35), "rubber", Vector3(0, 0, side * -14), _head, 0.04)
				d.box(Vector3(0.12, 0.05, 0.04), Vector3(side * 0.28, 0.345, 0.35), "rubber", Vector3(0, 0, side * 26), _head, 0.02)
		"deadinternet":
			var rosette := d.group(Vector3(0.66, 0.12, 0.33), Vector3.ZERO, _head)
			for i in 12:
				d.box(Vector3(0.09, 0.2, 0.02), Vector3(0, 0.11, 0).rotated(Vector3.BACK, TAU * i / 12.0), "lavender" if i % 2 else "bone", Vector3(0, 0, 30 * i), rosette, 0.008)
			d.cyl(0.1, 0.05, Vector3(0, 0, 0.02), "brass", Vector3(90, 0, 0), rosette)
			for side: float in [-1.0, 1.0]:
				d.box(Vector3(0.09, 0.36, 0.015), Vector3(side * 0.06, -0.26, -0.01), "lavender", Vector3(0, 0, side * 9), rosette, 0.004)
		"mainframe":
			d.box(Vector3(0.44, 0.13, 0.03), Vector3(0.52, 0.03, 0.31), "paper", Vector3.ZERO, _head, 0.012)
			d.words("VISITOR", Vector3(0.52, 0.03, 0.327), 0.09, UI.INK, "heavy", Vector3.ZERO, _head)


# --- Reactions --------------------------------------------------------------------------------------

func mood(value: float, seconds := 1.4) -> void:
	_face.set_instance_shader_parameter("mood", value)
	_mood_left = seconds


func pose(name: String, seconds := 1.1) -> void:
	_pose = name
	_pose_left = seconds


## Nods along for as long as the receipt is printing.
func say(seconds: float) -> void:
	_talking = seconds


## Turns the head and eyes: -1 is far left, 1 far right. `y` is positive downwards.
func look_at_x(x: float, y := 0.0) -> void:
	_look_goal = Vector2(clampf(x, -1.0, 1.0), clampf(y, -1.0, 1.0))


## Money in: hands to the drawer, drawer out, drawer shut.
func cash() -> void:
	mood(PLEASED, 1.6)
	pose("take", 0.55)
	if Settings.val("reduce_motion"):
		return
	var tween := create_tween()
	tween.tween_property(drawer, "position:z", DRAWER_OUT, Settings.time(0.12)).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tween.tween_interval(Settings.time(0.5))
	tween.tween_property(drawer, "position:z", 0.0, Settings.time(0.1)).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tween.tween_callback(func() -> void: Audio.play("install", 0.8, -8.0))


func refuse() -> void:
	mood(CROSS, 1.2)
	pose("shrug", 1.2)
	_shaking = 0.6


# --- Every frame ------------------------------------------------------------------------------------

func _process(delta: float) -> void:
	var calm := 0.3 if Settings.val("reduce_motion") else 1.0
	_time += delta
	_talking = maxf(0.0, _talking - delta)
	_shaking = maxf(0.0, _shaking - delta)
	_mood_left -= delta
	if _mood_left < 0.0 and _mood_left > -1.0:
		_mood_left = -2.0
		_face.set_instance_shader_parameter("mood", CALM)
	_pose_left -= delta
	_blink(delta)
	_look = _look.lerp(_look_goal, 1.0 - exp(-7.0 * delta))
	_face.set_instance_shader_parameter("look", _look * Vector2(1.6, 0.9))
	var nod := sin(_time * 21.0) * 0.03 * calm if _talking > 0.0 else 0.0
	var no := sin(_time * 26.0) * 0.12 * calm * clampf(_shaking * 3.0, 0.0, 1.0)
	_head.rotation = Vector3(nod + _look.y * 0.05 + sin(_time * 1.3) * 0.012 * calm, _look.x * 0.2 + no, sin(_time * 0.8) * 0.012 * calm)
	_head.position.y = 1.2 + sin(_time * 1.3) * 0.008 * calm
	_move_arms(delta, calm)


func _blink(delta: float) -> void:
	_blink_in -= delta
	if _blink_in < 0.0:
		_face.set_instance_shader_parameter("blink", 1.0)
		if _blink_in < -0.1:
			_face.set_instance_shader_parameter("blink", 0.0)
			_blink_in = randf_range(2.0, 5.5)


func _move_arms(delta: float, calm: float) -> void:
	var goal: Array = POSES[_pose if _pose_left > 0.0 else "rest"]
	var ease_in := 1.0 - exp(-13.0 * delta)
	for i in _arms.size():
		var arm := _arms[i]
		for joint in 4:
			arm.now[joint] = lerpf(arm.now[joint], goal[i][joint], ease_in)
		var sway := sin(_time * 1.3 + i) * 1.6 * calm
		var waving := sin(_time * 13.0) * 16.0 * calm if _pose == "wave" and _pose_left > 0.0 and i == 1 else 0.0
		(arm.shoulder as Node3D).rotation_degrees = Vector3(arm.now[0], 0, (arm.now[1] + sway) * arm.side)
		(arm.elbow as Node3D).rotation_degrees = Vector3(arm.now[2], 0, (arm.now[3] + waving) * arm.side)
	# It drums its fingers when nobody is buying.
	var drum := maxf(0.0, sin(_time * 0.7)) * absf(sin(_time * 9.0)) * 9.0 * calm
	(_arms[0].hand as Node3D).rotation_degrees.x = -drum
