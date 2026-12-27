class_name PartBox
extends ShelfGoods
## A hardware part in its retail box. The wide box has room for the effect; the narrow one leaves it to the tooltip.

const WIDE := Vector2(300, 306)
const NARROW := Vector2(164, 252)
const DEPTH := 13.0
const BAND := 36.0
const INSET := 9.0
const COLORS := {"common": UI.SOLDER, "uncommon": UI.TEAL, "rare": UI.GRAPHITE, "boss": UI.OXBLOOD, "shop": UI.COPPER, "event": UI.LAVENDER, "starter": UI.YELLOWED}
const WORDS := {"common": "COMMON", "uncommon": "UNCOMMON", "rare": "RARE", "boss": "BOSS", "shop": "SPECIAL", "event": "ONE OF ONE", "starter": "ORIGINAL"}

var def: HardwareDef
var is_wide := true
var _has_copy := false


static func make(id: String, wide := true) -> PartBox:
	var out := PartBox.new()
	out.def = Content.hardware(id)
	out.is_wide = wide
	out.custom_minimum_size = WIDE if wide else NARROW
	out.size = out.custom_minimum_size
	out._build()
	return out


func tip_entries() -> Array:
	var all := explain(def.name, CardText.describe_hardware(def), def.flavor, "hardware/" + def.id)
	if not is_wide:
		return all
	# The effect is printed on the box already, so only what it does not say goes in the tooltip.
	var extra := all.slice(1)
	return extra if def.flavor == "" or _has_copy else extra + [{"title": "", "body": "", "flavor": def.flavor}]


func _build() -> void:
	var paper := _paper()
	var band := UI.label(WORDS.get(def.rarity, "PART"), 22, UI.PAPER, "mono")
	band.position = Vector2(INSET + 3, 18.0 - UI.fs(22) * 0.55)  # The middle of the band at every text size.
	add_child(band)
	if is_wide:
		_picture(Rect2(paper.position + Vector2(8, 8), Vector2(84, 84)))
		_name(Rect2(paper.position + Vector2(102, 6), Vector2(paper.size.x - 110, 88)), 27)
		_effect(Rect2(paper.position + Vector2(12, 104), Vector2(paper.size.x - 22, paper.size.y - 110)))
	else:
		_picture(Rect2(paper.position + Vector2((paper.size.x - 96) * 0.5, 8), Vector2(96, 96)))
		_name(Rect2(paper.position + Vector2(8, 110), Vector2(paper.size.x - 16, paper.size.y - 114)), 23)


func _paper() -> Rect2:
	return Rect2(INSET, BAND, size.x - INSET * 2.0, size.y - BAND - INSET)


func _picture(rect: Rect2) -> void:
	var icon := UI.icon_rect("hardware/" + def.id, rect.size.x - 12)
	icon.position = rect.position + Vector2(6, 6)
	icon.size = rect.size - Vector2(12, 12)
	add_child(icon)


func _name(rect: Rect2, size_px: int) -> void:
	var text := UI.label(def.name, fit(def.name, rect.size, size_px, 19, "heavy"), UI.INK, "heavy")
	text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	text.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	text.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT if is_wide else HORIZONTAL_ALIGNMENT_CENTER
	text.add_theme_constant_override("line_spacing", -4)
	text.position = rect.position
	text.size = rect.size
	add_child(text)


func _effect(rect: Rect2) -> void:
	var words := CardText.describe_hardware(def)
	var size_px := fit(DiskSwap.plain(words), rect.size, 23, 19, "regular")
	var text := UI.rich(words, size_px, UI.INK, rect.size.x)
	text.fit_content = false
	text.clip_contents = true
	text.position = rect.position
	text.size = rect.size
	add_child(text)
	_box_copy(Rect2(rect.position, Vector2(rect.size.x, rect.size.y - tall(DiskSwap.plain(words), rect.size.x, size_px, "regular") - 10)), rect.end.y)


## The line on the back of the box, printed under the effect when there is room for it.
func _box_copy(room: Rect2, bottom: float) -> void:
	var high := tall(def.flavor, room.size.x, 19, "italic")
	if def.flavor == "" or high > room.size.y:
		return
	_has_copy = true
	var text := UI.label(def.flavor, 19, UI.INK_SOFT, "italic")
	text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	text.add_theme_constant_override("line_spacing", 0)
	text.position = Vector2(room.position.x, bottom - high - 2)
	text.size = Vector2(room.size.x, high)
	add_child(text)


static func tall(text: String, wide: float, size_px: int, weight: String) -> float:
	return UI.font(weight).get_multiline_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, wide, UI.fs(size_px)).y


## The largest size between `most` and `least` at which a text fits a space.
static func fit(text: String, space: Vector2, most: int, least: int, weight: String) -> int:
	for size_px in range(most, least, -1):
		if tall(text, space.x, size_px, weight) <= space.y:
			return size_px
	return least


func _draw() -> void:
	var color: Color = UI.tone(COLORS.get(def.rarity, UI.SOLDER))
	var s := size
	var d := Vector2(DEPTH, -DEPTH)
	draw_rect(Rect2(Vector2(-4, s.y - 7), Vector2(s.x + DEPTH + 14, 12)), Color(0, 0, 0, 0.32))
	draw_colored_polygon([Vector2.ZERO, d, Vector2(s.x, 0) + d, Vector2(s.x, 0)], color.lightened(0.28))
	draw_colored_polygon([Vector2(s.x, 0), Vector2(s.x, 0) + d, s + Vector2(DEPTH, -DEPTH), s], color.darkened(0.45))
	draw_polyline([Vector2.ZERO, d, Vector2(s.x, 0) + d, s + Vector2(DEPTH, -DEPTH), s], UI.INK, 2.0)
	draw_line(Vector2(s.x, 0), Vector2(s.x, 0) + d, UI.INK, 2.0)
	draw_rect(Rect2(Vector2.ZERO, s), color)
	draw_rect(Rect2(0, 0, s.x, 3), color.lightened(0.35))
	var paper := _paper()
	draw_rect(paper, UI.tone(UI.PAPER))
	draw_rect(paper, Color(UI.INK, 0.75), false, 2.0)
	if is_wide:
		var well := Rect2(paper.position + Vector2(8, 8), Vector2(84, 84))
		draw_rect(well, Color(color, 0.18))
		draw_rect(well, Color(UI.INK, 0.4), false, 1.0)
		draw_line(paper.position + Vector2(8, 100), Vector2(paper.end.x - 8, paper.position.y + 100), Color(UI.INK, 0.3), 1.0)
	# A tuck flap, slightly open. Somebody has been in there.
	draw_line(Vector2(s.x * 0.36, 1), Vector2(s.x * 0.4, 7), color.darkened(0.5), 2.0)
	draw_line(Vector2(s.x * 0.4, 7), Vector2(s.x * 0.6, 7), color.darkened(0.5), 2.0)
	draw_line(Vector2(s.x * 0.6, 7), Vector2(s.x * 0.64, 1), color.darkened(0.5), 2.0)
	draw_rect(Rect2(Vector2.ZERO, s), UI.INK, false, 2.0)
	draw_ring(Rect2(Vector2.ZERO, s))
