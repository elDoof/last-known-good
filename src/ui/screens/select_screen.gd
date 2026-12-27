class_name SelectScreen
extends Screen
## Choosing a machine, laid out as a spread from a mail-order hardware catalogue: the photograph on the left,
## the description and the order form on the right.

const CHOICE_PATH := "user://select.json"
const PAGE_WIDTH := 1022.0
const PAGE_SHARE := 0.60      ## The page never takes more of a small screen than this.
const FORM_WIDTH := 400.0
const PAD := 26.0
const SCROLL_BAR := 22.0
const PREVIEW_SCALE := 0.94
const DRAG_TURN := 0.0075     ## Radians of turntable per pixel.
const STICK_TURN := 3.0
const CAPTIONS := {
	"redline": "Shown without side panel. The panel is not available. Please stop asking her.",
	"spool": "Arm reaches two metres. Do not ask it to find itself.",
	"mildew": "Contents may spread. Keep away from other items.",
	"solder": "Some assembly has already happened.",
	"afterimage": "The item was not in the room when this was taken.",
	"rev0": "Not for sale. Not for demonstration. Wires as supplied.",
}
const SHADOW_CAPTION := "Picture to follow."

var character := "redline"
var studio: MachineStudio
var roster: SelectRoster
var spec: SelectSpec
var order: SelectOrder
var _photo: Control
var _view: DioramaView
var _page: Control
var _preview: CardView
var _slip: PanelContainer
var _caption: Label
var _is_leaving := false


func shows_run_bar() -> bool:
	return false


func enter(data: Dictionary) -> void:
	Content.ensure()
	var saved := SaveManager.read_json(CHOICE_PATH)
	Audio.music("menu")
	_build_photo()
	_build_page(saved)
	_build_corner()
	resized.connect(_arrange)
	_arrange()
	var wanted := str(data.get("character", saved.get("character", "")))
	roster.choose(wanted if Content.characters.has(wanted) and Profile.is_unlocked(wanted) else "redline")


func first_focus() -> Control:
	return roster


# --- The photograph ---------------------------------------------------------------------------------

func _build_photo() -> void:
	_photo = Control.new()
	_photo.mouse_filter = Control.MOUSE_FILTER_STOP
	_photo.clip_contents = true
	_photo.gui_input.connect(_on_photo_input)
	add_child(_photo)
	studio = MachineStudio.open()
	_view = DioramaView.make(studio)
	_view.set_anchors_preset(Control.PRESET_FULL_RECT)
	_photo.add_child(_view)
	var marks := Control.new()
	marks.set_anchors_preset(Control.PRESET_FULL_RECT)
	marks.mouse_filter = Control.MOUSE_FILTER_IGNORE
	marks.draw.connect(_draw_marks.bind(marks))
	_photo.add_child(marks)
	_slip = PanelContainer.new()
	_slip.add_theme_stylebox_override("panel", BevelBox.make(BevelBox.Look.FLAT, UI.tone(UI.PAPER), 0.0, Vector2(12, 4)))
	_slip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_caption = UI.label("", 21, UI.INK, "italic")
	_slip.add_child(_caption)
	_photo.add_child(_slip)
	roster = SelectRoster.make()
	roster.chosen.connect(_on_chosen)
	roster.confirmed.connect(_on_confirmed)
	_photo.add_child(roster)


func _on_photo_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_LEFT:
		studio.turn(event.relative.x * DRAG_TURN)


## Printer's marks: crop lines, a register target and the ink patches.
func _draw_marks(on: Control) -> void:
	var ink := Color(UI.PAPER, 0.75)
	var box := Rect2(Vector2(PAD, PAD), on.size - Vector2(PAD, PAD) * 2.0)
	for corner: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(0, 1), Vector2(1, 1)]:
		var at := box.position + box.size * corner
		var way := Vector2(1, 1) - corner * 2.0
		on.draw_line(at, at + Vector2(way.x * 30.0, 0), ink, 2.0)
		on.draw_line(at, at + Vector2(0, way.y * 30.0), ink, 2.0)
	var inks := [UI.INK, UI.OXBLOOD, UI.ORANGE, UI.YELLOWED, UI.SOLDER, UI.TEAL]
	for i in inks.size():
		on.draw_rect(Rect2(on.size.x - PAD - 58.0 - (inks.size() - i) * 17.0, PAD, 15, 15), inks[i])
	var target := Vector2(on.size.x - PAD - 44.0, PAD + 7.0)
	on.draw_arc(target, 7.0, 0, TAU, 24, ink, 2.0, true)
	on.draw_line(target - Vector2(11, 0), target + Vector2(11, 0), ink, 1.5)
	on.draw_line(target - Vector2(0, 11), target + Vector2(0, 11), ink, 1.5)


# --- The page ---------------------------------------------------------------------------------------

func _build_page(saved: Dictionary) -> void:
	_page = Control.new()
	_page.draw.connect(_draw_page)
	add_child(_page)
	var columns := UI.row(24)
	var pad := UI.margin(columns, int(PAD) + 8, int(PAD))
	pad.set_anchors_preset(Control.PRESET_FULL_RECT)
	_page.add_child(pad)
	var scroll := ScrollContainer.new()
	scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.follow_focus = true
	columns.add_child(scroll)
	spec = SelectSpec.make(PAGE_WIDTH - FORM_WIDTH - 24.0 - (PAD + 8.0) * 2.0 - SCROLL_BAR)
	spec.peek.connect(_show_preview)
	spec.unpeek.connect(_hide_preview)
	scroll.add_child(spec)
	order = SelectOrder.make(FORM_WIDTH, saved)
	order.start_requested.connect(_on_start)
	columns.add_child(order)


## Paper, and the fold in the middle of the catalogue.
func _draw_page() -> void:
	_page.draw_rect(Rect2(Vector2.ZERO, _page.size), UI.tone(UI.PAPER))
	for i in 5:
		_page.draw_rect(Rect2(0, 0, 5.0 + i * 7.0, _page.size.y), Color(0.20, 0.15, 0.09, 0.055))
	_page.draw_rect(Rect2(-3, 0, 4, _page.size.y), Color(UI.INK, 0.8))


func _build_corner() -> void:
	var back := UI.button("Desktop", _go_back, "dark", "ui/arrow_left_light")
	back.position = Vector2(PAD + 12, PAD + 12)
	back.add_theme_font_size_override("font_size", UI.fs(22))
	add_child(back)


func _arrange() -> void:
	var wide := minf(PAGE_WIDTH, size.x * PAGE_SHARE)
	_page.position = Vector2(size.x - wide, 0)
	_page.size = Vector2(wide, size.y)
	_photo.position = Vector2.ZERO
	_photo.size = Vector2(size.x - wide, size.y)
	var strip := minf(1.0, (_photo.size.x - PAD * 1.4) / roster.size.x)
	roster.scale = Vector2.ONE * strip
	roster.position = Vector2((_photo.size.x - roster.size.x * strip) * 0.5, _photo.size.y - roster.size.y * strip - PAD)
	_place_caption()
	_print_name()


func _place_caption() -> void:
	_slip.reset_size()
	var needs := _slip.get_combined_minimum_size()
	_slip.scale = Vector2.ONE * minf(1.0, roster.size.x * roster.scale.x / needs.x)
	_slip.position = Vector2(roster.position.x, roster.position.y - needs.y * _slip.scale.y - 10.0)


func _print_name() -> void:
	if studio.rig == null:
		return
	var room := minf(MachineStudio.wall_width(_photo.size) * 0.88, MachineStudio.PAPER_SIZE.x * 0.92)
	studio.print_name(str(Content.character(character).name), room, 2.86, MachineStudio.backdrop(character))


# --- Choosing ---------------------------------------------------------------------------------------

func _on_chosen(id: String) -> void:
	character = id
	var is_open := Profile.is_unlocked(id)
	Audio.play("map_select")
	studio.show_machine(id, not is_open)
	_print_name()
	_hide_preview()
	spec.show_machine(id)
	order.show_machine(id)
	_caption.text = "Fig. %d. %s" % [roster.ids.find(id) + 1, CAPTIONS.get(id, "") if is_open else SHADOW_CAPTION]
	_place_caption()


func _on_confirmed() -> void:
	if order.start_button.disabled:
		Audio.play("ui_error")
	else:
		order.start_button.grab_focus()


func _process(delta: float) -> void:
	var stick := Input.get_joy_axis(0, JOY_AXIS_RIGHT_X)
	if absf(stick) > 0.25:
		studio.turn(stick * STICK_TURN * delta)


func _unhandled_input(event: InputEvent) -> void:
	if _is_leaving or OsWindow.covers(self):
		return
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		_go_back()
	elif event is InputEventJoypadButton and event.pressed and event.button_index in [JOY_BUTTON_LEFT_SHOULDER, JOY_BUTTON_RIGHT_SHOULDER]:
		get_viewport().set_input_as_handled()
		roster.step(1 if event.button_index == JOY_BUTTON_RIGHT_SHOULDER else -1)
	else:
		for i in roster.ids.size():
			if event.is_action_pressed("card_%d" % (i + 1)):
				roster.choose(roster.ids[i])


func _go_back() -> void:
	Game.goto.call_deferred("desktop")


# --- A closer look at a card ------------------------------------------------------------------------

func _show_preview(card: String, from: Control) -> void:
	_hide_preview()
	_preview = CardView.make_def(card, false, false, PREVIEW_SCALE)
	_preview.focus_mode = Control.FOCUS_NONE
	_preview.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_preview)
	var y := from.get_global_rect().get_center().y - _preview.size.y * 0.5
	_preview.position = Vector2(_page.position.x - _preview.size.x - 26.0, clampf(y, 24.0, size.y - _preview.size.y - 24.0))
	_preview.kick(Vector2(0.10, -0.22))
	UI.snap_in(_preview)


func _hide_preview() -> void:
	if is_instance_valid(_preview):
		_preview.queue_free()
	_preview = null


# --- Starting ---------------------------------------------------------------------------------------

func _on_start() -> void:
	if _is_leaving or not Profile.is_unlocked(character):
		return
	var saved := SaveManager.load_run() if SaveManager.has_run() else null
	if saved == null:
		start()
		return
	Apps.ask_to_replace(saved, start)


## From here on nothing on this screen reacts any more: what was ordered is what starts.
func hold_order() -> void:
	_is_leaving = true
	roster.focus_mode = Control.FOCUS_NONE
	roster.mouse_filter = Control.MOUSE_FILTER_IGNORE


func start() -> void:
	hold_order()
	var options := order.options()
	SaveManager.write_json(CHOICE_PATH, {"character": character, "region": options.region, "level": options.level, "endless": options.endless})
	Audio.play("boot_drive")
	if DisplayServer.get_name() == "headless" or Settings.val("reduce_motion"):
		_launch(character, options)
		return
	studio.rig.mood(3.0, 2.0)
	studio.rig.cast()
	studio.flash()
	get_tree().create_timer(Settings.time(0.55)).timeout.connect(_launch.bind(character, options))


func _launch(ordered: String, options: Dictionary) -> void:
	if is_inside_tree():
		Game.new_run(ordered, options)
