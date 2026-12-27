class_name ScreenSaver
extends Control
## After a while without input, the machine asks the only question it has. Any input puts the desktop back.

const IDLE_SECONDS := 75.0
const SPEED := 92.0
const WHISPER_EVERY := 14.0
const STICK_DRIFT := 0.5  ## A worn controller stick is not a person.

var _idle := 0.0
var _heading := Vector2(1, 0.72).normalized()
var _dialog: PanelContainer
var _whisper: Label
var _whisper_in := 6.0


func _init() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	visible = false
	z_index = 50


func _ready() -> void:
	var dark := ColorRect.new()
	dark.color = Color(0.03, 0.03, 0.025, 0.93)
	dark.set_anchors_preset(Control.PRESET_FULL_RECT)
	dark.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(dark)
	_whisper = UI.label("", 22, Color(UI.AMBER, 0.42), "mono")
	add_child(_whisper)
	_dialog = PanelContainer.new()
	_dialog.add_theme_stylebox_override("panel", BevelBox.make(BevelBox.Look.RAISED, UI.PUTTY, 4.0, Vector2(28, 20), 14.0))
	var column := UI.column(16)
	column.add_child(UI.label("Are you still there?", 33, UI.INK, "mono"))
	var row := UI.row(14)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	for text: String in ["Y", "N"]:
		var key := UI.panel("raised")
		key.custom_minimum_size = Vector2(110, 0)
		var label := UI.label(text, 33, UI.INK, "mono")
		label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		key.add_child(label)
		row.add_child(key)
	column.add_child(row)
	_dialog.add_child(column)
	_dialog.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_dialog)


func start() -> void:
	visible = true
	Game.main.tips.clear()
	_dialog.reset_size()
	_dialog.position = (size - _dialog.size) * Vector2(0.3, 0.4)
	_whisper_in = 6.0
	_whisper.text = ""


func _process(delta: float) -> void:
	_idle = 0.0 if Apps.has_modal() else _idle + delta
	if not visible:
		if _idle > IDLE_SECONDS:
			start()
		return
	_drift(delta)
	_whisper_in -= delta
	if _whisper_in <= 0.0:
		_whisper_in = WHISPER_EVERY
		_show_whisper()


## The question floats from edge to edge. With reduced motion it stands still and changes places now and then.
func _drift(delta: float) -> void:
	var room := size - _dialog.size
	if Settings.val("reduce_motion"):
		if _whisper_in <= delta:
			_dialog.position = Vector2(randf() * room.x, randf() * room.y)
		return
	var at := _dialog.position + _heading * SPEED * delta
	if at.x <= 0.0 or at.x >= room.x:
		_heading.x = absf(_heading.x) * (1.0 if at.x <= 0.0 else -1.0)
	if at.y <= 0.0 or at.y >= room.y:
		_heading.y = absf(_heading.y) * (1.0 if at.y <= 0.0 else -1.0)
	_dialog.position = at.clamp(Vector2.ZERO, room)


func _show_whisper() -> void:
	var lines: Array = Content.story.get("mainframe_whispers", [])
	if lines.is_empty() or Profile.stat("runs") == 0:
		return
	_whisper.text = lines.pick_random()
	_whisper.reset_size()
	_whisper.position = Vector2(randf_range(60, maxf(61, size.x - _whisper.size.x - 60)), randf_range(60, size.y - 120))


func _input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and event.relative.length() < 2.0 and visible:
		return
	if event is InputEventJoypadMotion and absf(event.axis_value) < STICK_DRIFT:
		return
	_idle = 0.0
	if not visible:
		return
	visible = false
	get_viewport().set_input_as_handled()
	if event is InputEventKey and event.keycode == KEY_Y:
		Game.main.toast("Thank you", "Only checking.")
	elif event is InputEventKey and event.keycode == KEY_N:
		Game.main.toast("Noted", "It will ask again. It is not that sort of N.")
