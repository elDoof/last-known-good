class_name RunRecord
extends RefCounted
## One finished run from the history, as a job report on tractor-feed paper.

const MONTHS := ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
const PORTRAIT := Vector2(250, 330)


static func date_text(iso: String) -> String:
	var parts := iso.split("-")
	if parts.size() != 3:
		return iso
	return "%d %s %s" % [parts[2].to_int(), MONTHS[clampi(parts[1].to_int() - 1, 0, 11)], parts[0]]


static func time_text(seconds: int) -> String:
	if seconds < 3600:
		return "%d min" % maxi(1, seconds / 60)
	return "%d h %02d min" % [seconds / 3600, seconds / 60 % 60]


static func machine_name(id: String) -> String:
	return Content.character(id).name if Content.characters.has(id) else id.to_upper()


static func region_name(id: String) -> String:
	return str(Content.region(id).name).capitalize() if Content.regions.has(id) else "Somewhere"


static func result(run: Dictionary) -> String:
	if run.won:
		return "Won. Ending: %s" % Content.story.endings.get(run.ending, {}).get("title", "not recorded")
	if str(run.killer) == "abandoned":
		return "Switched off by the operator"
	return "Stopped by %s" % DeskText.killer_name(str(run.killer))


static func headline(run: Dictionary) -> String:
	return "%s: %s" % [machine_name(run.character), "won" if run.won else "stopped"]


static func open(run: Dictionary) -> OsWindow:
	var win := Apps.window("RUN RECORD", Vector2(880, 0), "ui/app_stats")
	var sheet := Printout.make(62, 26)
	win.body.add_child(sheet)
	var row := UI.row(26)
	sheet.add_child(row)
	var frame := UI.panel("glass")
	frame.add_theme_stylebox_override("panel", BevelBox.make(BevelBox.Look.SUNKEN, UI.GLASS, 3.0, Vector2(4, 4)))
	var picture := MachineStudio.portrait(run.character, false)
	picture.custom_minimum_size = PORTRAIT
	frame.add_child(picture)
	frame.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	row.add_child(frame)
	var facts := UI.column(5)
	facts.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(facts)
	facts.add_child(UI.label(machine_name(run.character), 34, UI.INK, "display"))
	var verdict := UI.label(result(run), 25, UI.INK if run.won else UI.OXBLOOD, "bold")
	verdict.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	facts.add_child(verdict)
	facts.add_child(UI.spacer(6))
	for fact: Array in _facts(run):
		facts.add_child(line(fact[0], fact[1]))
	_buttons(win, run)
	return win.open_modal()


static func _facts(run: Dictionary) -> Array:
	var out := [["Score", RankTrack.grouped(int(run.score))], ["Got as far as", "Act %d, %s" % [int(run.act), region_name(run.region)]],
		["Stops made", str(int(run.floor))], ["Cards in the deck", str(int(run.deck))], ["Time at the desk", time_text(int(run.seconds))],
		["Deprecation Level", str(int(run.level))], ["Date", date_text(run.date)], ["Seed", str(run.seed)]]
	if str(run.daily) != "":
		out.append(["Daily Job", date_text(run.daily)])
	return out


static func _buttons(win: OsWindow, run: Dictionary) -> void:
	var row := UI.row(12)
	row.alignment = BoxContainer.ALIGNMENT_END
	row.add_child(UI.button("Copy seed", func() -> void:
		DisplayServer.clipboard_set(str(run.seed))
		Game.main.toast("Seed copied", "%s. The same seed deals the same job." % run.seed)))
	row.add_child(UI.button("Close", win.close_window, "primary"))
	win.body.add_child(row)


## A printed line: words, a row of dots, a figure.
static func line(words: String, value: String, size := 22) -> HBoxContainer:
	var row := UI.row(8)
	row.add_child(UI.label(words, size))
	var dots := Control.new()
	dots.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	dots.custom_minimum_size.x = 20
	dots.mouse_filter = Control.MOUSE_FILTER_IGNORE
	dots.draw.connect(func() -> void:
		var y := dots.size.y * 0.5 + 6.0
		dots.draw_dashed_line(Vector2(0, y), Vector2(dots.size.x, y), Color(UI.INK, 0.45), 2.0, 2.0))
	row.add_child(dots)
	row.add_child(UI.label(value, size, UI.INK, "bold"))
	return row
