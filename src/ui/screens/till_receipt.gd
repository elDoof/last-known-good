class_name TillReceipt
extends Control
## What the Vendor says, printed on a receipt that climbs out of the till. The next one tears this one off.
## The bottom edge of this control is the slot; everything below it is still inside the machine.

const PAPER_WIDTH := 272.0
const PAD := 15.0
const TEXT_SIZE := 24
const HEAD_SIZE := 22
const LINE := 0.055          ## Seconds the printer needs for one line.
const LINE_HEIGHT := 14.0
const TOOTH := 8.0

var _sheet: Sheet


func _init() -> void:
	clip_contents = true
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	size = Vector2(PAPER_WIDTH + 12, 360)


## Prints a line, with what was bought above it. Returns how many seconds the printer is busy.
func print_out(text: String, item := "", price := 0) -> float:
	if is_instance_valid(_sheet):
		_tear(_sheet)
	_sheet = Sheet.new()
	_sheet.fill(text, item, price)
	_sheet.position = Vector2(4, size.y)
	add_child(_sheet)
	var top := size.y - _sheet.size.y
	if Settings.val("reduce_motion"):
		_sheet.position.y = top
		return 0.3
	var steps := ceili(_sheet.size.y / LINE_HEIGHT)
	var tween := _sheet.create_tween()
	for step in steps:
		tween.tween_callback(_feed.bind(_sheet, minf(_sheet.size.y, (step + 1) * LINE_HEIGHT), step))
		tween.tween_interval(LINE if step % 2 else LINE * 0.45)
	return steps * LINE * 0.75


func _feed(sheet: Sheet, out: float, step: int) -> void:
	sheet.position.y = size.y - out
	if step % 2 == 0:
		Audio.play("ui_type", randf_range(0.7, 0.8), -11.0)


func _tear(sheet: Sheet) -> void:
	if Settings.val("reduce_motion"):
		sheet.queue_free()
		return
	Audio.play("card_draw", 1.3, -9.0)
	var tween := sheet.create_tween().set_parallel()
	tween.tween_property(sheet, "position", sheet.position + Vector2(-26, -52), 0.16).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tween.tween_property(sheet, "rotation", -0.12, 0.16)
	tween.tween_property(sheet, "modulate:a", 0.0, 0.16)
	tween.chain().tween_callback(sheet.queue_free)


class Sheet extends Control:
	var _rule := 0.0   ## Height of the dashed line under what was bought, or 0.

	func fill(text: String, item: String, price: int) -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		var wide := PAPER_WIDTH - PAD * 2.0
		var y := TOOTH + 8.0
		if item != "":
			var tall := _write(item, Rect2(PAD, y, wide - 58, 0), HEAD_SIZE, "medium")
			var cost := UI.label(str(price), HEAD_SIZE, UI.INK, "bold")
			cost.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
			cost.position = Vector2(PAD + wide - 54, y)
			cost.size = Vector2(54, 0)
			add_child(cost)
			y += tall + 7
			_rule = y
			y += 8
		y += _write(text, Rect2(PAD, y, wide, 0), TEXT_SIZE, "regular")
		size = Vector2(PAPER_WIDTH, y + 16)

	func _write(text: String, rect: Rect2, size_px: int, weight: String) -> float:
		var out := UI.label(text, size_px, UI.INK, weight)
		out.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		out.add_theme_constant_override("line_spacing", 0)
		out.position = rect.position
		var tall := UI.font(weight).get_multiline_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, rect.size.x, UI.fs(size_px)).y
		out.size = Vector2(rect.size.x, tall)
		add_child(out)
		return tall

	func _draw() -> void:
		var shape := PackedVector2Array([Vector2(size.x, size.y), Vector2(0, size.y)])
		var teeth := int(size.x / TOOTH)
		for i in teeth + 1:
			shape.append(Vector2(i * TOOTH, TOOTH if i % 2 else 2.0))
		var shadow := PackedVector2Array()
		for point in shape:
			shadow.append(point + Vector2(5, 4))
		draw_colored_polygon(shadow, Color(0, 0, 0, 0.3))
		draw_colored_polygon(shape, UI.tone(UI.PAPER))
		# The curl where it leaves the printer.
		for i in 5:
			draw_rect(Rect2(0, size.y - 4 - i * 4, size.x, 4), Color(UI.INK, 0.2 - i * 0.04))
		if _rule > 0.0:
			var x := PAD
			while x < size.x - PAD:
				draw_line(Vector2(x, _rule), Vector2(x + 6, _rule), UI.INK_SOFT, 1.5)
				x += 11.0
		draw_line(Vector2(0, TOOTH), Vector2(0, size.y), Color(UI.INK, 0.45), 2.0)
		draw_line(Vector2(size.x - 1, TOOTH), Vector2(size.x - 1, size.y), Color(UI.INK, 0.45), 2.0)
