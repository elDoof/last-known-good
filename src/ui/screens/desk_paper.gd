class_name DeskPaper
extends SubViewport
## Things on paper around the night desk, drawn once: a child's picture, a crossword, a taped note.

const SHEETS := {"picture": Vector2i(512, 384), "crossword": Vector2i(420, 560), "note": Vector2i(256, 256)}
const CRAYON_BLUE := Color("#3F6C8C")
const CRAYON_BROWN := Color("#8A5A34")
const CRAYON_RED := Color("#B4432E")

var _rng := RandomNumberGenerator.new()


static func create(kind: String) -> DeskPaper:
	var out := DeskPaper.new()
	out.size = SHEETS[kind]
	out.disable_3d = true
	out.gui_disable_input = true
	out.render_target_update_mode = SubViewport.UPDATE_ONCE
	out._rng.seed = 11
	var page := Control.new()
	page.set_anchors_preset(Control.PRESET_FULL_RECT)
	page.draw.connect(out._draw_sheet.bind(page, kind))
	out.add_child(page)
	return out


func _draw_sheet(page: Control, kind: String) -> void:
	page.draw_rect(Rect2(Vector2.ZERO, SHEETS[kind]), Color("#E9DFC6") if kind != "note" else Color("#E3C25E"))
	match kind:
		"picture": _picture(page)
		"crossword": _crossword(page)
		"note": _note(page)


## A wobbly line, the way a wax crayon makes one.
func _crayon(page: Control, points: Array, color: Color, wide := 5.0) -> void:
	for layer in 2:
		var path := PackedVector2Array()
		for i in points.size() - 1:
			for step in 7:
				var at: Vector2 = (points[i] as Vector2).lerp(points[i + 1], step / 6.0)
				path.append(at + Vector2(_rng.randf_range(-1.6, 1.6), _rng.randf_range(-1.6, 1.6)))
		page.draw_polyline(path, Color(color, 0.75), wide - layer * 1.5)


func _scribble(page: Control, area: Rect2, color: Color) -> void:
	var points := []
	var steps := int(area.size.y / 7.0)
	for i in steps:
		var y := area.position.y + i * 7.0
		points.append(Vector2(area.position.x if i % 2 == 0 else area.end.x, y))
	_crayon(page, points, Color(color, 0.6), 6.0)


func _ring(page: Control, center: Vector2, radius: float, color: Color) -> void:
	var points := []
	for i in 13:
		points.append(center + Vector2.from_angle(i / 12.0 * TAU) * radius)
	_crayon(page, points, color)


## "It is you and Printer and the big computer. I do not know what you look like, so I made you tall."
func _picture(page: Control) -> void:
	_crayon(page, [Vector2(14, 340), Vector2(500, 336)], Color("#5E7F4A"), 9.0)
	_scribble(page, Rect2(318, 70, 150, 262), Color("#5B5A55"))
	_crayon(page, [Vector2(310, 62), Vector2(474, 60), Vector2(478, 336), Vector2(312, 338), Vector2(310, 62)], UI.INK, 6.0)
	for i in 9:
		page.draw_circle(Vector2(340 + (i % 3) * 50, 100 + (i / 3) * 62), 9.0, CRAYON_RED)
	_ring(page, Vector2(120, 78), 32, UI.INK)
	page.draw_circle(Vector2(109, 72), 4.0, UI.INK)
	page.draw_circle(Vector2(131, 72), 4.0, UI.INK)
	_crayon(page, [Vector2(106, 88), Vector2(119, 96), Vector2(133, 87)], CRAYON_RED, 4.0)
	_scribble(page, Rect2(92, 118, 56, 124), CRAYON_BLUE)
	_crayon(page, [Vector2(120, 112), Vector2(120, 246)], CRAYON_BLUE, 8.0)
	_crayon(page, [Vector2(62, 196), Vector2(120, 140), Vector2(190, 176)], UI.INK)
	_crayon(page, [Vector2(98, 336), Vector2(118, 246), Vector2(140, 336)], UI.INK)
	_scribble(page, Rect2(198, 272, 72, 34), CRAYON_BROWN)
	_ring(page, Vector2(280, 262), 18, CRAYON_BROWN)
	for x: int in [204, 222, 250, 266]:
		_crayon(page, [Vector2(x, 306), Vector2(x, 336)], CRAYON_BROWN)
	_crayon(page, [Vector2(198, 278), Vector2(180, 252)], CRAYON_BROWN)
	page.draw_rect(Rect2(292, 262, 30, 22), Color("#FBF7EA"))
	page.draw_rect(Rect2(292, 262, 30, 22), UI.INK, false, 2.0)
	page.draw_string(UI.font("bold"), Vector2(150, 40), "MRS AGNEW", HORIZONTAL_ALIGNMENT_LEFT, -1, 24, CRAYON_BLUE)
	page.draw_string(UI.font("bold"), Vector2(188, 372), "PRINTER", HORIZONTAL_ALIGNMENT_LEFT, -1, 24, CRAYON_BROWN)


func _crossword(page: Control) -> void:
	const CELLS := 11
	const STEP := 32.0
	var origin := Vector2(34, 60)
	page.draw_string(UI.font("bold"), Vector2(34, 42), "SUNDAY CROSSWORD", HORIZONTAL_ALIGNMENT_LEFT, -1, 24, UI.INK)
	for y in CELLS:
		for x in CELLS:
			var cell := Rect2(origin + Vector2(x, y) * STEP, Vector2(STEP, STEP))
			if (x % 2 == 1 and y % 2 == 1) or _rng.randf() < 0.10:
				page.draw_rect(cell, UI.INK)
			page.draw_rect(cell, UI.INK, false, 1.5)
	var word := "ALONE"
	for i in word.length():
		var at := origin + Vector2(2 + i, 4) * STEP
		page.draw_rect(Rect2(at + Vector2(1, 1), Vector2(STEP - 2, STEP - 2)), Color("#E9DFC6"))
		page.draw_string(UI.font("italic"), at + Vector2(9, 25), word[i], HORIZONTAL_ALIGNMENT_LEFT, -1, 25, UI.TEAL.darkened(0.3))
	for i in 7:
		page.draw_rect(Rect2(34, 440 + i * 15, _rng.randf_range(150, 340), 5), Color(UI.INK, 0.45))


func _note(page: Control) -> void:
	var y := 70
	for line: String in ["Mind the", "step.", "(there", "isn't one)"]:
		page.draw_string(UI.font("italic"), Vector2(26, y), line, HORIZONTAL_ALIGNMENT_LEFT, -1, 44, UI.INK)
		y += 50
