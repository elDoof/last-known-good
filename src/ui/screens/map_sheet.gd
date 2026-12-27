class_name MapSheet
extends Control
## The sheet a region's network map is drawn on: circuit board, box lid, drafting film, wrapping paper,
## tractor-feed printout or patch panel. Only decoration; wires and stops are separate.

const CLEARANCE := 104.0  ## Decoration keeps this far from every stop.

var region := "motherboard"
var stops := PackedVector2Array()
var _look: Dictionary
var _rng := RandomNumberGenerator.new()
var _box: Rect2
var _texture: Texture2D  ## Kept here: a texture only used inside _draw() is gone before it reaches the screen.


static func make(id: String, taken := PackedVector2Array()) -> MapSheet:
	var out := MapSheet.new()
	out.stops = taken
	out.region = id if MapLayout.STYLES.has(id) else "motherboard"
	out._look = MapLayout.style(out.region)
	if out._look.has("sheet"):
		out._texture = load("res://assets/textures/%s_albedo.webp" % out._look.sheet)
	out.size = Vector2(MapLayout.WIDTH, MapLayout.height())
	out.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	out.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	out.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return out


func _draw() -> void:
	_rng.seed = hash(region)
	_box = Rect2(Vector2.ZERO, size)
	draw_rect(Rect2(Vector2(18, 20), size), Color(0.04, 0.035, 0.03, 0.45))
	match region:
		"motherboard": _board()
		"junkyard": _box_lid()
		"cooling": _drawing()
		"blackmarket": _wrapping()
		"deadinternet": _site_map()
		"mainframe": _panel()
	_row_marks()
	_entrance()


## True when nothing important is printed near this spot.
func _is_free(at: Vector2, reach := CLEARANCE) -> bool:
	for stop in stops:
		if stop.distance_to(at) < reach:
			return false
	return true


## The free spot nearest to `at`, going down the sheet, or Vector2.INF.
func _find_room(at: Vector2, reach := CLEARANCE) -> Vector2:
	for step in 12:
		var spot := at + Vector2(0, step * 26.0)
		if spot.y < size.y - 260.0 and _is_free(spot, reach):
			return spot
	return Vector2.INF


func _tile(tint := Color.WHITE, zoom := 0.6) -> void:
	draw_set_transform(Vector2.ZERO, 0.0, Vector2(zoom, zoom))
	draw_texture_rect(_texture, Rect2(Vector2.ZERO, size / zoom), true, tint)
	draw_set_transform(Vector2.ZERO)


func _ink(alpha := 1.0) -> Color:
	return Color(Color(_look.ink), alpha)


func _write(text: String, at: Vector2, size_px: int, color: Color, font := "mono", turn := 0.0, wide := -1.0, align := HORIZONTAL_ALIGNMENT_LEFT) -> void:
	draw_set_transform(at, turn)
	draw_string(UI.font(font), Vector2.ZERO, text, align, wide, size_px, color)
	draw_set_transform(Vector2.ZERO)


## Where you came in: a plate under the first row that every first wire starts from.
func _entrance() -> void:
	var at := Vector2(size.x * 0.5, size.y - MapLayout.ENTRANCE)
	var plate := Rect2(at - Vector2(74, 21), Vector2(148, 42))
	draw_rect(Rect2(plate.position + Vector2(4, 6), plate.size), Color(0, 0, 0, 0.35))
	draw_rect(plate.grow(3), UI.INK)
	draw_rect(plate, UI.PUTTY)
	_write("WAY IN", at + Vector2(-74, 8), 22, UI.INK, "mono", 0.0, 148, HORIZONTAL_ALIGNMENT_CENTER)


## Numbers up the side, so "hop 7" means something.
func _row_marks() -> void:
	for row in MapGen.ROWS:
		var y := MapLayout.TOP + MapLayout.ROW_GAP * (MapGen.ROWS - 1 - row)
		var x := 60.0 if region == "deadinternet" else 34.0
		_write("%02d" % (row + 1), Vector2(x, y + 11), 33, _ink(0.55))
		_write("%02d" % (row + 1), Vector2(size.x - x - 38, y + 11), 33, _ink(0.55))


# --- The Motherboard: a circuit board ----------------------------------------------------------------

func _board() -> void:
	draw_rect(_box, Color(_look.paper))
	_tile(Color(0.8, 1.0, 0.9, 0.17), 1.3)
	var etch := Color("#2C6B53")
	for bundle in 16:
		var at := Vector2(_rng.randf_range(116, size.x - 200), _rng.randf_range(60, size.y - 620))
		var turn := 1.0 if _rng.randf() < 0.5 else -1.0
		var down := _rng.randf_range(80, 260)
		for line in _rng.randi_range(3, 7):
			var o := Vector2(line * 11.0, 0)
			var p := at + o
			draw_polyline(PackedVector2Array([p, p + Vector2(0, down - line * 11.0 * turn), p + Vector2(turn * 90, down + 90 - line * 11.0 * turn), p + Vector2(turn * 90, down + 240)]), etch, 4.0)
			draw_circle(p, 6, etch)
			draw_circle(p, 2.5, Color(_look.edge))
	for i in 12:
		var middle := Vector2([130.0, size.x - 130.0, size.x * 0.5][i % 3], 430.0 + i * 128.0)
		var spot := _find_room(middle, 128.0)
		if spot != Vector2.INF:
			_part(spot - Vector2(36, 52), i)
	draw_rect(_box.grow(-12), _ink(0.35), false, 2.0)
	for corner: Vector2 in [Vector2(44, 44), Vector2(size.x - 44, 44), Vector2(44, size.y - 74), Vector2(size.x - 44, size.y - 74)]:
		draw_circle(corner, 24, UI.BRASS)
		draw_circle(corner, 20, UI.BRASS.lightened(0.25))
		draw_circle(corner, 12, Color("#1A1511"))
	for i in 46:
		var x := 150.0 + i * 18.8
		draw_rect(Rect2(x, size.y - 46, 12, 46), Color("#D9A94A"))
		draw_rect(Rect2(x, size.y - 46, 3, 46), Color("#F3D58E"))
	_write("LKG/OS 4.11 MAINBOARD", Vector2(152, size.y - 62), 22, _ink(0.6))
	_write("REV F   DO NOT BEND", Vector2(size.x - 400, size.y - 62), 22, _ink(0.6))
	draw_rect(_box, Color(_look.edge), false, 4.0)


## A silkscreened footprint with its reference number.
func _part(at: Vector2, index: int) -> void:
	var ink := _ink(0.32)
	match index % 3:
		0:
			draw_rect(Rect2(at, Vector2(72, 104)), ink, false, 2.0)
			for pin in 7:
				draw_rect(Rect2(at + Vector2(-9, 8 + pin * 13), Vector2(8, 6)), Color("#C99F4A", 0.55))
				draw_rect(Rect2(at + Vector2(73, 8 + pin * 13), Vector2(8, 6)), Color("#C99F4A", 0.55))
			draw_arc(at + Vector2(36, 0), 9, 0, PI, 12, ink, 2.0)
			_write("U%d" % (index + 11), at + Vector2(14, 62), 22, ink)
		1:
			for i in 3:
				var c := at + Vector2(24, 18 + i * 44)
				draw_circle(c, 18, Color("#2A2E33"))
				draw_arc(c, 18, 0, TAU, 24, ink, 2.0)
				draw_line(c + Vector2(-9, -9), c + Vector2(9, 9), Color(ink, 0.8), 2.0)
				_write("C%d" % (index * 7 + i), c + Vector2(24, 7), 22, ink)
		2:
			for i in 5:
				draw_rect(Rect2(at + Vector2(0, i * 20), Vector2(38, 12)), Color("#2A2622"))
				draw_rect(Rect2(at + Vector2(0, i * 20), Vector2(8, 12)), Color("#B9B6AE"))
				draw_rect(Rect2(at + Vector2(30, i * 20), Vector2(8, 12)), Color("#B9B6AE"))
			_write("R%d" % (index * 9), at + Vector2(0, -8), 22, ink)


# --- The Junkyard: the lid of a box, and a marker ------------------------------------------------------

func _box_lid() -> void:
	draw_rect(_box, Color(_look.paper))
	_tile(Color(1.0, 0.99, 1.08, 0.96), 0.9)
	draw_line(Vector2(size.x * 0.5, 0), Vector2(size.x * 0.5, size.y), Color(0.25, 0.17, 0.1, 0.25), 3.0)
	for y: float in [0.0, size.y * 0.53, size.y - 60]:
		draw_set_transform(Vector2(0, y), _rng.randf_range(-0.012, 0.012))
		draw_rect(Rect2(-10, 0, size.x + 20, 66), Color("#E3CF97", 0.5))
		for line in 4:
			draw_line(Vector2(-10, 12 + line * 14), Vector2(size.x + 10, 12 + line * 14), Color(1, 1, 1, 0.12), 2.0)
		draw_set_transform(Vector2.ZERO)
	var room := _find_room(Vector2(size.x * 0.5, 700), 176.0)
	if room != Vector2.INF:
		_label(room - Vector2(125, 75), 0.05)
	for i in 2:
		_arrow_up(Vector2(96 + i * 60.0, size.y - 190))
	_write("THIS WAY UP", Vector2(64, size.y - 76), 40, _ink(0.6), "heavy")
	_stamp("NOT RUBBISH", Vector2(size.x - 196, size.y - 118), -0.05)
	draw_rect(_box, Color("#4A3520"), false, 5.0)


func _stamp(text: String, at: Vector2, turn: float) -> void:
	var wide := UI.font("heavy").get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 40).x
	draw_set_transform(at, turn)
	draw_string(UI.font("heavy"), Vector2(-wide * 0.5, 14), text, HORIZONTAL_ALIGNMENT_LEFT, -1, 40, _ink(0.6))
	draw_rect(Rect2(-wide * 0.5 - 16, -36, wide + 32, 70), _ink(0.6), false, 5.0)
	draw_set_transform(Vector2.ZERO)


func _arrow_up(at: Vector2) -> void:
	draw_colored_polygon(PackedVector2Array([at, at + Vector2(24, 34), at + Vector2(9, 34), at + Vector2(9, 72), at + Vector2(-9, 72), at + Vector2(-9, 34), at + Vector2(-24, 34)]), _ink(0.5))


func _label(at: Vector2, turn: float) -> void:
	draw_set_transform(at, turn)
	draw_rect(Rect2(4, 5, 250, 150), Color(0.1, 0.06, 0.03, 0.35))
	draw_rect(Rect2(0, 0, 250, 150), UI.PAPER)
	draw_string(UI.font("bold"), Vector2(14, 32), "TO: Whoever is left", HORIZONTAL_ALIGNMENT_LEFT, -1, 22, UI.INK)
	draw_string(UI.font("regular"), Vector2(14, 58), "FROM: Upstairs", HORIZONTAL_ALIGNMENT_LEFT, -1, 20, UI.INK_SOFT)
	var x := 14.0
	while x < 230:
		var w := [2.0, 3.0, 5.0, 2.0][_rng.randi() % 4] as float
		draw_rect(Rect2(x, 76, w, 58), UI.INK)
		x += w + _rng.randf_range(2, 6)
	draw_set_transform(Vector2.ZERO)


# --- The Cooling Chambers: drafting film ---------------------------------------------------------------

func _drawing() -> void:
	draw_rect(_box, Color(_look.paper))
	_tile(Color(1, 1, 1, 0.35), 1.2)
	for i in int(size.x / 29.0) + 1:
		draw_line(Vector2(i * 29.0, 0), Vector2(i * 29.0, size.y), _ink(0.16 if i % 5 == 0 else 0.06), 1.5)
	for i in int(size.y / 29.0) + 1:
		draw_line(Vector2(0, i * 29.0), Vector2(size.x, i * 29.0), _ink(0.16 if i % 5 == 0 else 0.06), 1.5)
	draw_rect(_box.grow(-22), _ink(0.8), false, 3.0)
	draw_rect(_box.grow(-30), _ink(0.4), false, 1.5)
	for i in 5:
		var spot := _find_room(Vector2([150.0, size.x - 150.0, size.x * 0.5][i % 3], 560 + i * 300.0), 122.0)
		if spot != Vector2.INF:
			_fan(spot, 46.0)
	var at := Vector2(size.x - 402, size.y - 166)
	draw_rect(Rect2(at, Vector2(372, 136)), Color(_look.paper))
	draw_rect(Rect2(at, Vector2(372, 136)), _ink(0.8), false, 3.0)
	draw_line(at + Vector2(0, 46), at + Vector2(372, 46), _ink(0.6), 2.0)
	draw_line(at + Vector2(0, 92), at + Vector2(372, 92), _ink(0.6), 2.0)
	_write("COOLANT LOOP B", at + Vector2(14, 33), 22, _ink())
	_write("Scale: none.  Sheet: this one.", at + Vector2(14, 76), 21, _ink(), "regular")
	_write("Checked: R.T.O.  Twice.", at + Vector2(14, 122), 21, _ink(), "italic")
	for i in 90:
		var side := i % 4
		var along := _rng.randf()
		var depth := _rng.randf_range(0, 46)
		var spot: Vector2 = [Vector2(along * size.x, depth), Vector2(along * size.x, size.y - depth), Vector2(depth, along * size.y), Vector2(size.x - depth, along * size.y)][side]
		draw_circle(spot, _rng.randf_range(6, 26), Color(1, 1, 1, 0.16))


func _fan(at: Vector2, r: float) -> void:
	draw_arc(at, r, 0, TAU, 40, _ink(0.35), 2.0)
	draw_arc(at, r * 0.25, 0, TAU, 20, _ink(0.35), 2.0)
	for i in 5:
		var a := TAU * i / 5.0
		draw_arc(at + Vector2.from_angle(a) * r * 0.55, r * 0.36, a - 1.2, a + 1.5, 14, _ink(0.35), 2.0)


# --- The Black Market: wrapping paper, pins, notes that can be denied -----------------------------------

func _wrapping() -> void:
	draw_rect(_box, Color(_look.paper))
	_tile(Color(0.60, 0.43, 0.30, 0.92), 0.8)
	for i in 5:
		var y := size.y * (i + 1) / 6.0
		draw_line(Vector2(0, y), Vector2(size.x, y), Color(0.05, 0.02, 0.0, 0.28), 3.0)
		draw_line(Vector2(0, y + 3), Vector2(size.x, y + 3), Color(1, 0.85, 0.6, 0.1), 2.0)
	var notes := [["not Tuesday", -0.07, "#F2EAD6"], ["ask for Neil", 0.06, "#C9A961"], ["he knows", 0.05, "#C7D6D8"], ["40, was 60", -0.05, "#F2EAD6"]]
	for i in notes.size():
		var spot := _find_room(Vector2([190.0, size.x - 190.0, size.x * 0.5][i % 3], 560.0 + i * 370.0), 142.0)
		if spot != Vector2.INF:
			_note(spot - Vector2(89, 46), notes[i][0], notes[i][1], notes[i][2])
	draw_arc(Vector2(size.x - 170, size.y - 120), 62, 0, TAU, 48, Color(0.1, 0.04, 0.0, 0.35), 8.0)
	_write("BURN AFTER READING", Vector2(60, size.y - 40), 33, Color("#D9725A", 0.9))
	draw_rect(_box, Color("#1F150E"), false, 4.0)


func _note(at: Vector2, text: String, turn: float, colour: String) -> void:
	draw_set_transform(at, turn)
	draw_rect(Rect2(4, 6, 178, 92), Color(0.08, 0.05, 0.02, 0.4))
	draw_rect(Rect2(0, 0, 178, 92), Color(colour))
	draw_string(UI.font("italic"), Vector2(14, 58), text, HORIZONTAL_ALIGNMENT_LEFT, 156, 28, UI.INK)
	draw_circle(Vector2(89, 10), 8, UI.OXBLOOD)
	draw_circle(Vector2(87, 8), 3, Color("#D98A7A"))
	draw_set_transform(Vector2.ZERO)


# --- The Dead Internet: a printed site map ------------------------------------------------------------

func _site_map() -> void:
	draw_rect(_box, Color(_look.paper))
	var y := 0.0
	while y < size.y:
		draw_rect(Rect2(46, y, size.x - 92, 79), Color("#CFC6D8"))
		y += 158.0
	for x: float in [46.0, size.x - 46.0]:
		draw_dashed_line(Vector2(x, 0), Vector2(x, size.y), _ink(0.5), 2.0, 6.0)
	var hole := 24.0
	while hole < size.y:
		for x: float in [23.0, size.x - 23.0]:
			draw_circle(Vector2(x, hole), 9, Color("#3D384A"))
		hole += 44.0
	# The toner was going. Dots thin out down the page.
	for i in 900:
		var spot := Vector2(_rng.randf_range(50, size.x - 50), size.y * sqrt(_rng.randf()))
		draw_rect(Rect2(spot.snapped(Vector2(6, 6)), Vector2(3, 3)), _ink(0.22))
	for i in 24:
		draw_set_transform(Vector2(46 + i * 46, size.y - 34))
		draw_colored_polygon(PackedVector2Array([Vector2(0, 34), Vector2(23, 0), Vector2(46, 0), Vector2(23, 34)]), UI.YELLOWED if i % 2 else UI.INK_SOFT)
	draw_set_transform(Vector2.ZERO)
	_write("UNDER CONSTRUCTION SINCE 1998", Vector2(70, size.y - 48), 22, _ink(0.8))
	var counter := Vector2(size.x - 350, size.y - 82)
	_write("VISITORS", counter + Vector2(-126, 26), 22, _ink(0.8))
	for i in 7:
		draw_rect(Rect2(counter + Vector2(i * 34, 0), Vector2(30, 36)), UI.INK)
		_write("0000001"[i], counter + Vector2(i * 34 + 6, 29), 33, UI.GREEN)


# --- The Mainframe: a patch panel ---------------------------------------------------------------------

func _panel() -> void:
	draw_rect(_box, Color(_look.paper))
	_tile(Color(0.72, 0.7, 0.66, 0.6), 0.9)
	for row in MapGen.ROWS:
		var y := MapLayout.TOP + MapLayout.ROW_GAP * row
		draw_rect(Rect2(24, y - 66, size.x - 48, 132), Color(0, 0, 0, 0.18))
		draw_line(Vector2(24, y - 66), Vector2(size.x - 24, y - 66), Color(1, 1, 1, 0.07), 2.0)
		draw_line(Vector2(24, y + 66), Vector2(size.x - 24, y + 66), Color(0, 0, 0, 0.5), 2.0)
		for col in range(1, MapGen.COLS):  # The outer columns belong to the row numbers.
			var x := MapLayout.COL_FIRST - 86.0 + col * MapLayout.COL_GAP
			for hole in 3:
				var at := Vector2(x, y - 28 + hole * 28.0)
				draw_circle(at, 9, Color("#5B5647"))
				draw_circle(at, 6, Color("#080807"))
		if row % 3 == 1:
			draw_circle(Vector2(size.x - 24, y - 40), 6, Color("#FF4A28"))
			draw_circle(Vector2(size.x - 24, y - 40), 15, Color("#FF4A28", 0.16))
	for corner: Vector2 in [Vector2(30, 30), Vector2(size.x - 30, 30), Vector2(30, size.y - 30), Vector2(size.x - 30, size.y - 30)]:
		draw_circle(corner, 13, Color("#8E8A7E"))
		draw_line(corner + Vector2(-8, -5), corner + Vector2(8, 5), Color("#2A2925"), 4.0)
	draw_rect(Rect2(size.x - 440, size.y - 76, 360, 34), UI.PUTTY)
	_write("PLEASE DO NOT TURN OFF", Vector2(size.x - 440, size.y - 51), 22, UI.INK, "mono", 0.0, 360, HORIZONTAL_ALIGNMENT_CENTER)
	draw_rect(_box, Color("#0C0C0B"), false, 5.0)
