class_name CustomerDisplay
extends PanelContainer
## The customer's side of the till: what you have, what this costs and what that leaves you with.

const IDLE := "TAKE YOUR TIME"

var _have: Label
var _cost: Label
var _left: Label
var _left_caption: Label
var _sums: Control
var _note: Label
var _shown := -1


static func make(wide: float) -> CustomerDisplay:
	var out := CustomerDisplay.new()
	out.custom_minimum_size = Vector2(wide, 0)
	out.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var box := BevelBox.make(BevelBox.Look.SUNKEN, UI.GLASS, 3.0, Vector2(18, 7))
	out.add_theme_stylebox_override("panel", box)
	var row := UI.row(26)
	out.add_child(row)
	out._have = out._figure(row, "YOU HAVE")[0]
	var sums := UI.row(26)
	sums.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	out._cost = out._figure(sums, "THIS IS")[0]
	var left: Array = out._figure(sums, "LEAVES")
	out._left = left[0]
	out._left_caption = left[1]
	out._sums = sums
	row.add_child(sums)
	out._note = UI.label(IDLE, 22, Color(UI.AMBER, 0.62), "mono")
	out._note.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	out._note.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	out._note.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	row.add_child(out._note)
	return out


func _figure(row: Control, caption: String) -> Array:
	var col := UI.column(-4)
	col.custom_minimum_size.x = 100
	var small := UI.label(caption, 19, Color(UI.AMBER, 0.7), "medium")
	var big := UI.label("0", 33, UI.AMBER, "mono")
	col.add_child(small)
	col.add_child(big)
	row.add_child(col)
	return [big, small]


## `price` below 0 means the player is not looking at anything.
func show_sum(scrap: int, price := -1, note := "") -> void:
	_count_to(scrap)
	_sums.visible = price >= 0
	_note.visible = price < 0
	_note.text = note if note != "" else IDLE
	if price < 0:
		return
	var short := scrap < price
	_cost.text = str(price)
	_left.text = str(absi(scrap - price))
	_left_caption.text = "SHORT BY" if short else "LEAVES"
	_left.add_theme_color_override("font_color", UI.ORANGE if short else UI.AMBER)
	_left_caption.add_theme_color_override("font_color", UI.ORANGE if short else Color(UI.AMBER, 0.7))


func _count_to(scrap: int) -> void:
	var from := _shown
	_shown = scrap
	if from < 0 or from == scrap or Settings.val("reduce_motion"):
		_have.text = str(scrap)
		return
	create_tween().tween_method(func(v: float) -> void: _have.text = str(roundi(v)), float(from), float(scrap), Settings.time(0.3))
