class_name StatsWindow
extends RefCounted
## Performance: headline figures, a graph of recent scores, a printed statement and the run history.

const HISTORY_WIDE := 540.0
const GRAPH_TALL := 232.0
## Heading: [[label, statistic], ...]. Printed in this order.
const SECTIONS := {
	"Work": [["Fights won", "fights"], ["Elites", "elites"], ["Bosses", "bosses"], ["Fights without a scratch", "perfect_fights"], ["Turns taken", "turns"]],
	"Damage": [["Dealt", "damage"], ["Hardest single hit", "max_hit"], ["Infection handed out", "infection_applied"], ["Hits that found nobody in", "hits_phased"]],
	"Cards": [["Played", "cards_played"], ["Tasks started", "tasks_started"], ["Saved to Storage", "cards_stored"], ["Deleted", "cards_deleted"], ["Corrupted", "cards_corrupted"], ["Glitches", "glitches"]],
	"Running costs": [["Overclocks", "overclocks"], ["Overheats", "overheats"], ["Scrap earned", "scrap_earned"]],
}


static func open() -> OsWindow:
	Content.ensure()
	var win := Apps.window("PERFORMANCE", Vector2(Apps.roomy(1500), 900), "ui/app_stats")
	win.body.add_child(_figures())
	var row := UI.row(16)
	row.size_flags_vertical = Control.SIZE_EXPAND_FILL
	win.body.add_child(row)
	var left := UI.column(12)
	left.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(left)
	left.add_child(_graph())
	var well := UI.panel("sunken")
	well.size_flags_vertical = Control.SIZE_EXPAND_FILL
	left.add_child(well)
	Apps.scroll_column(well, 0, true).add_child(_statement())
	row.add_child(_history())
	return Apps.present(win, "stats")


static func _figures() -> Control:
	var runs := Profile.stat("runs")
	var won := Profile.stat("runs_won")
	var best: int = Profile.history.reduce(func(most: int, run: Dictionary) -> int: return maxi(most, int(run.score)), 0)
	var fastest := Profile.stat("fastest_win")
	var row := UI.row(12)
	for spec: Array in [[str(runs), "Runs"], [str(won), "Won"], ["%d%%" % roundi(100.0 * won / runs) if runs > 0 else "-", "Success rate"],
			[RankTrack.grouped(best) if best > 0 else "-", "Best score" if Profile.history.size() < Profile.HISTORY_LIMIT else "Best of the last %d" % Profile.HISTORY_LIMIT],
			[RunRecord.time_text(fastest) if fastest > 0 else "-", "Fastest win"]]:
		var plate := Apps.figure(spec[0], spec[1])
		plate.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(plate)
	return row


static func _graph() -> Control:
	var glass := UI.panel("glass")
	var column := UI.column(2)
	glass.add_child(column)
	var ink := UI.PUTTY_DARK.lightened(0.25)
	var head := UI.row(18)
	column.add_child(head)
	head.add_child(UI.label("SCORE PER RUN", 22, UI.AMBER, "mono"))
	head.add_child(UI.spacer())
	if Profile.history.is_empty():
		column.add_child(UI.label("No signal. It needs a finished run to measure.", 22, ink))
		return glass
	for is_won: bool in [true, false]:
		var key := UI.row(8)
		var swatch := ColorRect.new()
		swatch.color = ScoreGraph.bar_color(is_won)
		swatch.custom_minimum_size = Vector2(14, 14)
		swatch.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		key.add_child(swatch)
		key.add_child(UI.label("Won" if is_won else "Stopped", 19, ink))
		head.add_child(key)
	var graph := ScoreGraph.make(Profile.history)
	graph.custom_minimum_size.y = GRAPH_TALL
	graph.picked.connect(RunRecord.open)
	column.add_child(graph)
	return glass


# --- The printed statement ------------------------------------------------------------------------------

static func _statement() -> Control:
	var sheet := Printout.make(58, 24)
	sheet.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var columns := UI.row(48)
	sheet.add_child(columns)
	var halves: Array = [UI.column(4), UI.column(4)]
	for half: VBoxContainer in halves:
		half.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		half.size_flags_stretch_ratio = 1.0
		columns.add_child(half)
	var place := 0
	for title: String in SECTIONS:
		_section(halves[place % 2], title, SECTIONS[title].map(func(pair: Array) -> Array: return [pair[0], RankTrack.grouped(Profile.stat(pair[1]))]))
		place += 1
	_section(halves[0], "Seen so far", [["Cards", _share("cards", Content.cards)], ["Hardware", _share("hardware", Content.hardware_defs)],
		["Machines", _share("enemies", Content.enemies)], ["Events", _share("events", Content.events)], ["Files", _share("lore", Content.lore)]])
	_section(halves[1], "Your machines", Content.characters.keys().map(func(id: String) -> Array:
		return [RunRecord.machine_name(id), "rank %d, %d won" % [Profile.rank(id), Profile.stat("won_" + id)] if Profile.is_unlocked(id) else "not delivered yet"]))
	return sheet


static func _share(kind: String, all: Dictionary) -> String:
	var found: int = Profile.seen[kind].keys().filter(func(id: String) -> bool: return all.has(id)).size()
	return "%d of %d" % [found, all.size()]


static func _section(into: VBoxContainer, title: String, lines: Array) -> void:
	if into.get_child_count() > 0:
		into.add_child(UI.spacer(12))
	into.add_child(UI.label(title.to_upper(), 22, UI.INK, "mono"))
	for entry: Array in lines:
		into.add_child(RunRecord.line(entry[0], entry[1], 21))


# --- Run history -----------------------------------------------------------------------------------------

static func _history() -> Control:
	var column := UI.column(8)
	column.custom_minimum_size.x = Apps.roomy(HISTORY_WIDE)
	column.add_child(UI.label("Run history", 26, UI.INK, "bold"))
	var well := UI.panel("sunken")
	well.size_flags_vertical = Control.SIZE_EXPAND_FILL
	column.add_child(well)
	var list := Apps.scroll_column(well, 6)
	for run: Dictionary in Profile.history:
		list.add_child(_entry(run))
	if Profile.history.is_empty():
		var note := UI.label("Nothing on file. Every run you finish is written down here, whichever way it finishes.", 22, UI.INK_SOFT)
		note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		list.add_child(note)
		list.add_child(UI.button("Find the fault", Apps.launch.bind("run"), "primary", "ui/app_run"))
	return column


static func _entry(run: Dictionary) -> Button:
	var row := UI.row(14)
	row.add_child(UI.icon_rect("ui/check" if run.won else "ui/cross", 28))
	var words := UI.column(0)
	words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var title := UI.label(RunRecord.result(run), 22, UI.INK, "bold")
	title.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	words.add_child(title)
	words.add_child(UI.label("%s%s, act %d, %d stops, %s" % ["Daily Job: " if str(run.daily) != "" else "", RunRecord.machine_name(run.character), int(run.act), int(run.floor), RunRecord.date_text(run.date)], 19, UI.INK_SOFT))
	row.add_child(words)
	row.add_child(UI.label(RankTrack.grouped(int(run.score)), 22, UI.INK, "mono"))
	return Apps.list_button(row, RunRecord.open.bind(run))
