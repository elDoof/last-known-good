class_name RankTrack
extends VBoxContainer
## A machine's service record: points towards the next rank, and the seven cards its ranks add to the pool.

signal peek(card: String, from: Control)
signal unpeek

const GAP := 6.0
const BAR := 16.0

var character := ""
var points := 0
var _cards: Array = []
var _art: Array = []  ## Held here because a drawn texture has to outlive the drawing.
var _slots: Array[Button] = []
var _bar: Control
var _rank: Label
var _next: Label


static func make(id: String, xp: int, width: float, slot_height := 48.0) -> RankTrack:
	var out := RankTrack.new()
	out.character = id
	out._cards = Profile.unlock_track(id)
	out._art = out._cards.map(func(card: String) -> Texture2D: return CardFace.art_for(card))
	out.custom_minimum_size.x = width
	out.add_theme_constant_override("separation", 5)
	out._build(width, slot_height)
	out.set_points(xp)
	return out


static func rank_at(xp: int) -> int:
	return Profile.RANK_XP.filter(func(need: int) -> bool: return xp >= need).size()


## 12345 as "12,345".
static func grouped(n: int) -> String:
	var digits := str(absi(n))
	var out := ""
	for i in digits.length():
		if i > 0 and (digits.length() - i) % 3 == 0:
			out += ","
		out += digits[i]
	return ("-" if n < 0 else "") + out


func _build(width: float, slot_height: float) -> void:
	var head := UI.row(10)
	_rank = UI.label("", 26, UI.INK, "bold")
	head.add_child(_rank)
	head.add_child(UI.spacer())
	_next = UI.label("", 21, UI.INK_SOFT)
	_next.size_flags_vertical = Control.SIZE_SHRINK_END
	head.add_child(_next)
	add_child(head)
	_bar = Control.new()
	_bar.custom_minimum_size = Vector2(width, BAR)
	_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_bar.draw.connect(_draw_bar)
	add_child(_bar)
	var row := UI.row(int(GAP))
	for i in _cards.size():
		var slot := _slot(i)
		slot.custom_minimum_size = Vector2(0, slot_height)
		slot.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(slot)
		_slots.append(slot)
	add_child(row)


func set_points(xp: int) -> void:
	var before := rank_at(points)
	points = xp
	var rank := rank_at(xp)
	_rank.text = "Rank %d" % rank
	var goals: Array = Profile.RANK_XP
	_next.text = "%s points. %s more for rank %d" % [grouped(xp), grouped(int(goals[rank]) - xp), rank + 1] if rank < goals.size() else "%s points. Nothing left to prove" % grouped(xp)
	_bar.queue_redraw()
	if before != rank or not is_inside_tree():
		for slot in _slots:
			slot.queue_redraw()


func _slot(i: int) -> Button:
	var out := Button.new()
	for box: String in ["normal", "hover", "pressed", "disabled", "hover_pressed"]:
		out.add_theme_stylebox_override(box, StyleBoxEmpty.new())
	out.draw.connect(_draw_slot.bind(out, i))
	var open := func() -> void:
		if _is_open(i):
			peek.emit(_cards[i], out)
		elif Game.main != null:
			Game.main.tips.open(out, _locked_tip(i))
		out.queue_redraw()
	var close := func() -> void:
		unpeek.emit()
		if Game.main != null:
			Game.main.tips.close(out)
	out.mouse_entered.connect(open)
	out.focus_entered.connect(open)
	out.mouse_exited.connect(close)
	out.focus_exited.connect(close)
	out.tree_exiting.connect(close)
	return out


func _is_open(i: int) -> bool:
	return i < rank_at(points)


func _locked_tip(i: int) -> Array:
	var def := Content.card(_cards[i])
	return Tips.simple("Rank %d" % (i + 1), "Adds %s %s %s to what you can find, and one new part.\n%s more points." % [
		"an" if def.rarity == "uncommon" else "a", def.rarity, def.type, grouped(int(Profile.RANK_XP[i]) - points)], "ui/lock")


# --- Drawing ----------------------------------------------------------------------------------------

func _segment(i: int) -> Rect2:
	var wide := (_bar.size.x - GAP * (_cards.size() - 1)) / _cards.size()
	return Rect2(i * (wide + GAP), 0, wide, BAR)


## One window per rank, so the distance to the next one is always readable.
func _draw_bar() -> void:
	for i in _cards.size():
		var box := _segment(i)
		var from := int(Profile.RANK_XP[i - 1]) if i > 0 else 0
		var share := clampf(float(points - from) / float(int(Profile.RANK_XP[i]) - from), 0.0, 1.0)
		_bar.draw_rect(box, UI.INK)
		_bar.draw_rect(box.grow(-2), UI.GLASS)
		var fill := box.grow(-4)
		fill.size.x *= share
		if share > 0.0:
			_bar.draw_rect(fill, UI.AMBER)


func _draw_slot(slot: Button, i: int) -> void:
	var box := Rect2(Vector2.ZERO, slot.size)
	var def := Content.card(_cards[i])
	var is_hot := slot.is_hovered() or slot.has_focus()
	if not _is_open(i):
		slot.draw_rect(box, UI.INK if is_hot else UI.PUTTY_DARK.darkened(0.25))
		slot.draw_rect(box.grow(-2), UI.PUTTY.darkened(0.16))
		var lock := 22.0
		slot.draw_texture_rect(UI.icon("ui/lock"), Rect2(box.get_center() - Vector2(lock, lock) * 0.5, Vector2(lock, lock)), false, Color(1, 1, 1, 0.75))
		return
	slot.draw_rect(box, UI.INK)
	slot.draw_rect(box.grow(-2), UI.TYPE_COLORS.get(def.type, UI.PUTTY_DARK))
	var picture: Texture2D = _art[i]
	if picture == null:
		var mark := minf(28.0, box.size.y - 12.0)
		slot.draw_texture_rect(UI.icon("ui/type_" + def.type), Rect2(box.get_center() - Vector2(mark, mark) * 0.5, Vector2(mark, mark)), false, UI.PUTTY_LIGHT)
	else:
		slot.draw_texture_rect_region(picture, box.grow(-5), _cover(picture.get_size(), box.grow(-5).size))
	if is_hot:
		slot.draw_rect(box.grow(-2), UI.AMBER, false, 3.0)


## The part of a picture that fills a frame of another shape.
static func _cover(picture: Vector2, frame: Vector2) -> Rect2:
	var grow := maxf(frame.x / picture.x, frame.y / picture.y)
	var taken := frame / grow
	return Rect2((picture - taken) * 0.5, taken)
