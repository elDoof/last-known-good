class_name EndingPage
extends Control
## The words of an ending, in its own medium: subtitles under a film, a tear-off calendar, or a printed card.

signal bar_moved(height: float)

enum Look { FILM, CALENDAR, CARD }

const LETTERS_PER_SECOND := 62.0
const FILM_WIDTH := 1300.0
const FILM_TOP := 64.0
const BLACK := Color("#0E0D0B")
const SHEET := Vector2(660, 700)
const CARD_SIZE := Vector2(820, 520)
const TEXT_SIZE := 27
const SHEET_HEAD := 312.0    ## Weekday, numeral and month take this much of a calendar sheet.
const DAYS := [["FRIDAY", "31", "December 1999", "nearly midnight"], ["SATURDAY", "1", "January 2000", "morning"], ["SATURDAY", "1", "January 2000", "noon"],
	["SATURDAY", "1", "January 2000", "afternoon"], ["SATURDAY", "1", "January 2000", "evening"]]

var look := Look.FILM
var bar := 0.0               ## Height of the lower film bar.
var _text: RichTextLabel
var _paper: Control          ## The sheet or card on top.
var _typing: Tween
var _pages := 0


static func make(kind: Look) -> EndingPage:
	var out := EndingPage.new()
	out.look = kind
	out.mouse_filter = Control.MOUSE_FILTER_IGNORE
	out.set_anchors_preset(Control.PRESET_FULL_RECT)
	if kind == Look.FILM:
		out._text = UI.rich("", TEXT_SIZE + 2, UI.PAPER, FILM_WIDTH)
		out._text.fit_content = true
		out.add_child(out._text)
		out.resized.connect(out._place_film)
	else:
		out.resized.connect(out._place_paper)
	return out


func is_typing() -> bool:
	return _typing != null and _typing.is_running()


## Shows a page. Typed letter by letter, unless motion is reduced.
func show_text(index: int, text: String) -> void:
	match look:
		Look.FILM: _film(text)
		Look.CALENDAR: _tear(index, text)
		Look.CARD: _deal(index, text)
	_pages += 1
	_type()


func _type() -> void:
	if _typing != null:
		_typing.kill()
	if Settings.val("reduce_motion") or not is_inside_tree():
		_text.visible_ratio = 1.0
		return
	_text.visible_ratio = 0.0
	_typing = create_tween()
	_typing.tween_interval(Settings.time(0.35))
	_typing.tween_property(_text, "visible_ratio", 1.0, Settings.time(_text.get_parsed_text().length() / LETTERS_PER_SECOND))


static func _centred(label: RichTextLabel, text: String, width: float) -> String:
	return "[center]%s[/center]" % LineBalance.apply(text, label.get_theme_font("normal_font"), label.get_theme_font_size("normal_font_size"), width - 4.0)


func finish_typing() -> void:
	if _typing != null:
		_typing.kill()
	if _text != null:
		_text.visible_ratio = 1.0


# --- Film -------------------------------------------------------------------------------------------

func _film(text: String) -> void:
	_text.text = _centred(_text, text, FILM_WIDTH)
	_text.reset_size()
	_place_film()


func _place_film() -> void:
	var wide := minf(FILM_WIDTH, size.x - 240.0)
	_text.custom_minimum_size.x = wide
	_text.size.x = wide
	var tall := _text.get_content_height()
	var wanted := maxf(210.0, tall + 104.0)
	if _pages == 0 or Settings.val("reduce_motion") or not is_inside_tree():
		_set_bar(wanted)
	else:
		create_tween().tween_method(_set_bar, bar, wanted, Settings.time(0.3)).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	_text.position = Vector2((size.x - wide) * 0.5, size.y - wanted + 34.0)


func _set_bar(height: float) -> void:
	bar = height
	bar_moved.emit(height)
	queue_redraw()


## Lets the picture have the whole window again.
func open_wide(seconds: float) -> void:
	_text.hide()
	create_tween().tween_method(_set_bar, bar, 0.0, maxf(0.01, seconds)).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)


func _draw() -> void:
	if look != Look.FILM or bar <= 0.0:
		return
	draw_rect(Rect2(0, 0, size.x, minf(FILM_TOP, bar)), BLACK)
	draw_rect(Rect2(0, size.y - bar, size.x, bar), BLACK)


# --- Calendar ---------------------------------------------------------------------------------------

## Tears off the top sheet. The next one is already underneath.
func _tear(index: int, text: String) -> void:
	var old := _paper
	var day: Array = DAYS[mini(index, DAYS.size() - 1)]
	_paper = _sheet(day, text)
	add_child(_paper)
	if old != null:
		move_child(_paper, old.get_index())
		_drop(old)
	_place_paper()


func _sheet(day: Array, text: String) -> Control:
	var out := Control.new()
	out.size = SHEET
	out.mouse_filter = Control.MOUSE_FILTER_IGNORE
	out.draw.connect(_draw_sheet.bind(out, day))
	_text = UI.rich(text, TEXT_SIZE + 1, UI.INK, SHEET.x - 76.0)
	_text.position = Vector2(38, SHEET_HEAD + 24.0)
	out.add_child(_text)
	_fit_sheet.call_deferred(out, _text)
	return out


## Large letters may need a longer sheet.
func _fit_sheet(sheet: Control, text: RichTextLabel) -> void:
	if is_instance_valid(sheet) and is_instance_valid(text):
		sheet.size.y = maxf(SHEET.y, SHEET_HEAD + text.get_content_height() + 64.0)
		sheet.queue_redraw()
		_place_paper()


## Weekday, a numeral that can be read from across the room, and the time of day.
func _draw_sheet(on: Control, day: Array) -> void:
	var ink := UI.OXBLOOD if day[0] == "SATURDAY" else UI.GRAPHITE
	for i in 4:
		on.draw_rect(Rect2(Vector2(9 - i * 3, 14 - i * 4), on.size), UI.INK if i == 0 else UI.PUTTY_DARK.lerp(UI.PAPER, i * 0.25))
	on.draw_rect(Rect2(Vector2.ZERO, on.size), UI.PAPER)
	on.draw_rect(Rect2(0, 0, on.size.x, 104), ink)
	on.draw_rect(Rect2(0, 108, on.size.x, 4), ink)
	on.draw_rect(Rect2(0, -16, on.size.x, 28), UI.PUTTY_DARK.darkened(0.45))
	for x: float in [0.16, 0.84]:
		on.draw_circle(Vector2(on.size.x * x, -2), 8, UI.INK)
	var big := UI.font("display")
	on.draw_string(big, Vector2(34, 82), day[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 64, UI.PAPER)
	on.draw_string(big, Vector2(34, 286), day[1], HORIZONTAL_ALIGNMENT_LEFT, -1, 200, ink)
	on.draw_string(UI.font("heavy"), Vector2(0, 202), day[2], HORIZONTAL_ALIGNMENT_RIGHT, on.size.x - 38.0, 40, UI.INK)
	on.draw_string(UI.font("italic"), Vector2(0, 250), day[3], HORIZONTAL_ALIGNMENT_RIGHT, on.size.x - 38.0, 32, UI.INK_SOFT)
	on.draw_rect(Rect2(38, SHEET_HEAD, on.size.x - 76.0, 2), UI.PUTTY_DARK)
	on.draw_rect(Rect2(Vector2.ZERO, on.size), Color(UI.INK, 0.7), false, 2.0)


func _drop(old: Control) -> void:
	Audio.play("card_store", 0.8)
	if Settings.val("reduce_motion"):
		old.queue_free()
		return
	old.pivot_offset = Vector2(SHEET.x * 0.9, 0)
	var tween := create_tween().set_parallel()
	tween.tween_property(old, "rotation", -0.55, Settings.time(0.55)).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tween.tween_property(old, "position:y", size.y + 260.0, Settings.time(0.6)).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tween.tween_property(old, "position:x", old.position.x - 120.0, Settings.time(0.6))
	tween.chain().tween_callback(old.queue_free)


# --- Card -------------------------------------------------------------------------------------------

## Puts the next card on the pile.
func _deal(index: int, text: String) -> void:
	_paper = _card(text)
	_paper.rotation_degrees = [-1.4, 1.1, -0.6, 1.6, -0.9][index % 5]
	add_child(_paper)
	_place_paper()
	Audio.play("card_pick", 0.8)
	if Settings.val("reduce_motion") or not is_inside_tree():
		return
	var rest := _paper.position
	_paper.position = rest + Vector2(90, 900)
	create_tween().tween_property(_paper, "position", rest, Settings.time(0.34)).set_trans(Tween.TRANS_QUART).set_ease(Tween.EASE_OUT)


func _card(text: String) -> Control:
	var out := Control.new()
	out.size = CARD_SIZE
	out.pivot_offset = CARD_SIZE * 0.5
	out.mouse_filter = Control.MOUSE_FILTER_IGNORE
	out.draw.connect(_draw_card.bind(out))
	_text = UI.rich("", TEXT_SIZE + 4, Color("#2C2118"), CARD_SIZE.x - 170.0)
	_text.text = _centred(_text, text, CARD_SIZE.x - 170.0)
	_text.fit_content = true
	_text.position = Vector2(85, maxf(84.0, (CARD_SIZE.y - _text.get_content_height()) * 0.5))
	out.add_child(_text)
	_centre.call_deferred(_text)
	return out


func _centre(text: RichTextLabel) -> void:
	if is_instance_valid(text):
		text.position.y = maxf(76.0, (CARD_SIZE.y - text.get_content_height()) * 0.5)


## Letterpress: a thick rule, a thin rule and a turned corner in each corner.
func _draw_card(on: Control) -> void:
	var ink := Color("#4A3A2A")
	on.draw_rect(Rect2(Vector2(10, 14), CARD_SIZE), Color(0.08, 0.05, 0.03, 0.5))
	on.draw_rect(Rect2(Vector2.ZERO, CARD_SIZE), Color("#EFE3C6"))
	on.draw_rect(Rect2(Vector2.ZERO, CARD_SIZE).grow(-3), Color("#FBF3DC"), false, 3.0)
	var frame := Rect2(Vector2.ZERO, CARD_SIZE).grow(-24)
	on.draw_rect(frame, ink, false, 5.0)
	on.draw_rect(frame.grow(-10), ink, false, 1.6)
	for corner: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]:
		var at := frame.position + frame.size * corner
		var way := Vector2(1, 1) - corner * 2.0
		on.draw_rect(Rect2(at - Vector2(14, 14) + way * 8.0, Vector2(28, 28)), Color("#EFE3C6"))
		for ring in 3:
			on.draw_arc(at + way * 10.0, 6.0 + ring * 7.0, 0, TAU, 28, ink, 1.8, true)
	for side: float in [44.0, CARD_SIZE.y - 44.0]:
		var middle := Vector2(CARD_SIZE.x * 0.5, side)
		on.draw_colored_polygon(PackedVector2Array([middle + Vector2(-46, 0), middle + Vector2(0, -4), middle + Vector2(46, 0), middle + Vector2(0, 4)]), ink)
		on.draw_circle(middle, 6.0, ink)


func _place_paper() -> void:
	if _paper == null:
		return
	if look == Look.CALENDAR:
		_paper.position = Vector2(maxf(90.0, size.x * 0.075), (size.y - _paper.size.y) * 0.5 + 6.0)
	else:
		_paper.position = Vector2(size.x - CARD_SIZE.x - maxf(90.0, size.x * 0.07), (size.y - CARD_SIZE.y) * 0.5 - 20.0)


## Clears the words away for the title.
func put_away() -> void:
	finish_typing()
	if look == Look.FILM:
		_text.hide()
		return
	for child: Control in get_children():
		child.hide()
