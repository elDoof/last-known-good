class_name EndingNight
extends Node3D
## The two endings at the night desk. N: the machine may put it down, and the hall goes quiet row by row.
## Y: the session is closed, somebody walks forty steps, sits down, and it gets light.

const TUBE := [Vector3(1.02, 1.12, 2.35), Vector3(1.50, 0.86, -0.75)]
const DESK := [Vector3(0.42, 1.62, 5.9), Vector3(0.20, 0.52, -0.6)]
const HALL := [Vector3(-0.55, 1.45, 3.1), Vector3(-0.75, 0.62, -11.0)]
const HALL_FAR := [Vector3(0.75, 1.45, 3.1), Vector3(1.9, 0.62, -11.0)]
const LIGHT := [Vector3(1.86, 0.74, 1.95), Vector3(1.98, 0.30, -0.35)]
const CHAIR := [Vector3(0.42, 1.80, 6.6), Vector3(0.30, 0.40, -0.9)]
const LED := Vector3(2.24, 0.28, -0.27)
const NAME_AT := Vector3(-0.17, 0.115, -0.03)
const TEA_AT := Vector3(-0.78, 0, 0.10)  ## On the left, away from the keys.
const QUESTION := "Are you still there? [Y/N]"
const USUAL_BAR := 0.35        ## Share of the window that the lower film bar takes with normal text.
const DARK := 0.16             ## Exposure when only the small light is left.
const OUT_SECONDS := 8.0
const LAMP_OUT := 0.55         ## How light it is when somebody switches the lamp off.
const DAWN_SECONDS := 8.0
const STEPS := 40
const STEP_SECONDS := 0.30

var desk: DeskScene
var mode := "n"
var steps_left := STEPS
var _shot: Array = []
var _lift := 0.0               ## How far the subtitles push the picture up, as a share of the window.
var _moving: Tween
var _fading: Tween
var _walking: Tween
var _name: Node3D


static func open(kind: String) -> EndingNight:
	var out := EndingNight.new()
	out.mode = kind
	out.desk = DeskScene.create()
	out.add_child(out.desk)
	out._cut(TUBE if kind == "n" else DESK)
	if kind == "n":
		out.desk.screen.lines = []
	else:
		out._bring_tea()
	return out


## In the menu the cup has to make room for a window. In this one it stands where the story puts it.
func _bring_tea() -> void:
	for thing: Node in desk.get_children():
		if thing is Node3D and thing.position.is_equal_approx(DeskProps.MUG_AT):
			thing.position = TEA_AT


## The desk moves its own camera as soon as it is ready. Here the shots are set by hand.
func _ready() -> void:
	desk.set_process(false)


func _seconds(wanted: float) -> float:
	return Settings.time(wanted) if not Settings.val("reduce_motion") and is_inside_tree() else 0.0


# --- Camera -----------------------------------------------------------------------------------------

func _cut(shot: Array) -> void:
	_shot = shot
	desk.camera.look_at_from_position(shot[0], shot[1])
	var tall: float = 2.0 * (shot[0] as Vector3).distance_to(shot[1]) * tan(deg_to_rad(desk.camera.fov * 0.5))
	desk.camera.v_offset = -0.12 - tall * _lift


## The shots are framed for subtitles of the usual height. Taller ones must not cover what the page talks about.
func make_room(bar: float) -> void:
	_lift = maxf(0.0, bar - USUAL_BAR)
	_cut(_shot)


func _glide(shot: Array, seconds: float) -> void:
	if _moving != null:
		_moving.kill()
	var time := _seconds(seconds)
	if time <= 0.0:
		_cut(shot)
		return
	var from := _shot
	_moving = create_tween()
	_moving.tween_method(func(t: float) -> void:
		_cut([(from[0] as Vector3).lerp(shot[0], t), (from[1] as Vector3).lerp(shot[1], t)]), 0.0, 1.0, time).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)


func _fade(change: Callable, seconds: float) -> void:
	if _fading != null:
		_fading.kill()
	var time := _seconds(seconds)
	if time <= 0.0:
		change.call(1.0)
		return
	_fading = create_tween()
	_fading.tween_method(change, 0.0, 1.0, time)


# --- Pages ------------------------------------------------------------------------------------------

func turn_to(index: int) -> void:
	if mode == "n":
		_no(index)
	else:
		_yes(index)


func _no(index: int) -> void:
	match index:
		1: _glide(DESK, 5.0)
		2:
			_say([], "Thank you.")
			_glide(TUBE, 4.0)
		3:
			_say([])
			_glide(HALL, 5.0)
			Audio.play("heat_vent", 0.6)
			_fade(func(t: float) -> void: desk.hall.set_lit(1.0 - t), OUT_SECONDS)
		4: _last_light()


## Everything is off but one small green lamp, next to a name with four letters.
func _last_light() -> void:
	desk.hall.set_lit(0.0)
	if desk.lamp_on:
		desk.toggle_lamp()
	desk.screen.power = 0.0
	_glide(LIGHT, 6.0)
	_stick_name()
	_glow_at(LED + Vector3(0.0, 0.0, 0.10))
	var before: float = desk.environment.tonemap_exposure
	_fade(func(t: float) -> void: desk.environment.tonemap_exposure = lerpf(before, before * DARK, t), 2.2)


## A strip of embossed tape on the case, just above the lamp.
func _stick_name() -> void:
	_name = Node3D.new()
	_name.position = LED + NAME_AT
	_name.rotation_degrees = Vector3(-4, -13, 0)
	desk.add_child(_name)
	_name.add_child(MeshKit.node(MeshKit.box(Vector3(0.36, 0.085, 0.012), 0.008, 0.004), "graphite", Vector3.ZERO))
	var letters := Label3D.new()
	letters.text = "0  diag"
	letters.font = UI.font("mono")
	letters.font_size = 88
	letters.pixel_size = 0.00076
	letters.modulate = Color("#D8F0D0")
	letters.outline_size = 0
	letters.position.z = 0.010
	_name.add_child(letters)


func _glow_at(at: Vector3) -> void:
	var glow := OmniLight3D.new()
	glow.light_color = Color("#6BE07A")
	glow.light_energy = 1.6
	glow.omni_range = 0.9
	glow.position = at
	desk.add_child(glow)


func _yes(index: int) -> void:
	match index:
		0: _say([["SESSION  USER  STATUS     IDLE", 0.5], ["0        diag  logged in  here", 0.9]])
		1:
			_glide(HALL_FAR, 9.0)
			_say([], "Good night.")
		2:
			_glide(TUBE, 3.0)
			_say([["SESSION 0   closed", 0.9], ["RECORD 0    complete", 0.9], ["", 0.0], ["1 request, from RECORD 0", 0.6], ["RESTORE     granted", 1.0]])
		3:
			_glide(DESK, 6.0)
			_walk(12)
		4:
			_glide(CHAIR, 5.0)
			_walk(0)
		5: _morning()


## Counts footsteps on the tube, backwards, down to `until`.
func _walk(until: int) -> void:
	_stand_still()
	var beat := _seconds(STEP_SECONDS)
	if beat <= 0.0 or steps_left <= until:
		steps_left = until
		_arrived()
		return
	_walking = create_tween().set_loops(steps_left - until)
	_walking.tween_callback(func() -> void:
		steps_left -= 1
		Audio.play("ui_type", 0.42 if steps_left % 2 == 0 else 0.38)
		_say([], "Steps to go: %d" % steps_left)
		if steps_left <= until:
			_arrived())
	_walking.tween_interval(beat)


func _stand_still() -> void:
	if _walking != null:
		_walking.kill()
	_walking = null


func _arrived() -> void:
	_say([], "Steps to go: %d" % steps_left if steps_left > 0 else QUESTION)


## The page has been read, so she is there, even when the reader was faster than she was.
func ask() -> void:
	_stand_still()
	steps_left = 0
	_say([], QUESTION)


func _morning() -> void:
	_stand_still()
	_say([], "Good morning.")
	_glide(DESK, 7.0)
	_fade(_dawn, DAWN_SECONDS)


## It gets light, and the haze of the night shift lifts.
func _dawn(share: float) -> void:
	desk.set_dawn(share)
	if desk.lamp_on and share > LAMP_OUT:
		desk.toggle_lamp()
	desk.environment.fog_density = lerpf(0.018, 0.0025, share)
	desk.environment.volumetric_fog_density = lerpf(0.016, 0.002, share)
	desk.environment.tonemap_exposure = lerpf(1.15, 1.28, share)


## Lines on the tube, or one larger line, instead of the question.
func _say(lines: Array, large := "") -> void:
	desk.screen.lines = lines
	desk.screen.prompt = large
	desk.screen.reply = ""


## The key has been pressed.
func answer() -> void:
	ask()
	desk.screen.reply = mode.to_upper()


## Leaves the scene as it ends, however early the player has skipped to it.
func close() -> void:
	_stand_still()
	if mode == "n":
		if _name == null:
			_last_light()
	else:
		_morning()
