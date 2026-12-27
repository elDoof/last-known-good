class_name DesktopScreen
extends Screen
## The main menu: the LKG/OS desktop. One orange button starts or continues a run; everything else is
## a program you can open, move and poke at.

const LAYOUT_PATH := "user://desktop.json"
const ICONS := ["run", "collection", "files", "mail", "stats", "certificates", "daily", "settings", "help", "credits", "readme", "recycle", "shutdown"]
const PAD := Vector2(16, 18)
const KONAMI := [KEY_UP, KEY_UP, KEY_DOWN, KEY_DOWN, KEY_LEFT, KEY_RIGHT, KEY_LEFT, KEY_RIGHT, KEY_B, KEY_A]
const PAD_CODE := {JOY_BUTTON_DPAD_UP: KEY_UP, JOY_BUTTON_DPAD_DOWN: KEY_DOWN, JOY_BUTTON_DPAD_LEFT: KEY_LEFT, JOY_BUTTON_DPAD_RIGHT: KEY_RIGHT,
	JOY_BUTTON_B: KEY_B, JOY_BUTTON_A: KEY_A}

var windows: DesktopWindows
var scene: DeskScene
var saver: ScreenSaver
var _icons := {}
var _icon_layer: Control
var _bar: DesktopTaskbar
var _title: DesktopTitle
var _session: SessionCard
var _note: StickyNote
var _pokes: DeskPokes
var _layout := {}
var _code_at := 0


func shows_run_bar() -> bool:
	return false


func enter(data: Dictionary) -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_layout = SaveManager.read_json(LAYOUT_PATH)
	scene = DeskScene.create()
	Game.main.world.add_child(scene)
	Audio.music("menu")
	_build()
	resized.connect(_arrange)
	Settings.changed.connect(_on_setting)
	_arrange.call_deferred()
	if data.has("open"):
		Apps.launch.call_deferred(str(data.open))
	Updater.checked.connect(UpdateWindow.greet)
	UpdateWindow.greet.call_deferred()


func leave() -> void:
	Updater.checked.disconnect(UpdateWindow.greet)
	scene.queue_free()


func _build() -> void:
	_pokes = DeskPokes.make(self)
	add_child(_pokes)
	_title = DesktopTitle.new()
	add_child(_title)
	_icon_layer = Control.new()
	_icon_layer.set_anchors_preset(Control.PRESET_FULL_RECT)
	_icon_layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_icon_layer)
	_session = SessionCard.make()
	_icon_layer.add_child(_session)
	_note = StickyNote.make()
	_icon_layer.add_child(_note)
	for id: String in ICONS:
		var icon := DesktopIcon.make(id)
		_icons[id] = icon
		_icon_layer.add_child(icon)
		icon.pressed.connect(_on_icon.bind(id))
		icon.dropped.connect(_on_dropped)
	windows = DesktopWindows.new()
	windows.changed.connect(_on_front_changed)
	_bar = DesktopTaskbar.make(windows)
	_bar.menu_toggled.connect(_on_front_changed)
	add_child(windows)
	add_child(_bar)
	windows.offset_bottom = -DesktopTaskbar.HEIGHT
	saver = ScreenSaver.new()
	add_child(saver)
	refresh_badges()


func first_focus() -> Control:
	return _session.main_button


## Unread counts. Windows call this after something has been read.
func refresh_badges() -> void:
	(_icons.mail as DesktopIcon).set_badge(MailWindow.unread())
	(_icons.files as DesktopIcon).set_badge(FilesWindow.unread())
	(_icons.recycle as DesktopIcon).set_picture("ui/app_recycle" if is_bin_empty() else "ui/app_recycle_full")


func is_bin_empty() -> bool:
	return _layout.get("bin_empty", false)


func set_bin_empty(is_empty: bool) -> void:
	_layout = _layout.merged({"bin_empty": is_empty}, true)
	SaveManager.write_json(LAYOUT_PATH, _layout)
	refresh_badges()


func _on_setting(key: String) -> void:
	if key == "text_scale":
		_arrange.call_deferred()


func _on_icon(id: String) -> void:
	Audio.play("ui_click")
	Apps.launch(id)


# --- Layout -----------------------------------------------------------------------------------------

func _rows() -> int:
	return maxi(1, int((size.y - DesktopTaskbar.HEIGHT - PAD.y) / DesktopIcon.cell().y))


func _cell_position(cell: Vector2i) -> Vector2:
	return PAD + Vector2(cell) * DesktopIcon.cell()


func _arrange() -> void:
	var saved: Dictionary = _layout.get("icons", {})
	var taken := {}
	var rows := _rows()
	var last := Vector2i(int(size.x / DesktopIcon.cell().x) - 1, rows - 1)
	for id: String in ICONS:
		if saved.has(id):
			var cell := Vector2i(int(saved[id][0]), int(saved[id][1])).clamp(Vector2i.ZERO, last)
			if not taken.has(cell):
				taken[cell] = id
	var slot := 0
	for id: String in ICONS:
		if id in taken.values():
			continue
		while taken.has(Vector2i(slot / rows, slot % rows)):
			slot += 1
		taken[Vector2i(slot / rows, slot % rows)] = id
	for cell: Vector2i in taken:
		var icon: DesktopIcon = _icons[taken[cell]]
		icon.fit()
		icon.position = _cell_position(cell)
	var columns := ceili(float(ICONS.size()) / rows)
	_arrange_middle(PAD.x + columns * DesktopIcon.cell().x + 44.0)


func _arrange_middle(left: float) -> void:
	var floor_y := size.y - DesktopTaskbar.HEIGHT
	_session.reset_size()
	_session.position = Vector2(left, minf(floor_y - _session.size.y - 44.0, 40.0 + DesktopTitle.HEIGHT + 34.0))
	# On short screens the title shrinks instead of sliding under the session window.
	var room := _session.position.y - 30.0
	_title.position = Vector2(left, 40.0 if room > DesktopTitle.HEIGHT else 14.0)
	_title.scale = Vector2.ONE * minf(1.0, room / DesktopTitle.HEIGHT)
	_note.position = Vector2(size.x - _note.size.x - 44.0, 36.0)


func hides(at: Vector2) -> bool:
	return Rect2(_session.position, _session.size).has_point(at) or Rect2(_note.position, _note.size).has_point(at)


## Icons keep off the session window and the sticky note.
func _is_occupied(at: Vector2) -> bool:
	var cell := Rect2(at, DesktopIcon.cell()).grow(-8.0)
	return cell.intersects(Rect2(_session.position, _session.size)) or cell.intersects(Rect2(_note.position, _note.size))


## Snaps a dropped icon to the nearest free cell and remembers it.
func _on_dropped(icon: DesktopIcon) -> void:
	var best := Vector2i.ZERO
	var best_distance := INF
	for x in int(size.x / DesktopIcon.cell().x):
		for y in _rows():
			var at := _cell_position(Vector2i(x, y))
			var is_free := not _is_occupied(at) and _icons.values().all(func(other: DesktopIcon) -> bool: return other == icon or other.position.distance_to(at) > 20.0)
			if is_free and at.distance_to(icon.position) < best_distance:
				best_distance = at.distance_to(icon.position)
				best = Vector2i(x, y)
	icon.position = _cell_position(best)
	Audio.play("card_store")
	var cells := {}
	for id: String in _icons:
		var cell := (((_icons[id] as DesktopIcon).position - PAD) / DesktopIcon.cell()).round()
		cells[id] = [int(cell.x), int(cell.y)]
	_layout = _layout.merged({"icons": cells}, true)
	SaveManager.write_json(LAYOUT_PATH, _layout)


## Arrow keys and the controller stay in the LKG menu, or in the front window, or else on the desktop.
func _on_front_changed() -> void:
	var has_menu := _bar.is_menu_open()
	var is_covered := windows.top() != null or has_menu
	windows.focus_behavior_recursive = Control.FOCUS_BEHAVIOR_DISABLED if has_menu else Control.FOCUS_BEHAVIOR_INHERITED
	for layer: Control in [_icon_layer, _pokes]:
		layer.focus_behavior_recursive = Control.FOCUS_BEHAVIOR_DISABLED if is_covered else Control.FOCUS_BEHAVIOR_INHERITED
	_bar.start_button.focus_mode = Control.FOCUS_NONE if is_covered else Control.FOCUS_ALL
	if not is_covered:
		_restore_focus.call_deferred()


func _restore_focus() -> void:
	if is_inside_tree() and get_viewport().gui_get_focus_owner() == null:
		grab_first_focus()


# --- Input ------------------------------------------------------------------------------------------

func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		if not _bar.close_menu() and not windows.close_top():
			Apps.ask_shutdown()
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed("pause"):
		_bar.toggle_menu()
		get_viewport().set_input_as_handled()


func _input(event: InputEvent) -> void:
	var code := KEY_NONE
	if event is InputEventKey and event.pressed and not event.echo:
		code = event.keycode
	elif event is InputEventJoypadButton and event.pressed:
		code = PAD_CODE.get(event.button_index, KEY_ESCAPE)
	if code == KEY_NONE:
		return
	_code_at = _code_at + 1 if code == KONAMI[_code_at] else int(code == KONAMI[0])
	if event is InputEventJoypadButton and code in [KEY_B, KEY_A] and _code_at > 0:
		get_viewport().set_input_as_handled()  # Or B would ask about shutting down before A arrives.
	if _code_at == KONAMI.size():
		_code_at = 0
		_remember_code()


func _remember_code() -> void:
	Audio.play("achievement")
	Game.main.toast("Thirty extra lives", "Added to your record. They do nothing. Thank you for remembering.", "ui/integrity")
	Profile.set_flag("konami")
