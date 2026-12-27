class_name CertificatePaper
extends Control
## The printed form behind a certificate: a ruled border with corner pieces and a wax seal. Unearned ones have no seal,
## undisclosed ones have bars where the words go.

const TAIL := 0.95     ## Length of a ribbon tail, in seal radii.
const TEETH := 18

var is_awarded := true
var seal_icon := "ui/app_certificates"
var seal := 34.0          ## Radius.
var seal_at := Vector2.ZERO  ## Centre of the seal, measured from the top left corner, or from the far edges if negative.
var border := 10.0


static func make(awarded: bool, seal_radius: float, at: Vector2, frame := 10.0) -> CertificatePaper:
	var out := CertificatePaper.new()
	out.is_awarded = awarded
	out.seal = seal_radius
	out.seal_at = at
	out.border = frame
	out.mouse_filter = Control.MOUSE_FILTER_IGNORE
	out.set_anchors_preset(Control.PRESET_FULL_RECT)
	return out


func _draw() -> void:
	var box := Rect2(Vector2.ZERO, size)
	var tint := UI.SOLDER if is_awarded else UI.PUTTY_DARK
	draw_rect(box, UI.PAPER if is_awarded else UI.PAPER.lerp(UI.PUTTY, 0.55))
	_border(box.grow(-border), tint)
	var at := Vector2(seal_at.x if seal_at.x >= 0.0 else size.x + seal_at.x, seal_at.y if seal_at.y >= 0.0 else size.y + seal_at.y)
	if is_awarded:
		_wax(at)
	else:
		draw_arc(at, seal, 0.0, TAU, 40, UI.PUTTY_DARK, 2.0, true)
		draw_arc(at, seal * 0.78, 0.0, TAU, 40, Color(UI.PUTTY_DARK, 0.6), 1.0, true)


## Two rules with a row of small lozenges between them, and a square in every corner.
func _border(box: Rect2, tint: Color) -> void:
	var wide := border * 0.9
	draw_rect(box, tint, false, 2.0)
	draw_rect(box.grow(-wide), tint, false, 1.0)
	var middle := box.grow(-wide * 0.5)
	for side: Array in [[middle.position, Vector2(middle.end.x, middle.position.y)], [Vector2(middle.position.x, middle.end.y), middle.end],
			[middle.position, Vector2(middle.position.x, middle.end.y)], [Vector2(middle.end.x, middle.position.y), middle.end]]:
		var from: Vector2 = side[0]
		var to: Vector2 = side[1]
		var count := int(from.distance_to(to) / (wide * 1.6))
		for i in range(1, count):
			_lozenge(from.lerp(to, i / float(count)), wide * 0.28, tint)
	for corner: Vector2 in [middle.position, Vector2(middle.end.x, middle.position.y), Vector2(middle.position.x, middle.end.y), middle.end]:
		draw_rect(Rect2(corner - Vector2.ONE * wide * 0.8, Vector2.ONE * wide * 1.6), UI.PAPER)
		draw_rect(Rect2(corner - Vector2.ONE * wide * 0.8, Vector2.ONE * wide * 1.6), tint, false, 2.0)
		_lozenge(corner, wide * 0.5, tint)


func _lozenge(at: Vector2, r: float, tint: Color) -> void:
	draw_colored_polygon(PackedVector2Array([at + Vector2(0, -r), at + Vector2(r, 0), at + Vector2(0, r), at + Vector2(-r, 0)]), tint)


func _wax(at: Vector2) -> void:
	for lean: float in [-1.0, 1.0]:
		var foot := at + Vector2(lean * seal * 0.52, seal * (1.0 + TAIL * 0.55))
		var half := seal * 0.27
		draw_colored_polygon(PackedVector2Array([at + Vector2(lean * seal * 0.1 - half, 0), at + Vector2(lean * seal * 0.1 + half, 0),
			foot + Vector2(half, 0), foot + Vector2(0, -half * 0.7), foot + Vector2(-half, 0)]), UI.OXBLOOD if lean < 0.0 else UI.OXBLOOD.lightened(0.08))
	var rim := PackedVector2Array()
	for i in TEETH * 2:
		rim.append(at + Vector2.from_angle(TAU * i / (TEETH * 2.0)) * seal * (1.0 if i % 2 == 0 else 0.9))
	draw_colored_polygon(rim, UI.ORANGE.darkened(0.22))
	draw_circle(at, seal * 0.78, UI.ORANGE.darkened(0.06), true, -1.0, true)
	draw_arc(at, seal * 0.68, 0.0, TAU, 40, UI.OXBLOOD, maxf(1.0, seal * 0.04), true)
	var mark := UI.icon(seal_icon)
	var half_mark := Vector2.ONE * seal * 0.42
	draw_texture_rect(mark, Rect2(at - half_mark, half_mark * 2.0), false)
