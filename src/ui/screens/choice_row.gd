class_name ChoiceRow
extends HBoxContainer
## A row of keys of which one is pressed in. Used for filters, tabs and settings.

signal chosen(value: Variant)

var value: Variant
var _buttons: Array[Button] = []


## `options`: [[value, text, icon?], ...]
static func make(options: Array, current: Variant, min_width := 0.0, size_of_text := 21) -> ChoiceRow:
	var row := ChoiceRow.new()
	row.add_theme_constant_override("separation", 4)
	for option: Array in options:
		var button := UI.button(option[1], row._choose.bind(option[0]), "normal", option[2] if option.size() > 2 else "")
		UI.text_size(button, size_of_text)
		button.custom_minimum_size.x = min_width
		button.set_meta("value", option[0])
		row._buttons.append(button)
		row.add_child(button)
	row.show_value(current)
	return row


func _choose(picked: Variant) -> void:
	show_value(picked)
	chosen.emit(picked)


func show_value(current: Variant) -> void:
	value = current
	for button in _buttons:
		mark(button, is_same_value(button.get_meta("value"), current))


static func is_same_value(a: Variant, b: Variant) -> bool:
	return is_equal_approx(float(a), float(b)) if a is float or b is float else a == b


static func mark(button: Button, is_on: bool) -> void:
	var pad := Vector2(12, 7)
	if is_on:
		var down := BevelBox.make(BevelBox.Look.SUNKEN, UI.GRAPHITE, 3.0, pad)
		Apps.skin(button, down, down)
	else:
		Apps.skin(button, BevelBox.make(BevelBox.Look.RAISED, UI.tone(UI.PUTTY), 3.0, pad), BevelBox.make(BevelBox.Look.RAISED, UI.PUTTY_LIGHT, 3.0, pad))
	for state: String in ["font_color", "font_hover_color", "font_focus_color", "font_pressed_color"]:
		button.add_theme_color_override(state, UI.AMBER if is_on else UI.INK)
