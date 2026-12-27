class_name CertificatesWindow
extends RefCounted
## Achievements as certificates from Personnel. Undisclosed ones are blacked out until they are earned.

const CELL := Vector2(330, 184)
const EDGES := 76.0  ## Scroll bar and padding around the grid.
const GAP := 12
const FILTERS := [["", "All"], ["yes", "Awarded"], ["no", "Not yet"]]

var _grid: GridContainer
var _filter := ""


static func open() -> OsWindow:
	return Apps.present(CertificatesWindow.new()._build(), "certificates")


static func is_awarded(entry: Dictionary) -> bool:
	return Profile.achievements.has(entry.id)


static func is_secret(entry: Dictionary) -> bool:
	return entry.get("hidden", false) and not is_awarded(entry)


## [have, need] for a certificate that counts something, or [] when it is all or nothing.
static func progress(entry: Dictionary) -> Array:
	if not entry.has("stat") or int(entry.get("gte", 1)) <= 1:
		return []
	return [mini(Profile.stat(entry.stat), int(entry.gte)), int(entry.gte)]


func _build() -> OsWindow:
	Content.ensure()
	var win := Apps.window("CERTIFICATES", Vector2(Apps.roomy(1480), 900), "ui/app_certificates")
	win.set_meta("owner", self)
	win.body.add_child(_head())
	var well := UI.panel("sunken")
	well.size_flags_vertical = Control.SIZE_EXPAND_FILL
	win.body.add_child(well)
	var column := Apps.scroll_column(well, 0)
	_grid = GridContainer.new()
	_grid.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	for axis: String in ["h_separation", "v_separation"]:
		_grid.add_theme_constant_override(axis, GAP)
	column.add_child(_grid)
	(well as Control).resized.connect(_fit.bind(well))
	_fill()
	return win


func _head() -> Control:
	var row := UI.row(18)
	var awarded := Content.achievements.filter(is_awarded).size()
	row.add_child(Apps.figure("%d of %d" % [awarded, Content.achievements.size()], "Awarded", 220))
	var words := UI.label(_remark(awarded), 22, UI.INK_SOFT)
	words.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	words.custom_minimum_size.x = 480  # Without it the first layout wraps every letter and the window grows.
	words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	words.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(words)
	var filter := ChoiceRow.make(FILTERS, _filter)
	filter.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	filter.chosen.connect(func(value: Variant) -> void:
		_filter = value
		_fill())
	row.add_child(filter)
	return row


static func _remark(awarded: int) -> String:
	if awarded == 0:
		return "None so far. Personnel has the frame ready."
	if awarded == Content.achievements.size():
		return "All of them. Personnel has run out of wall."
	return "Awarded by Personnel for work above, below and beside the call of duty. Suitable for framing."


static func _cell() -> Vector2:
	return Vector2(Apps.roomy(CELL.x), Apps.roomy(CELL.y))


func _fit(well: Control) -> void:
	_grid.columns = maxi(1, int((well.size.x - EDGES + GAP) / (_cell().x + GAP)))


func _fill() -> void:
	UI.clear(_grid)
	var entries := Content.achievements.filter(func(e: Dictionary) -> bool: return _filter == "" or is_awarded(e) == (_filter == "yes"))
	# Newest first, then the ones in progress, the furthest along in front, then the blacked out ones.
	var keyed := entries.map(func(e: Dictionary) -> Array: return [_rank_of(e), e])
	keyed.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0])
	for pair: Array in keyed:
		_grid.add_child(_certificate(pair[1]))
	if entries.is_empty():
		_grid.add_child(UI.label("Nothing in this drawer.", 22, UI.INK_SOFT))


static func _rank_of(entry: Dictionary) -> float:
	if is_awarded(entry):
		return 1e6 + Time.get_unix_time_from_datetime_string(str(Profile.achievements[entry.id])) / 1e4
	if is_secret(entry):
		return -1.0
	var steps := progress(entry)
	return 0.0 if steps.is_empty() else float(steps[0]) / float(steps[1])


func _certificate(entry: Dictionary) -> Button:
	var button := Button.new()
	button.custom_minimum_size = _cell()
	button.clip_contents = true
	Apps.skin(button, BevelBox.make(BevelBox.Look.FLAT, UI.PAPER, 0.0, Vector2.ZERO, 4.0), BevelBox.make(BevelBox.Look.FLAT, UI.AMBER, 0.0, Vector2.ZERO, 6.0))
	var paper := CertificatePaper.make(is_awarded(entry), 27.0, Vector2(-50, -62), 7.0)
	button.add_child(paper)
	button.mouse_entered.connect(func() -> void: Audio.play("ui_hover"))
	button.pressed.connect(_open.bind(entry))
	var column := UI.column(2)
	column.set_anchors_preset(Control.PRESET_FULL_RECT)
	column.offset_left = 26
	column.offset_top = 22
	column.offset_right = -24
	column.offset_bottom = -20
	column.mouse_filter = Control.MOUSE_FILTER_IGNORE
	button.add_child(column)
	if is_secret(entry):
		_blacked_out(column, entry)
		return button
	var ink := UI.INK if is_awarded(entry) else UI.INK_SOFT
	column.add_child(Apps.wrapped(entry.name, 23, ink, "bold", _cell().x - 50))
	column.add_child(Apps.wrapped(entry.desc, 19, UI.INK_SOFT, "regular", _cell().x - 118))
	column.add_child(UI.spacer())
	if is_awarded(entry):
		column.add_child(UI.label(RunRecord.date_text(Profile.achievements[entry.id]), 19, UI.SOLDER, "bold"))
	elif not progress(entry).is_empty():
		column.add_child(_meter(progress(entry)))
	return button


static func _blacked_out(column: VBoxContainer, entry: Dictionary) -> void:
	column.add_theme_constant_override("separation", 9)
	column.add_child(RedactedCard.bar(str(entry.name).length() * 11.0))
	column.add_child(RedactedCard.bar(str(entry.desc).length() * 5.0))
	column.add_child(UI.spacer())
	column.add_child(UI.label("Not disclosed", 19, UI.INK_SOFT, "medium"))


static func _meter(steps: Array) -> Control:
	var row := UI.row(10)
	var track := Control.new()
	track.custom_minimum_size = Vector2(120, 14)
	track.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	track.mouse_filter = Control.MOUSE_FILTER_IGNORE
	track.draw.connect(func() -> void:
		var box := Rect2(Vector2.ZERO, track.size)
		track.draw_rect(box, UI.PUTTY_DARK)
		track.draw_rect(Rect2(Vector2.ZERO, Vector2(box.size.x * float(steps[0]) / float(steps[1]), box.size.y)), UI.SOLDER)
		track.draw_rect(box, UI.INK, false, 1.0))
	row.add_child(track)
	row.add_child(UI.label("%s of %s" % [RankTrack.grouped(steps[0]), RankTrack.grouped(steps[1])], 19, UI.INK_SOFT, "medium"))
	return row


func _open(entry: Dictionary) -> void:
	if is_awarded(entry):
		Audio.play("ui_click")
		CertificateFrame.open(entry)
	elif is_secret(entry):
		Audio.play("ui_error")
		Game.main.toast("Not disclosed", "Personnel says that you will know it when you have done it.")
	else:
		Audio.play("ui_error")
		Game.main.toast(entry.name, "Not awarded yet. %s" % entry.desc)
