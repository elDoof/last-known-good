class_name PriceTicket
extends Control
## A price on the shelf edge. Red when the player cannot pay it, yellow when reduced, stamped once sold.

const SIZE := Vector2(126, 40)
const SALE_WIDTH := 178.0

var price := 0
var was := 0           ## The price before a reduction, or 0.
var is_poor := false
var is_sold := false
var _number: Label
var _icon: TextureRect


static func make(amount: int, before := 0) -> PriceTicket:
	var out := PriceTicket.new()
	out.was = before
	out.size = Vector2(SALE_WIDTH if before > 0 else SIZE.x, SIZE.y)
	out.custom_minimum_size = out.size
	out.mouse_filter = Control.MOUSE_FILTER_IGNORE
	out._icon = UI.icon_rect("ui/scrap", 28)
	out._icon.size = Vector2(28, 28)
	out.add_child(out._icon)
	out._number = UI.label("", 29, UI.INK, "heavy")
	out._number.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	out.add_child(out._number)
	out.show_price(amount, false)
	return out


## Fonts can only be measured once the ticket is on the screen.
func _ready() -> void:
	_layout()


func show_price(amount: int, poor: bool) -> void:
	price = amount
	is_poor = poor
	_number.text = str(amount)
	UI._style_text(_number, [29, UI.OXBLOOD if poor else UI.INK])
	_layout()


func stamp_sold() -> void:
	is_sold = true
	size.x = SIZE.x
	_icon.hide()
	_number.text = "SOLD"
	UI._style_text(_number, [27, UI.OXBLOOD])
	_layout()


func _layout() -> void:
	var wide := _number.get_theme_font("font").get_string_size(_number.text, HORIZONTAL_ALIGNMENT_LEFT, -1, _number.get_theme_font_size("font_size")).x
	var room := Vector2(size.x - (58.0 if was > 0 and not is_sold else 0.0), size.y)
	var start := (room.x - wide - (0.0 if is_sold else 34.0)) * 0.5
	_icon.position = Vector2(start, 6)
	# Centred by its real height, which is more than the ticket's at the largest text size.
	var tall := maxf(size.y - 2, _number.get_minimum_size().y)
	_number.position = Vector2(start + (0.0 if is_sold else 34.0), (size.y - 2 - tall) * 0.5)
	_number.size = Vector2(wide + 4, tall)
	queue_redraw()


func _draw() -> void:
	var paper := UI.tone(UI.YELLOWED.lightened(0.25) if was > 0 and not is_sold else UI.PAPER)
	if is_sold:
		paper = UI.tone(UI.PUTTY_DARK.lightened(0.15))
	elif is_poor:
		paper = paper.darkened(0.12)
	draw_rect(Rect2(3, 4, size.x, size.y), Color(0, 0, 0, 0.35))
	draw_rect(Rect2(Vector2.ZERO, size), paper)
	draw_rect(Rect2(0, 0, size.x, 2), Color(1, 1, 1, 0.5))
	draw_rect(Rect2(Vector2.ZERO, size), UI.INK, false, 2.0)
	if is_sold:
		draw_rect(Rect2(Vector2(9, 5), size - Vector2(18, 10)), UI.tone(UI.OXBLOOD), false, 2.0)
		return
	if was > 0:
		_draw_old_price()


## The old price, crossed out by hand.
func _draw_old_price() -> void:
	var font := UI.font("medium")
	var size_px := UI.fs(21)
	var text := str(was)
	var wide := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size_px).x
	var at := Vector2(size.x - wide - 14, 28)
	draw_string(font, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, size_px, UI.INK_SOFT)
	draw_line(at + Vector2(-5, -3), at + Vector2(wide + 5, -11), UI.tone(UI.OXBLOOD), 3.0)
