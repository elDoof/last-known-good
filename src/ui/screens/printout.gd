class_name Printout
extends MarginContainer
## Continuous tractor-feed paper: sprocket holes, tear lines and faint bands. Put content inside.

const STRIP := 34.0
const HOLE_GAP := 34.0

var bands := true
var paper := UI.PAPER
var band_color := Color("#E4E6D2")


static func make(pad_x := 62, pad_y := 30) -> Printout:
	var out := Printout.new()
	for side: String in ["left", "right"]:
		out.add_theme_constant_override("margin_" + side, pad_x)
	for side: String in ["top", "bottom"]:
		out.add_theme_constant_override("margin_" + side, pad_y)
	return out


func _draw() -> void:
	var box := Rect2(Vector2.ZERO, size)
	draw_rect(Rect2(Vector2(12, 12), size), Color(0.05, 0.04, 0.03, 0.42))
	draw_rect(box, paper)
	if bands:
		var y := 0.0
		while y < size.y:
			draw_rect(Rect2(STRIP, y, size.x - STRIP * 2.0, minf(HOLE_GAP * 2.0, size.y - y)), band_color)
			y += HOLE_GAP * 4.0
	for x: float in [STRIP, size.x - STRIP]:
		draw_dashed_line(Vector2(x, 0), Vector2(x, size.y), Color(UI.PUTTY_DARK, 0.9), 2.0, 5.0)
	var at := HOLE_GAP * 0.5
	while at < size.y:
		for x: float in [STRIP * 0.5, size.x - STRIP * 0.5]:
			draw_circle(Vector2(x, at), 7.5, Color("#5C5444"))
			draw_circle(Vector2(x + 1.0, at + 1.5), 6.5, Color("#2A261E"))
		at += HOLE_GAP
	draw_rect(box, Color(UI.INK, 0.55), false, 2.0)
