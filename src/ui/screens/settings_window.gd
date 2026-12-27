class_name SettingsWindow
extends RefCounted
## The control panel. Opens on the desktop and from the pause menu. Every change applies at once.

const SIZE := Vector2(1240, 860)
const SLIDER_WIDTH := 420.0

static var _last_tab := "Video"

var _win: OsWindow
var _tabs := {}
var _list: VBoxContainer
var _holder: VBoxContainer
var _refreshers := {}  ## Setting key: Callable that shows its current value.


static func open() -> OsWindow:
	var panel := SettingsWindow.new()
	return Apps.present(panel._build(), "settings")


func _build() -> OsWindow:
	_win = Apps.window("CONTROL PANEL", SIZE, "ui/app_settings")
	# The window keeps this object alive for as long as it is open.
	_win.set_meta("owner", self)
	var row := UI.row(16)
	row.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_win.body.add_child(row)
	var side := UI.column(6)
	side.custom_minimum_size.x = 226
	row.add_child(side)
	for tab: String in SettingsSpec.TABS:
		var button := UI.button(tab, _show.bind(tab), "normal", SettingsSpec.ICONS[tab])
		button.alignment = HORIZONTAL_ALIGNMENT_LEFT
		button.custom_minimum_size.y = 58
		side.add_child(button)
		_tabs[tab] = button
	side.add_child(UI.spacer())
	side.add_child(UI.button("Reset this page", _reset, "quiet"))
	_holder = UI.column(0)
	_holder.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(_holder)
	_show(_last_tab)
	Settings.changed.connect(_on_changed)
	return _win


func _on_changed(key: String) -> void:
	if not is_instance_valid(_win):
		return
	# High contrast changes the colour of every key on the page.
	for shown: String in _refreshers.keys() if key == "high_contrast" else [key, "quality"]:
		if _refreshers.has(shown):
			(_refreshers[shown] as Callable).call()


func _show(tab: String) -> void:
	_last_tab = tab
	_refreshers.clear()
	for id: String in _tabs:
		var button: Button = _tabs[id]
		if id == tab:
			for state: String in ["normal", "hover"]:
				button.add_theme_stylebox_override(state, BevelBox.make(BevelBox.Look.SUNKEN, UI.PUTTY_LIGHT, 3.0, Vector2(20, 10)))
		else:
			button.remove_theme_stylebox_override("normal")
			button.remove_theme_stylebox_override("hover")
	UI.clear(_holder)
	var well := UI.panel("sunken")
	well.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_holder.add_child(well)
	_list = Apps.scroll_column(well, 4)
	for spec: Dictionary in SettingsSpec.TABS[tab]:
		_list.add_child(_row(spec))
		_list.add_child(_line())
	if tab == "Controls":
		_list.add_child(BindingList.make())


func _line() -> Control:
	var line := ColorRect.new()
	line.color = Color(UI.INK, 0.14)
	line.custom_minimum_size.y = 2
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return line


func _row(spec: Dictionary) -> Control:
	var row := UI.row(20)
	row.custom_minimum_size.y = 70
	var words := UI.column(0)
	words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	words.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	words.add_child(UI.label(spec.label, 24, UI.INK, "bold"))
	if spec.help != "":
		var help := UI.label(spec.help, 19, UI.INK_SOFT)
		help.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		words.add_child(help)
	row.add_child(words)
	var control := _slider(spec) if spec.has("slider") else _choice(spec)
	control.custom_minimum_size.x = SLIDER_WIDTH if spec.has("slider") else 0.0
	control.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(control)
	return row


func _choice(spec: Dictionary) -> Control:
	var row := ChoiceRow.make(spec.options, Settings.val(spec.key), 84.0)
	row.alignment = BoxContainer.ALIGNMENT_END
	row.chosen.connect(_put.bind(spec.key))
	_refreshers[spec.key] = func() -> void: row.show_value(Settings.val(spec.key) if spec.key != "quality" or Settings.is_preset() else "")
	(_refreshers[spec.key] as Callable).call()
	return row


func _put(value: Variant, key: String) -> void:
	if key == "show_tutorial" and value:
		Tutorial.forget()
	Settings.put(key, value)


func _slider(spec: Dictionary) -> Control:
	var row := UI.row(16)
	var slider := HSlider.new()
	slider.min_value = spec.slider[0]
	slider.max_value = spec.slider[1]
	slider.step = spec.slider[2]
	slider.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	slider.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	slider.custom_minimum_size.y = 34
	_dress_slider(slider)
	row.add_child(slider)
	var figure := UI.label("", 22, UI.INK, "mono")
	figure.custom_minimum_size.x = 70
	figure.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	row.add_child(figure)
	var show := func() -> void:
		slider.set_value_no_signal(float(Settings.val(spec.key)))
		figure.text = SettingsSpec.show_value(spec, Settings.val(spec.key))
	_refreshers[spec.key] = show
	show.call()
	slider.value_changed.connect(func(value: float) -> void:
		# The interface would move under the pointer while its size is being dragged, so that waits for the release.
		if spec.key == "ui_scale" and Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
			figure.text = SettingsSpec.show_value(spec, value)
			return
		Settings.put(spec.key, value)
		if str(spec.key).begins_with("vol_"):
			Audio.play("ui_click" if spec.key != "vol_sfx" else "hit_light"))
	slider.drag_ended.connect(func(_moved: bool) -> void: Settings.put(spec.key, slider.value))
	return row


## A fader like the ones on the control panel's own icon.
static func _dress_slider(slider: HSlider) -> void:
	slider.add_theme_icon_override("grabber", _fader(UI.PUTTY_LIGHT))
	slider.add_theme_icon_override("grabber_highlight", _fader(UI.PAPER))
	slider.add_theme_stylebox_override("focus", BevelBox.make(BevelBox.Look.FOCUS, UI.PUTTY))
	slider.focus_entered.connect(slider.queue_redraw)
	slider.focus_exited.connect(slider.queue_redraw)
	slider.draw.connect(func() -> void:
		if slider.has_focus():
			slider.draw_style_box(BevelBox.make(BevelBox.Look.FOCUS, UI.PUTTY), Rect2(Vector2.ZERO, slider.size)))


static func _fader(fill: Color) -> ImageTexture:
	var image := Image.create_empty(24, 34, false, Image.FORMAT_RGBA8)
	image.fill(UI.INK)
	image.fill_rect(Rect2i(2, 2, 20, 30), fill.darkened(0.3))
	image.fill_rect(Rect2i(2, 2, 18, 28), fill.lightened(0.3))
	image.fill_rect(Rect2i(4, 4, 16, 26), fill)
	image.fill_rect(Rect2i(5, 15, 14, 4), UI.ORANGE)
	return ImageTexture.create_from_image(image)


func _reset() -> void:
	Settings.reset(SettingsSpec.keys_of(_last_tab))
	if _last_tab == "Controls":
		Controls.install()
	_show(_last_tab)
	Game.main.toast("%s settings reset" % _last_tab, "", "ui/app_settings")
