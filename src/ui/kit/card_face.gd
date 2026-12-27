class_name CardFace
extends Control
## The printed front of a card at 320x448: a moulded cartridge with a paper label. CardView renders it to a texture.

const SIZE := Vector2(320, 448)
const ART := Rect2(24, 66, 272, 176)
const TEXT := Rect2(24, 276, 272, 136)
const NOTCH := 22.0

var inst: CardInst
var _title: Label
var _cost: Label
var _type: Label
var _text: RichTextLabel
var _art: TextureRect
var _shown_cost := 0
var _cost_state := 0  ## -1 cheaper than printed, 1 dearer, 0 same.


func _init() -> void:
	custom_minimum_size = SIZE
	size = SIZE
	_art = TextureRect.new()
	_art.position = ART.position
	_art.size = ART.size
	_art.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_art.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	_art.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	add_child(_art)
	_title = UI.label("", 25, UI.INK, "bold")
	_title.position = Vector2(74, 22)
	_title.size = Vector2(218, 34)
	_title.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_title.clip_text = true
	add_child(_title)
	_cost = UI.label("", 34, UI.AMBER, "mono")
	_cost.position = Vector2(18, 18)
	_cost.size = Vector2(46, 42)
	_cost.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_cost.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	add_child(_cost)
	_type = UI.label("", 17, UI.PUTTY_LIGHT, "mono")
	_type.position = Vector2(52, 247)
	_type.size = Vector2(240, 24)
	_type.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	add_child(_type)
	_text = UI.rich("", 21)
	_text.fit_content = false
	_text.position = TEXT.position + Vector2(10, 6)
	_text.size = TEXT.size - Vector2(20, 12)
	_text.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_text.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	add_child(_text)
	# Text can only be measured once the label is laid out inside the tree.
	ready.connect(_fit_text)


func show_card(card: CardInst, combat: Combat = null, target: Unit = null) -> void:
	inst = card
	_title.text = card.display_name()
	_title.add_theme_color_override("font_color", UI.SOLDER if card.upgraded else UI.INK)
	_fit_title()
	_show_cost(combat)
	var task := " · %d RAM" % int(card.field("size")) if card.is_task() else ""
	_type.text = card.def.type.to_upper() + task
	_art.texture = art_for(card.def.id)
	_text.text = CardText.describe(card, combat, target)
	_fit_text()
	queue_redraw()


static func art_for(id: String) -> Texture2D:
	var path := "res://assets/cards/%s.webp" % id
	return load(path) if ResourceLoader.exists(path) else null


func _show_cost(combat: Combat) -> void:
	var base := inst.base_cost()
	_cost.visible = base != -2
	_shown_cost = combat.cost_of(inst) if combat != null and base != -1 else maxi(0, base - (1 if inst.corrupted and base > 0 else 0))
	_cost.text = "X" if base == -1 else str(_shown_cost)
	_cost_state = 0 if base == -1 else signi(_shown_cost - base)
	_cost.add_theme_color_override("font_color", [UI.GREEN, UI.AMBER, UI.ORANGE][_cost_state + 1])


func _fit_title() -> void:
	var font_size := 25
	while font_size > 17 and UI.font("bold").get_string_size(_title.text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x > 212:
		font_size -= 1
	_title.add_theme_font_size_override("font_size", font_size)


## Shrinks rules text until it fits the label. Never below a readable size; the tooltip always has it in full.
func _fit_text() -> void:
	if not is_node_ready():
		return
	var font_size := 25 if Settings.val("card_text_large") else 22
	while font_size > 15:
		for key: String in ["normal_font_size", "bold_font_size", "italics_font_size"]:
			_text.add_theme_font_size_override(key, font_size)
		if _text.get_content_height() <= _text.size.y:
			break
		font_size -= 1


func _draw() -> void:
	if inst == null:
		return
	var body: Color = UI.TYPE_COLORS.get(inst.def.type if inst.def.char != "junk" else "junk", UI.PUTTY)
	_cartridge(Vector2(0, 0), body.darkened(0.55))
	_cartridge(Vector2(3, 3), body)
	# Moulding light from the top left.
	draw_line(Vector2(8, 7), Vector2(SIZE.x - NOTCH - 6, 7), body.lightened(0.35), 3.0)
	draw_line(Vector2(7, 8), Vector2(7, SIZE.y - 10), body.lightened(0.22), 3.0)
	draw_line(Vector2(10, SIZE.y - 7), Vector2(SIZE.x - 8, SIZE.y - 7), body.darkened(0.35), 3.0)
	draw_line(Vector2(SIZE.x - 7, NOTCH + 6), Vector2(SIZE.x - 7, SIZE.y - 10), body.darkened(0.25), 3.0)
	_label(Rect2(68, 20, 228, 38), UI.tone(UI.PAPER))
	if inst.base_cost() != -2:
		_well(Rect2(16, 16, 48, 46), UI.GLASS)
	_well(ART.grow(4), UI.GLASS)
	_well(TEXT.grow(2), UI.tone(UI.PAPER))
	draw_texture_rect(UI.icon("ui/type_" + (inst.def.type if inst.def.char != "junk" else "junk")), Rect2(24, 248, 22, 22), false, UI.PUTTY_LIGHT)
	_grip(body)
	_rarity_clip()


func _cartridge(inset: Vector2, color: Color) -> void:
	var a := inset
	var b := SIZE - inset
	var r := 7.0
	draw_colored_polygon(PackedVector2Array([Vector2(a.x + r, a.y), Vector2(b.x - NOTCH, a.y), Vector2(b.x, a.y + NOTCH), Vector2(b.x, b.y - r),
		Vector2(b.x - r, b.y), Vector2(a.x + r, b.y), Vector2(a.x, b.y - r), Vector2(a.x, a.y + r)]), color)


func _well(rect: Rect2, fill: Color) -> void:
	draw_rect(rect.grow(2), Color(0, 0, 0, 0.45))
	draw_rect(Rect2(rect.position + Vector2(1, 1), rect.size + Vector2(2, 2)), Color(1, 1, 1, 0.22))
	draw_rect(rect, fill)


func _label(rect: Rect2, fill: Color) -> void:
	draw_rect(Rect2(rect.position + Vector2(1, 2), rect.size), Color(0, 0, 0, 0.35))
	draw_rect(rect, fill)
	var owner_color := Color(Content.character(inst.def.char).get("color", "#A69B82"))
	draw_rect(Rect2(rect.position + Vector2(0, rect.size.y - 4), Vector2(rect.size.x, 4)), owner_color)


func _grip(body: Color) -> void:
	for i in 9:
		var x := 108.0 + i * 12.0
		draw_line(Vector2(x, 422), Vector2(x, 436), body.darkened(0.4), 4.0)
		draw_line(Vector2(x + 2.5, 422), Vector2(x + 2.5, 436), body.lightened(0.18), 1.5)


## Uncommon: brushed steel clip. Rare: gold clip (the foil itself is in the shader).
func _rarity_clip() -> void:
	if not inst.def.rarity in ["uncommon", "rare", "special"]:
		return
	var metal: Color = UI.RARITY_COLORS[inst.def.rarity]
	var clip := Rect2(134, 0, 52, 13)
	draw_rect(Rect2(clip.position + Vector2(1, 2), clip.size), Color(0, 0, 0, 0.4))
	draw_rect(clip, metal)
	draw_rect(Rect2(clip.position, Vector2(clip.size.x, 3)), metal.lightened(0.5))
	draw_rect(Rect2(clip.position + Vector2(18, 5), Vector2(16, 4)), metal.darkened(0.5))
