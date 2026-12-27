class_name MapNode
extends Button
## One stop on the network map. Its plate is made of whatever the region uses.

enum State { DEAD, AHEAD, OPEN, DONE, HERE }

const PLATE := MapLayout.NODE

var node: Dictionary
var state := State.AHEAD
var lit := false  ## On the route being previewed.
var _look: Dictionary
var _tilt := 0.0


static func make(data: Dictionary, region: String) -> MapNode:
	var out := MapNode.new()
	out.node = data
	out._look = MapLayout.style(region)
	out.size = Vector2(PLATE, PLATE)
	out.pivot_offset = out.size * 0.5
	for box: String in ["normal", "hover", "pressed", "disabled", "focus", "hover_pressed"]:
		out.add_theme_stylebox_override(box, StyleBoxEmpty.new())
	if out._look.plate in ["sticker", "tag"]:
		out._tilt = (hash(data.id) % 100 - 50) * 0.0016
	out.mouse_entered.connect(out._hover.bind(true))
	out.mouse_exited.connect(out._hover.bind(false))
	out.focus_entered.connect(out._hover.bind(true))
	out.focus_exited.connect(out._hover.bind(false))
	return out


func set_state(value: State) -> void:
	state = value
	scale = Vector2.ONE * (1.14 if state in [State.OPEN, State.HERE] else 0.94)
	queue_redraw()


func _hover(on: bool) -> void:
	if on and state != State.DEAD:
		Audio.play("map_select" if state == State.OPEN else "ui_hover")
	if state == State.OPEN and not Settings.val("reduce_motion"):
		create_tween().tween_property(self, "scale", Vector2.ONE * (1.26 if on else 1.14), 0.07)
	queue_redraw()


func _draw() -> void:
	var dim := 0.42 if state == State.DEAD and not lit else 1.0
	var middle := size * 0.5
	draw_set_transform(middle, _tilt)
	self_modulate.a = dim
	if state == State.OPEN:
		_beacon(UI.ORANGE)
	elif state == State.HERE:
		_surround()
	match str(_look.plate):
		"chip": _chip()
		"sticker": _sticker()
		"gauge": _gauge()
		"tag": _tag()
		"page": _page()
		"module": _module()
	var icon := UI.icon("ui/node_" + str(node.type))
	var wide := 54.0
	draw_texture_rect(icon, Rect2(-wide * 0.5, -wide * 0.5 + _icon_drop(), wide, wide), false, Color(1, 1, 1, 0.55 if state == State.DONE else 1.0))
	if state == State.DONE:
		_done_mark()
	if has_focus() and Controls.uses_keys:
		_focus_ring()
	draw_set_transform(Vector2.ZERO)


func _icon_drop() -> float:
	return {"tag": 5.0, "page": 6.0}.get(_look.plate, 0.0)


## Orange corners around a stop you can go to now.
func _beacon(color: Color) -> void:
	var r := PLATE * 0.5 + 12.0
	draw_rect(Rect2(-r - 4, -r - 4, r * 2 + 8, r * 2 + 8), Color(color, 0.22))
	var arm := 22.0
	for corner: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
		var at := corner * r
		for pass_index in 2:
			var ink := UI.INK if pass_index == 0 else color
			var wide := 11.0 if pass_index == 0 else 6.0
			var bit := 2.5 if pass_index == 0 else 0.0
			draw_line(at + Vector2(corner.x * bit + corner.x * 3, corner.y * 0), at - Vector2(corner.x * (arm + bit), 0), ink, wide)
			draw_line(at + Vector2(0, corner.y * (bit + 3)), at - Vector2(0, corner.y * (arm + bit)), ink, wide)


## A solid orange frame around the stop you are at.
func _surround() -> void:
	var r := PLATE * 0.5 + 11.0
	draw_rect(Rect2(-r - 3, -r - 3, r * 2 + 6, r * 2 + 6), UI.INK)
	draw_rect(Rect2(-r, -r, r * 2, r * 2), UI.ORANGE)
	draw_rect(Rect2(-r + 7, -r + 7, r * 2 - 14, r * 2 - 14), UI.INK)


func _done_mark() -> void:
	var at := Vector2(PLATE * 0.34, PLATE * 0.32)
	draw_circle(at, 16, UI.INK)
	draw_circle(at, 13, UI.ORANGE)
	draw_polyline(PackedVector2Array([at + Vector2(-6, 0), at + Vector2(-1.5, 5), at + Vector2(7, -5)]), UI.INK, 4.0, true)


func _focus_ring() -> void:
	var r := PLATE * 0.5 + 24.0
	for i in 28:
		var a := TAU * i / 28.0
		draw_arc(Vector2.ZERO, r, a, a + TAU / 48.0, 4, UI.PAPER if i % 2 else UI.INK, 5.0)


# --- Plates -----------------------------------------------------------------------------------------

func _slab(r: float, fill: Color, edge := UI.INK, bevel := 4.0) -> void:
	draw_rect(Rect2(-r + 5, -r + 7, r * 2, r * 2), Color(0, 0, 0, 0.35))
	draw_rect(Rect2(-r - 2, -r - 2, r * 2 + 4, r * 2 + 4), edge)
	draw_rect(Rect2(-r, -r, r * 2, r * 2), fill)
	if bevel > 0.0:
		draw_rect(Rect2(-r, -r, r * 2, bevel), fill.lightened(0.3))
		draw_rect(Rect2(-r, -r, bevel, r * 2), fill.lightened(0.18))
		draw_rect(Rect2(-r, r - bevel, r * 2, bevel), fill.darkened(0.35))
		draw_rect(Rect2(r - bevel, -r, bevel, r * 2), fill.darkened(0.25))


func _chip() -> void:
	for side: float in [-1.0, 1.0]:
		for pin in 5:
			var y := -29.0 + pin * 14.5
			draw_rect(Rect2(side * 46 - 8, y - 4, 16, 9), Color("#7A5A22"))
			draw_rect(Rect2(side * 46 - 8, y - 4, 16, 6), Color("#E2BD6A"))
	_slab(39, Color("#2B2C2B") if node.type != "rest" else Color("#33413A"))
	draw_arc(Vector2(0, -39), 7, 0, PI, 10, Color("#0F0F0E"), 4.0)
	draw_circle(Vector2(-30, 30), 3.0, Color("#8E8B80"))


func _sticker() -> void:
	draw_rect(Rect2(-36, -34, 80, 80), Color(0.12, 0.07, 0.03, 0.35))
	draw_rect(Rect2(-42, -42, 84, 84), UI.PAPER)
	draw_rect(Rect2(-42, -42, 84, 84), Color("#4A3520"), false, 2.0)
	draw_rect(Rect2(-42, -42, 84, 13), {"elite": UI.OXBLOOD, "shop": UI.YELLOWED, "rest": UI.SOLDER, "cache": UI.COPPER, "event": UI.TEAL}.get(node.type, UI.INK_SOFT))
	draw_set_transform(size * 0.5 + Vector2(0, -44), _tilt + 0.09)
	draw_rect(Rect2(-22, -9, 44, 17), Color("#E3D3A0", 0.82))
	draw_set_transform(size * 0.5, _tilt)


func _gauge() -> void:
	draw_circle(Vector2(5, 7), 44, Color(0.2, 0.3, 0.34, 0.35), true, -1.0, true)
	draw_circle(Vector2.ZERO, 45, UI.INK, true, -1.0, true)
	draw_circle(Vector2.ZERO, 43, Color("#93A5AA"), true, -1.0, true)
	draw_circle(Vector2(-1, -1.5), 38, Color("#C9D5D7"), true, -1.0, true)
	draw_circle(Vector2.ZERO, 35.5, Color("#F2F6F4"), true, -1.0, true)
	for i in 8:
		draw_circle(Vector2.from_angle(TAU * i / 8.0 + 0.39) * 40.0, 2.6, Color("#4B6670"), true, -1.0, true)


func _tag() -> void:
	var shape := PackedVector2Array([Vector2(-40, -26), Vector2(-24, -44), Vector2(24, -44), Vector2(40, -26), Vector2(40, 44), Vector2(-40, 44)])
	var shade := shape.duplicate()
	for i in shade.size():
		shade[i] += Vector2(5, 8)
	draw_colored_polygon(shade, Color(0.08, 0.04, 0.02, 0.4))
	draw_colored_polygon(shape, Color("#E9D9B4") if node.type != "elite" else Color("#D9A48F"))
	shape.append(shape[0])
	draw_polyline(shape, UI.INK, 3.0, true)
	draw_circle(Vector2(0, -33), 6.5, UI.BRASS)
	draw_circle(Vector2(0, -33), 3.5, UI.INK)


func _page() -> void:
	_slab(41, UI.PAPER, UI.INK, 0.0)
	draw_rect(Rect2(-41, -41, 82, 16), Color("#7D73A0") if node.type != "elite" else UI.MAGENTA)
	for i in 3:
		draw_rect(Rect2(24 - i * 13, -37, 9, 8), UI.PUTTY_LIGHT)


func _module() -> void:
	_slab(40, Color("#D3CBB6"), Color("#070707"))
	for corner: Vector2 in [Vector2(-33, -33), Vector2(33, -33), Vector2(33, 33), Vector2(-33, 33)]:
		draw_circle(corner, 3.4, Color("#6D685A"))
	draw_circle(Vector2(0, -34), 4.0, Color("#FF4A28") if state in [State.OPEN, State.HERE] else Color("#6A2A20"))
