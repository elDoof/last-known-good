class_name DesktopTaskbar
extends PanelContainer
## The strip along the bottom: LKG menu, running programs, clock.

const HEIGHT := 60.0
const TITLE_CHARS := 16

var windows: DesktopWindows
var start_button: Button
var _tasks: HBoxContainer
var _clock: Label
var _menu: PanelContainer
var _tick := 0.0


static func make(manager: DesktopWindows) -> DesktopTaskbar:
	var bar := DesktopTaskbar.new()
	bar.windows = manager
	bar._build()
	return bar


func _build() -> void:
	set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	offset_top = -HEIGHT
	add_theme_stylebox_override("panel", BevelBox.make(BevelBox.Look.RAISED, UI.PUTTY, 3.0, Vector2(8, 6)))
	var row := UI.row(8)
	add_child(row)
	start_button = UI.button("LKG/OS", toggle_menu, "normal", "ui/app_run")
	start_button.add_theme_font_override("font", UI.font("mono"))
	UI.text_size(start_button, 22)
	Tips.attach(start_button, Tips.simple("LKG/OS 4.11", "Every program on this machine."))
	row.add_child(start_button)
	_tasks = UI.row(6)
	_tasks.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_tasks.clip_contents = true
	row.add_child(_tasks)
	var tray := UI.panel("sunken")
	tray.add_theme_stylebox_override("panel", BevelBox.make(BevelBox.Look.SUNKEN, UI.PUTTY.darkened(0.08), 2.0, Vector2(12, 4)))
	_clock = UI.label("", 22, UI.INK, "mono")
	tray.add_child(_clock)
	tray.mouse_filter = Control.MOUSE_FILTER_PASS
	Tips.attach(tray, func() -> Array: return Tips.simple(Time.get_date_string_from_system(), DeskText.clock_line()))
	row.add_child(tray)
	windows.changed.connect(refresh)
	_show_time()


func refresh() -> void:
	UI.clear(_tasks)
	var front := windows.top_id()
	for id: String in windows.ids():
		var title := Apps.title_of(id)
		var button := UI.button(title, windows.toggle.bind(id), "normal", Apps.icon_of(id))
		UI.text_size(button, 20)
		button.add_theme_constant_override("icon_max_width", 24)
		button.focus_mode = Control.FOCUS_NONE
		var pad := Vector2(14, 6)
		if id == front:
			var down := BevelBox.make(BevelBox.Look.SUNKEN, UI.PUTTY_LIGHT, 2.0, pad)
			Apps.skin(button, down, down)
		else:
			Apps.skin(button, BevelBox.make(BevelBox.Look.RAISED, UI.PUTTY, 3.0, pad), BevelBox.make(BevelBox.Look.RAISED, UI.PUTTY_LIGHT, 3.0, pad))
		_tasks.add_child(button)


func _process(delta: float) -> void:
	_tick += delta
	if _tick > 0.5:
		_tick = 0.0
		_show_time()


func _show_time() -> void:
	var now := Time.get_time_dict_from_system()
	_clock.text = "%02d%s%02d" % [now.hour, ":" if int(now.second) % 2 == 0 or Settings.val("reduce_motion") else " ", now.minute]


# --- Menu -------------------------------------------------------------------------------------------

signal menu_toggled

var _before := 0  ## What had the focus when the menu opened, as an id because it may be gone later.


func is_menu_open() -> bool:
	return is_instance_valid(_menu) and not _menu.is_queued_for_deletion()


func toggle_menu() -> void:
	if is_menu_open():
		close_menu()
		return
	var focused := get_viewport().gui_get_focus_owner()
	_before = focused.get_instance_id() if focused != null else 0
	_menu = UI.panel("window")
	_menu.add_theme_stylebox_override("panel", BevelBox.make(BevelBox.Look.RAISED, UI.PUTTY, 4.0, Vector2(8, 8), 8.0))
	var row := UI.row(8)
	_menu.add_child(row)
	row.add_child(_spine())
	var list := UI.column(2)
	row.add_child(list)
	var first: Button = null
	for id: String in Apps.LIST:
		if id == "continue" and not SaveManager.has_run():
			continue
		var button := UI.button(Apps.title_of(id), _pick.bind(id), "normal", Apps.icon_of(id))
		button.alignment = HORIZONTAL_ALIGNMENT_LEFT
		button.custom_minimum_size.x = 300
		var plain := BevelBox.make(BevelBox.Look.FLAT, UI.PUTTY, 0.0, Vector2(12, 5))
		plain.outline = 0.0
		Apps.skin(button, plain, BevelBox.make(BevelBox.Look.FLAT, UI.PUTTY_LIGHT, 0.0, Vector2(12, 5)))
		list.add_child(button)
		first = button if first == null else first
	get_parent().add_child(_menu)
	_menu.reset_size()
	_menu.position = Vector2(8, get_parent_area_size().y - HEIGHT - _menu.size.y - 6)
	Audio.play("ui_open")
	menu_toggled.emit()
	first.grab_focus.call_deferred()


## The name of the system up the side of the menu.
func _spine() -> Control:
	var spine := Control.new()
	spine.custom_minimum_size = Vector2(46, 0)
	spine.draw.connect(func() -> void:
		spine.draw_rect(Rect2(Vector2.ZERO, spine.size), UI.GRAPHITE)
		spine.draw_set_transform(Vector2(33, spine.size.y - 14), -PI * 0.5)
		spine.draw_string(UI.font("display"), Vector2.ZERO, "LAST KNOWN GOOD", HORIZONTAL_ALIGNMENT_LEFT, -1, 27, UI.PUTTY))
	return spine


func _pick(id: String) -> void:
	close_menu()
	Apps.launch(id)


func close_menu() -> bool:
	if not is_menu_open():
		return false
	_menu.queue_free()
	_menu = null
	menu_toggled.emit()
	var back := instance_from_id(_before) as Control if is_instance_id_valid(_before) else null
	if back == null or not back.is_visible_in_tree() or back.get_focus_mode_with_override() == Control.FOCUS_NONE:
		back = start_button
	if back.get_focus_mode_with_override() != Control.FOCUS_NONE:
		back.grab_focus()
	return true


func _input(event: InputEvent) -> void:
	if is_menu_open() and event is InputEventMouseButton and event.pressed:
		if not _menu.get_global_rect().has_point(event.position) and not start_button.get_global_rect().has_point(event.position):
			close_menu()
