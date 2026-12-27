class_name KeyCap
extends Label
## A small key on the corner of a control: what to press for it, on the device in use.

const RISE := 14.0     ## How far it sticks out above the control.
const OVERHANG := 10.0  ## The same to the side.

var action := ""


static func attach(to: Control, for_action: String) -> KeyCap:
	var cap := KeyCap.new()
	cap.action = for_action
	cap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cap.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	cap.custom_minimum_size.x = 30.0
	cap.add_theme_font_override("font", UI.font("mono"))
	cap.add_theme_font_size_override("font_size", 22)
	cap.add_theme_color_override("font_color", UI.INK)
	cap.add_theme_stylebox_override("normal", BevelBox.make(BevelBox.Look.RAISED, UI.PUTTY_LIGHT, 2.0, Vector2(8, 1)))
	cap.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	cap.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	cap.offset_right = OVERHANG
	cap.offset_top = -RISE
	to.add_child(cap)
	return cap


func _ready() -> void:
	Settings.changed.connect(_on_changed)
	_refresh()


func _on_changed(key: String) -> void:
	if key in ["pad_glyphs", "bindings"]:
		_refresh()


func _refresh() -> void:
	text = Controls.key_name(action)
	reset_size()
