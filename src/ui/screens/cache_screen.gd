class_name CacheScreen
extends StopScreen
## A hardware cache: a crate, one part, and the choice to leave it shut. run.screen.opened is set together with
## the part, so a reload shows an open crate and never hands out a second one.

const PLATE_WIDTH := 640.0
const LINES := {
	"motherboard": "It has your name on it. Somebody has crossed the name out, and then written it again.",
	"junkyard": "Somebody buried this. Somebody else dug it up, had a look, and put it back.",
	"cooling": "The label says KEEP COOL. It has been taking that very seriously.",
	"blackmarket": "It fell off the back of something. Nobody can say what. Nobody was asked.",
	"deadinternet": "A parcel for a page that is no longer there. Signed for all the same.",
	"mainframe": "The form to request this crate is still being looked at. The crate came anyway.",
}
const EMPTY := "Somebody got here first. They have left the packing peanuts, and a receipt."
const AFTER := "That is one crate less. You feel slightly better equipped, and slightly watched."

var crate: CacheCrate
var _body: VBoxContainer
var _main: Button
var _busy := false


func _open() -> void:
	Audio.music(run.region, 0.7)
	crate = CacheCrate.create(run.region, run.character, part_id())
	set_stage(crate)
	resized.connect(func() -> void: crate.fit(size))
	crate.fit(size)
	_build()
	if ops.has_todo():
		crate.show_open()
		_busy = true
		ops.resume(_got)
	elif is_opened() or part_id() == "":
		crate.show_open(false)
	_refresh()


func part_id() -> String:
	return str(run.screen.get("hardware", ""))


func is_opened() -> bool:
	return bool(run.screen.get("opened", false))


# --- Building -----------------------------------------------------------------------------------------

func _build() -> void:
	var plate := UI.panel("window")
	plate.set_anchors_preset(Control.PRESET_CENTER)
	plate.grow_vertical = Control.GROW_DIRECTION_BOTH
	plate.offset_left = 210
	plate.offset_right = 210 + PLATE_WIDTH
	plate.offset_top = 0
	plate.offset_bottom = 0
	add_child(plate)
	_body = UI.column(16)
	plate.add_child(UI.margin(_body, 24, 20))


func _refresh() -> void:
	UI.clear(_body)
	var head := UI.row(12)
	head.add_child(UI.icon_rect("ui/node_cache", 34))
	head.add_child(UI.label("Hardware cache", 42, UI.INK, "heavy"))
	_body.add_child(head)
	var empty := part_id() == ""
	var line := EMPTY if empty else (AFTER if is_opened() else str(LINES.get(run.region, LINES.mainframe)))
	var text := UI.label(line, 26, UI.INK_SOFT, "italic")
	text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	text.custom_minimum_size.x = PLATE_WIDTH - 90
	_body.add_child(text)
	if is_opened() and not empty:
		var box := UI.panel("paper")
		box.add_child(HardwareInstall.describe(Content.hardware(part_id()), PLATE_WIDTH - 130))
		_body.add_child(box)
	_body.add_child(UI.spacer(2))
	if is_opened() or empty:
		_main = UI.button("Carry on", go_on, "primary")
	else:
		_main = UI.button("Open it", open_crate, "primary")
		_main.mouse_entered.connect(crate.attend.bind(true))
		_main.focus_entered.connect(crate.attend.bind(true))
		_main.mouse_exited.connect(crate.attend.bind(false))
	_main.custom_minimum_size.y = 66
	_body.add_child(_main)
	if not (is_opened() or empty):
		var leave_it := UI.button("Leave it shut", ask_to_leave, "quiet")
		leave_it.custom_minimum_size.y = 50
		_body.add_child(leave_it)


func first_focus() -> Control:
	return _main


func way_out() -> Control:
	return _main


# --- Opening ------------------------------------------------------------------------------------------

func open_crate() -> void:
	if _busy or is_opened() or part_id() == "":
		return
	_busy = true
	for button: Button in _body.find_children("*", "Button", true, false):
		button.disabled = true
	run.screen["opened"] = true
	crate.open()
	ops.gain_hardware(part_id(), _got)


## Every part that came out is seated and explained, one after the other. The rest is said in passing.
func _got(notes: Array) -> void:
	var parts: Array = notes.filter(func(n: Dictionary) -> bool: return n.kind == "hardware").map(func(n: Dictionary) -> String: return str(n.id))
	toast_notes(notes.filter(func(n: Dictionary) -> bool: return n.kind != "hardware"))
	if Settings.val("reduce_motion") or not is_inside_tree():
		_seat(parts)
		return
	var tween := create_tween()
	tween.tween_interval(Settings.time(0.95))
	tween.tween_callback(_seat.bind(parts))


func _seat(parts: Array) -> void:
	if parts.is_empty():
		_busy = false
		_refresh()
		go_on()
		return
	crate.show_open(false)
	HardwareInstall.play(parts[0], func() -> void: _seat(parts.slice(1)))


func ask_to_leave() -> void:
	OsWindow.ask("LEAVE IT SHUT", "The crate stays here, and so does whatever is in it. Nobody will send it on.",
		[["Go back", Callable()], ["Leave it", go_on, "primary"]], "ui/node_cache")


## The crate itself can be clicked as well.
func _gui_input(event: InputEvent) -> void:
	if _main.disabled or is_opened() or part_id() == "":
		return
	if event is InputEventMouse:
		var over := _over_crate((event as InputEventMouse).position)
		mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND if over else Control.CURSOR_ARROW
		if event is InputEventMouseMotion:
			crate.attend(over)
		elif over and (event as InputEventMouseButton).button_index == MOUSE_BUTTON_LEFT and event.is_pressed():
			accept_event()
			open_crate()


func _over_crate(at: Vector2) -> bool:
	var low := crate.camera.unproject_position(Vector3(-1.35, 0.1, 0.9))
	var high := crate.camera.unproject_position(Vector3(1.35, 1.8, 0.0))
	return Rect2(Vector2(minf(low.x, high.x), minf(low.y, high.y)), (high - low).abs()).has_point(at)
