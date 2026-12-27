class_name RedactedCard
extends Control
## A card nobody has shown you yet: the outline, the rarity, and black bars where the words go.

var _def: CardDef
var _grow := 1.0


static func make(def: CardDef, grow: float) -> RedactedCard:
	var out := RedactedCard.new()
	out._def = def
	out._grow = grow
	out.custom_minimum_size = Vector2(320, 448) * grow
	out.focus_mode = Control.FOCUS_ALL  # Without it the arrow keys would skip over the gap and lose the next card.
	out.focus_entered.connect(out.queue_redraw)
	out.focus_exited.connect(out.queue_redraw)
	Tips.attach(out, Tips.simple("Not found yet", "%s %s." % [def.rarity.capitalize(), def.type]))
	return out


## A censor's bar in place of a name.
static func bar(wide: float) -> ColorRect:
	var out := ColorRect.new()
	out.color = UI.INK
	out.custom_minimum_size = Vector2(clampf(wide, 60, 230), 20)
	out.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	out.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return out


func _draw() -> void:
	draw_set_transform(Vector2.ZERO, 0.0, Vector2(_grow, _grow))
	var tint: Color = UI.TYPE_COLORS.get(_def.type, UI.GRAPHITE)
	draw_rect(Rect2(6, 8, 320, 448), Color(0.07, 0.06, 0.05, 0.3))
	draw_rect(Rect2(0, 0, 320, 448), UI.INK)
	draw_rect(Rect2(4, 4, 312, 440), tint.darkened(0.55).lerp(UI.GRAPHITE, 0.5))
	draw_rect(Rect2(16, 62, 288, 178), UI.INK)
	draw_rect(Rect2(58, 20, 60 + _def.name.length() * 9.0, 26), UI.INK)
	for i in 3:
		draw_rect(Rect2(34, 292 + i * 36, [246, 208, 130][i], 20), UI.INK)
	var mark := UI.icon("ui/type_" + _def.type)
	if mark != null:
		draw_texture_rect(mark, Rect2(112, 102, 96, 96), false, Color(tint.lightened(0.1), 0.55))
	draw_circle(Vector2(160, 424), 9, UI.RARITY_COLORS.get(_def.rarity, UI.PUTTY_DARK))
	if has_focus():
		draw_rect(Rect2(-5, -5, 330, 458), UI.AMBER, false, 7.0)
