class_name JobTicket
extends Button
## A work order for one of the three things a maintenance bay can do. The strip at the bottom is the button part;
## it is orange on the one ticket most players will want.

const SIZE := Vector2(548, 270)
const STRIP := 54.0
const PAD := 22

var _strip: PanelContainer
var _action: Label
var _why: Label
var _stamp: Stamp
var _is_primary := false


## `job`: place, title, text, icon, action (what the strip says), key, and gauge [from, to, most] or numbers (text).
static func make(job: Dictionary, on_press: Callable) -> JobTicket:
	var out := JobTicket.new()
	out.custom_minimum_size = SIZE
	for look: String in ["normal", "hover", "pressed", "disabled"]:
		var fill := {"normal": UI.PAPER, "hover": UI.PAPER.lightened(0.35), "pressed": UI.PUTTY_LIGHT, "disabled": UI.PUTTY}[look] as Color
		out.add_theme_stylebox_override(look, BevelBox.make(BevelBox.Look.RAISED, fill, 3.0, Vector2.ZERO, 8.0))
	out._build(job)
	out.mouse_entered.connect(func() -> void:
		if not out.disabled:
			Audio.play("ui_hover"))
	out.pressed.connect(on_press)
	return out


func _build(job: Dictionary) -> void:
	var col := UI.column(0)
	col.set_anchors_preset(Control.PRESET_FULL_RECT)
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	# Grows with the text size setting.
	col.minimum_size_changed.connect(func() -> void: custom_minimum_size.y = maxf(SIZE.y, col.get_combined_minimum_size().y))
	add_child(col)
	var body := UI.column(8)
	body.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var top := UI.margin(body, PAD, 16)
	top.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top.size_flags_vertical = Control.SIZE_EXPAND_FILL
	col.add_child(top)
	body.add_child(_heading(job))
	if job.has("gauge"):
		body.add_child(Gauge.make(job.gauge))
	var text := UI.label(job.text, 23, UI.INK_SOFT, "regular")
	text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	body.add_child(text)
	_strip = PanelContainer.new()
	_strip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_strip.custom_minimum_size.y = STRIP
	var line := UI.row(12)
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_action = UI.label(job.action, 27, UI.INK, "bold")
	_why = UI.label("", 23, UI.OXBLOOD, "medium")
	line.add_child(_action)
	line.add_child(_why)
	line.add_child(UI.spacer())
	line.add_child(UI.label(str(job.key), 22, Color(UI.INK, 0.6), "mono"))
	_strip.add_child(line)
	var foot := UI.margin(_strip, 8, 0)
	foot.add_theme_constant_override("margin_bottom", 8)
	foot.mouse_filter = Control.MOUSE_FILTER_IGNORE
	col.add_child(foot)
	_stamp = Stamp.new()
	_stamp.set_anchors_preset(Control.PRESET_FULL_RECT)
	_stamp.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_stamp.hide()
	add_child(_stamp)
	show_state("", false)


func _heading(job: Dictionary) -> Control:
	var head := UI.row(16)
	head.mouse_filter = Control.MOUSE_FILTER_IGNORE
	head.add_child(UI.icon_rect(job.icon, 60))
	var words := UI.column(-4)
	words.mouse_filter = Control.MOUSE_FILTER_IGNORE
	words.add_child(UI.label(job.place, 22, UI.INK_SOFT, "mono"))
	words.add_child(UI.label(job.title, 38, UI.INK, "heavy"))
	head.add_child(words)
	if job.has("numbers"):
		head.add_child(UI.spacer())
		var numbers := UI.label(job.numbers, 30, UI.INK, "bold")
		numbers.size_flags_vertical = Control.SIZE_SHRINK_END
		head.add_child(numbers)
	return head


## `why` locks the ticket and says so on its strip.
func show_state(why: String, primary: bool) -> void:
	disabled = why != ""
	focus_mode = Control.FOCUS_NONE if disabled else Control.FOCUS_ALL
	_is_primary = primary and not disabled
	_action.visible = not disabled
	_why.visible = disabled
	_why.text = why
	UI._style_text(_why, [23, UI.OXBLOOD if why != "Another night." and why != "Done." else UI.INK_SOFT])
	var fill := UI.ORANGE if _is_primary else (UI.PUTTY_DARK.lightened(0.2) if disabled else UI.PUTTY)
	_strip.add_theme_stylebox_override("panel", BevelBox.make(BevelBox.Look.FLAT if disabled else BevelBox.Look.RAISED, fill, 3.0, Vector2(18, 6)))


func stamp_done() -> void:
	_stamp.show()
	if Settings.val("reduce_motion"):
		return
	_stamp.pivot_offset = SIZE * 0.5
	_stamp.scale = Vector2(1.7, 1.7)
	_stamp.modulate.a = 0.0
	var tween := _stamp.create_tween().set_parallel()
	tween.tween_property(_stamp, "scale", Vector2.ONE, 0.11).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_IN)
	tween.tween_property(_stamp, "modulate:a", 1.0, 0.08)


## Integrity before and after, as a bar with the repaired part in green.
class Gauge extends Control:
	var from := 0
	var to := 0
	var most := 1

	static func make(values: Array) -> Gauge:
		var out := Gauge.new()
		out.from = values[0]
		out.to = values[1]
		out.most = maxi(1, values[2])
		out.custom_minimum_size = Vector2(0, 38)
		out.mouse_filter = Control.MOUSE_FILTER_IGNORE
		return out

	func _draw() -> void:
		var font := UI.font("bold")
		var size_px := UI.fs(30)
		var text := "%d" % from if from == to else "%d  to  %d" % [from, to]
		var wide := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size_px).x
		var bar := Rect2(2, 7, size.x - wide - 22, 24)
		draw_style_box(BevelBox.make(BevelBox.Look.SUNKEN, UI.GLASS, 2.0), bar.grow(2))
		var inner := bar.grow(-2)
		var had := inner.size.x * from / most
		draw_rect(Rect2(inner.position, Vector2(had, inner.size.y)), UI.tone(UI.TYPE_COLORS.exploit))
		draw_rect(Rect2(inner.position + Vector2(had, 0), Vector2(inner.size.x * (to - from) / most, inner.size.y)), UI.tone(UI.GREEN))
		for i in range(1, 10):
			draw_line(inner.position + Vector2(inner.size.x * i / 10.0, 0), inner.position + Vector2(inner.size.x * i / 10.0, inner.size.y), Color(UI.INK, 0.35), 1.0)
		draw_string(font, Vector2(size.x - wide - 2, 30), text, HORIZONTAL_ALIGNMENT_LEFT, -1, size_px, UI.INK)


## Oxblood ink, slightly crooked.
class Stamp extends Control:
	func _draw() -> void:
		var font := UI.font("display")
		var size_px := 58
		var wide := font.get_string_size("DONE", HORIZONTAL_ALIGNMENT_LEFT, -1, size_px).x
		draw_set_transform(Vector2(size.x - wide * 0.5 - 46, 74), -0.16)
		var ink := Color(UI.OXBLOOD, 0.9)
		draw_rect(Rect2(-wide * 0.5 - 16, -36, wide + 32, 72), ink, false, 5.0)
		draw_string(font, Vector2(-wide * 0.5, 21), "DONE", HORIZONTAL_ALIGNMENT_LEFT, -1, size_px, ink)
