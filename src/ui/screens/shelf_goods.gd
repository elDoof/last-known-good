class_name ShelfGoods
extends Control
## Base for things on the Vendor's shelf that are not cards. Speaks the same language as CardView: `pressed`,
## `hovered` and `unhovered`, for the mouse, the keyboard and the controller alike.

signal pressed(goods: Control)
signal hovered(goods: Control)
signal unhovered(goods: Control)

var is_hovered := false


func _init() -> void:
	focus_mode = Control.FOCUS_ALL
	mouse_filter = Control.MOUSE_FILTER_STOP
	mouse_entered.connect(_set_hover.bind(true))
	mouse_exited.connect(_set_hover.bind(false))
	focus_entered.connect(_set_hover.bind(true))
	focus_exited.connect(_set_hover.bind(false))


## What the tooltip says.
func tip_entries() -> Array:
	return []


## Rules text plus an entry for every keyword in it.
static func explain(title: String, body: String, flavor: String, icon: String) -> Array:
	var out := [{"title": title, "body": body, "flavor": flavor, "icon": icon}]
	for term: String in Glossary.terms_in(body):
		out.append(Glossary.entry(term))
	return out


## An anchor that makes the tooltip open above a control, for things on the counter: beside them it would hide the
## sums on the customer display.
static func above(control: Control) -> Rect2:
	var rect := control.get_global_rect()
	var wide := control.get_viewport_rect().size.x
	return Rect2(rect.get_center().x - wide, rect.position.y, wide * 2.0, rect.size.y)


func _set_hover(on: bool) -> void:
	if on == is_hovered:
		return
	is_hovered = on
	queue_redraw()
	if on:
		Audio.play("ui_hover")
		hovered.emit(self)
	else:
		unhovered.emit(self)


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT and event.pressed or event.is_action_pressed("ui_accept"):
		pressed.emit(self)
		accept_event()


## Drawn last by every kind of goods, so the ring sits on top.
func draw_ring(rect: Rect2) -> void:
	if has_focus() and Controls.uses_keys:
		draw_style_box(BevelBox.make(BevelBox.Look.FOCUS, UI.ORANGE), rect)
	elif is_hovered:
		draw_rect(rect.grow(1), UI.ORANGE, false, 3.0)
