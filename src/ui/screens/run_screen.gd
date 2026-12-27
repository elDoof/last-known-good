class_name RunScreen
extends Screen
## Base for the screens between fights: a place behind the interface, run effects that survive a reload,
## and keyboard or controller focus that only appears once somebody uses it.

const TOP := 80.0
const FLY_SECONDS := 0.34

var run: RunState
var ops: OpsFlow
var stage: Node3D


func enter(_data: Dictionary) -> void:
	run = Game.run
	ops = OpsFlow.new()
	ops.run = run
	add_child(ops)
	_open()
	_queue_layout()
	resized.connect(_queue_layout)
	Settings.changed.connect(func(key: String) -> void:
		if key == "text_scale":
			_queue_layout())


## Screens build themselves here.
func _open() -> void:
	pass


## For sizes that depend on how much room the words leave. Called once every text has been wrapped: after the
## screen has opened, and again when the window or the text size changes.
func _settle_layout() -> void:
	pass


func _queue_layout() -> void:
	if not get_tree().process_frame.is_connected(_settle_layout):
		get_tree().process_frame.connect(_settle_layout, CONNECT_ONE_SHOT)


func leave() -> void:
	if is_instance_valid(stage):
		stage.queue_free()


## Puts a 3D place behind the interface.
func set_stage(place: Node3D) -> void:
	stage = place
	Game.main.world.add_child(place)


# --- Focus ------------------------------------------------------------------------------------------

func grab_first_focus() -> void:
	if Controls.uses_keys or Controls.pad_connected():
		super()


## Where the focus goes in a window that has just been opened. With a mouse in hand nothing is focused when
## `control` is null, so the first card does not jump up with its tooltip.
static func focus_in_window(control: Control) -> void:
	var land := func() -> void:
		if control != null and control.is_inside_tree():
			control.grab_focus()
		elif control == null and not Controls.uses_keys and not Controls.pad_connected():
			Game.main.get_viewport().gui_release_focus()
	land.call_deferred()


# --- Feedback ---------------------------------------------------------------------------------------

## Where something lives on the run bar: "scrap", "deck", "disks", "hardware" or "hp".
static func bar_point(kind: String) -> Vector2:
	var bar: Control = Game.main.run_bar
	var target: Control = bar.get("_" + kind) if bar != null else null
	if target == null:
		return Vector2(400, 32)
	if kind == "hardware" or kind == "disks":
		var last := target.get_child_count() - 1
		if last >= 0:
			return (target.get_child(last) as Control).get_global_rect().get_center()
	return target.get_global_rect().get_center()


## Sends a picture to the run bar, then calls `landed`.
static func fly(texture: Texture2D, from: Rect2, kind: String, landed := Callable()) -> void:
	var rect := TextureRect.new()
	rect.texture = texture
	rect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	rect.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	rect.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	rect.size = from.size
	Game.main.overlay.add_child(rect)
	rect.global_position = from.position
	_send(rect, kind, landed)


## Sends a control itself. It is freed on arrival.
static func fly_control(control: Control, kind: String, landed := Callable()) -> void:
	var at := control.global_position
	var parent := control.get_parent()
	if parent != null:
		parent.remove_child(control)
	Game.main.overlay.add_child(control)
	control.global_position = at
	control.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_send(control, kind, landed)


static func _send(control: Control, kind: String, landed: Callable) -> void:
	control.pivot_offset = control.size * 0.5
	var goal := bar_point(kind) - control.size * 0.5
	var seconds := Settings.time(FLY_SECONDS) if not Settings.val("reduce_motion") else 0.05
	var start := control.global_position
	var lift := start.lerp(goal, 0.35) + Vector2(0, -90)
	var small := 44.0 / maxf(control.size.x, control.size.y)
	var tween := control.create_tween()
	tween.tween_property(control, "scale", Vector2(1.08, 1.08), Settings.time(0.06))
	tween.tween_method(func(t: float) -> void:
		control.global_position = start.lerp(lift, t).lerp(lift.lerp(goal, t), t), 0.0, 1.0, seconds).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tween.parallel().tween_property(control, "scale", Vector2(small, small), seconds).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tween.tween_callback(func() -> void:
		if landed.is_valid():
			landed.call()
		control.queue_free())


## A short jolt for something that has just been taken, bought or refused.
static func bump(control: Control, amount := 0.06) -> void:
	if Settings.val("reduce_motion") or not control.is_inside_tree():
		return
	control.pivot_offset = control.size * 0.5
	var tween := control.create_tween()
	tween.tween_property(control, "scale", Vector2.ONE * (1.0 + amount), 0.05)
	tween.tween_property(control, "scale", Vector2.ONE, 0.12).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


static func refuse(control: Control) -> void:
	Audio.play("ui_error")
	if Settings.val("reduce_motion"):
		return
	var home := control.position
	var tween := control.create_tween()
	for x: float in [9.0, -7.0, 4.0, 0.0]:
		tween.tween_property(control, "position:x", home.x + x, 0.035)


## Says what hardware or an event just did, once the screen that caused it has gone.
static func toast_notes(notes: Array) -> void:
	for note: Dictionary in notes:
		if note.kind != "none":
			Game.main.toast(str(note.text), "", OpsFlow.note_icon(note))
