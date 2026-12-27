class_name DesktopTitle
extends Control
## The name of the game, printed on the wallpaper with the plates slightly out of register.

const HEIGHT := 452.0
const SIZE := 142
const LEADING := 126.0
const WORDS := ["LAST", "KNOWN", "GOOD"]
const LINE := "A roguelike deckbuilder for the end of support"


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	custom_minimum_size = Vector2(700, HEIGHT)


func _draw() -> void:
	var font := UI.font("display")
	for i in WORDS.size():
		var at := Vector2(0, 118 + i * LEADING)
		draw_string_outline(font, at + Vector2(7, 9), WORDS[i], HORIZONTAL_ALIGNMENT_LEFT, -1, SIZE, 18, Color(0.04, 0.035, 0.03, 0.75))
		draw_string(font, at + Vector2(6, 5), WORDS[i], HORIZONTAL_ALIGNMENT_LEFT, -1, SIZE, UI.ORANGE if i == 2 else UI.TEAL)
		draw_string(font, at, WORDS[i], HORIZONTAL_ALIGNMENT_LEFT, -1, SIZE, UI.PAPER)
	var y := 118 + 2 * LEADING + 56.0
	draw_rect(Rect2(6, y - 20, 14, 25), UI.ORANGE)
	draw_string_outline(UI.font("mono"), Vector2(32, y), LINE, HORIZONTAL_ALIGNMENT_LEFT, -1, 22, 8, Color(UI.INK, 0.8))
	draw_string(UI.font("mono"), Vector2(32, y), LINE, HORIZONTAL_ALIGNMENT_LEFT, -1, 22, UI.PUTTY)
