@tool
class_name BevelBox
extends StyleBox
## Moulded-plastic panel edges for LKG/OS: raised, sunken, or flat with an ink outline.

enum Look { RAISED, SUNKEN, FLAT, FOCUS }

@export var fill := Color("#D8CDB4")
@export var light := Color("#EFE7D2")
@export var dark := Color("#8F846C")
@export var edge := Color("#1B1A17")
@export var look := Look.RAISED
@export var width := 3.0
@export var outline := 2.0
@export var shadow := 0.0


static func make(style: Look, fill_color: Color, bevel := 3.0, pad := Vector2(16, 10), drop := 0.0) -> BevelBox:
	var box := BevelBox.new()
	box.look = style
	box.fill = fill_color
	box.light = fill_color.lightened(0.45)
	box.dark = fill_color.darkened(0.34)
	box.width = bevel
	box.shadow = drop
	box.content_margin_left = pad.x
	box.content_margin_right = pad.x
	box.content_margin_top = pad.y
	box.content_margin_bottom = pad.y
	return box


func _draw(item: RID, rect: Rect2) -> void:
	if look == Look.FOCUS:
		_draw_focus(item, rect.grow(5))
		return
	if shadow > 0.0:
		RenderingServer.canvas_item_add_rect(item, Rect2(rect.position + Vector2(shadow, shadow), rect.size), Color(0.07, 0.06, 0.05, 0.42))
	if outline > 0.0:
		RenderingServer.canvas_item_add_rect(item, rect, edge)
	var inner := rect.grow(-outline)
	RenderingServer.canvas_item_add_rect(item, inner, fill)
	if look == Look.FLAT or width <= 0.0:
		return
	var top := light if look == Look.RAISED else dark
	var bottom := dark if look == Look.RAISED else light
	_edges(item, inner, top, bottom)


## Mitred corners, like injection moulding rather than two overlapping bars.
func _edges(item: RID, r: Rect2, top: Color, bottom: Color) -> void:
	var a := r.position
	var b := r.end
	var w := minf(width, minf(r.size.x, r.size.y) * 0.5)
	_poly(item, [a, Vector2(b.x, a.y), Vector2(b.x - w, a.y + w), a + Vector2(w, w)], top)
	_poly(item, [a, a + Vector2(w, w), Vector2(a.x + w, b.y - w), Vector2(a.x, b.y)], top.lerp(fill, 0.25))
	_poly(item, [Vector2(a.x, b.y), Vector2(a.x + w, b.y - w), b - Vector2(w, w), b], bottom)
	_poly(item, [Vector2(b.x, a.y), b, b - Vector2(w, w), Vector2(b.x - w, a.y + w)], bottom.lerp(fill, 0.25))


func _poly(item: RID, points: Array, color: Color) -> void:
	RenderingServer.canvas_item_add_polygon(item, PackedVector2Array(points), PackedColorArray([color]))


func _draw_focus(item: RID, r: Rect2) -> void:
	const DASH := 9.0
	var corners := [r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]
	for i in 4:
		var from: Vector2 = corners[i]
		var to: Vector2 = corners[(i + 1) % 4]
		var length := from.distance_to(to)
		var dir := (to - from) / maxf(length, 0.001)
		RenderingServer.canvas_item_add_line(item, from, to, light, 3.0)
		var at := 0.0
		while at < length:
			RenderingServer.canvas_item_add_line(item, from + dir * at, from + dir * minf(at + DASH, length), edge, 3.0)
			at += DASH * 1.7
