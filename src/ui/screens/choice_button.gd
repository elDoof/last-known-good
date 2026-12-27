class_name ChoiceButton
extends Button
## A wide button with a headline, a line of consequences and an optional picture.

var _content: MarginContainer


## `options`: hint, icon, key (short text in the corner), locked (reason text), kind ("primary"), title_size, tint.
static func make(title: String, on_press: Callable, options := {}) -> ChoiceButton:
	var out := ChoiceButton.new()
	var locked := str(options.get("locked", ""))
	out.disabled = locked != ""
	out.theme_type_variation = {"primary": "PrimaryButton", "dark": "DarkButton"}.get(options.get("kind", ""), "")
	out._build(title, options, locked)
	out.mouse_entered.connect(func() -> void:
		if not out.disabled:
			Audio.play("ui_hover"))
	out.pressed.connect(func() -> void: Audio.play("ui_click"))
	out.pressed.connect(on_press)
	return out


func _build(title: String, options: Dictionary, locked: String) -> void:
	var dark: bool = options.get("kind", "") == "dark"
	var ink := UI.INK_SOFT if locked != "" else (UI.PUTTY_LIGHT if dark else UI.INK)
	var row := UI.row(16)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if str(options.get("key", "")) != "":
		var key := UI.label(options.key, 22, Color(ink, 0.6), "mono")
		key.custom_minimum_size.x = 20
		key.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		row.add_child(key)
	if str(options.get("icon", "")) != "":
		var picture := UI.icon_rect(options.icon, float(options.get("icon_size", 44)))
		picture.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		picture.modulate.a = 0.45 if locked != "" else 1.0
		row.add_child(picture)
	var col := UI.column(0)
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	col.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	col.add_child(_line(title, int(options.get("title_size", 25)), ink, "bold"))
	var hint := str(options.get("hint", ""))
	if hint != "":
		col.add_child(_line(hint, 20, Color(ink, 0.88) if locked == "" else ink, "regular"))
	if locked != "":
		var why := UI.row(8)
		why.add_child(UI.icon_rect("ui/lock", 20))
		why.add_child(UI.label(locked, 20, UI.OXBLOOD, "bold"))
		col.add_child(why)
	row.add_child(col)
	_content = UI.margin(row, 18, 9)
	_content.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_content.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(_content)
	_content.minimum_size_changed.connect(_grow)
	_grow()


func _line(text: String, size_px: int, color: Color, weight: String) -> Label:
	var out := UI.label(text, size_px, color, weight)
	out.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	return out


func _grow() -> void:
	custom_minimum_size.y = _content.get_combined_minimum_size().y
