class_name Pager
extends HBoxContainer
## "3 of 24" with an arrow on each side. Shoulder buttons and Page Up/Down turn pages too.

signal turned(page: int)

var page := 0
var pages := 1
var _label: Label
var _back: Button
var _next: Button


func _init() -> void:
	add_theme_constant_override("separation", 14)
	alignment = BoxContainer.ALIGNMENT_CENTER
	_back = UI.button("", turn.bind(-1), "normal", "ui/arrow_left")
	add_child(_back)
	_label = UI.label("", 24, UI.INK, "mono")
	_label.custom_minimum_size.x = 130
	_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	add_child(_label)
	_next = UI.button("", turn.bind(1), "normal", "ui/arrow_right")
	add_child(_next)


func set_pages(count: int, at := 0) -> void:
	pages = maxi(1, count)
	page = clampi(at, 0, pages - 1)
	_refresh()


func turn(step: int) -> void:
	var goal := clampi(page + step, 0, pages - 1)
	if goal == page:
		return
	page = goal
	_refresh()
	Audio.play("card_draw", 1.1)
	turned.emit(page)


func _refresh() -> void:
	_label.text = "%d of %d" % [page + 1, pages]
	modulate.a = 1.0 if pages > 1 else 0.0  # It keeps its place, so the window does not change height.
	var had_focus := _back.has_focus() or _next.has_focus()
	for arrow: Array in [[_back, page == 0], [_next, page == pages - 1]]:
		arrow[0].disabled = arrow[1]
		arrow[0].focus_mode = Control.FOCUS_NONE if arrow[1] else Control.FOCUS_ALL
	# Keys and controllers are never left on an arrow that does nothing.
	if had_focus and not (_back.has_focus() or _next.has_focus()) and pages > 1:
		(_next if _back.disabled else _back).grab_focus()


func _unhandled_input(event: InputEvent) -> void:
	if not is_visible_in_tree() or not event.is_pressed():
		return
	var step := 0
	if event is InputEventJoypadButton:
		step = {JOY_BUTTON_LEFT_SHOULDER: -1, JOY_BUTTON_RIGHT_SHOULDER: 1}.get(event.button_index, 0)
	elif event is InputEventKey:
		step = {KEY_PAGEUP: -1, KEY_PAGEDOWN: 1}.get(event.keycode, 0)
	if step != 0:
		turn(step)
		get_viewport().set_input_as_handled()
