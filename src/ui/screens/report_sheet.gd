class_name ReportSheet
extends Printout
## The performance report on continuous paper: what happened, how it went, what it was worth, and what it was made of.

signal deck_requested

const WIDTH := 1236.0
const PAD_X := 62
const COLUMN := 344.0
const GAP := 34
const LINE := 21                ## Text size of the lists.
const DECK_LINES := 7
const PARTS_SHOWN := 15
const PART := 38.0
const HEAD_HEIGHT := 142.0

var run: RunState
var won := false
var ending := ""
var result := {}
var track: RankTrack
var stamp: RubberStamp
var deck_button: Button


static func build(data: Dictionary) -> ReportSheet:
	var out := ReportSheet.new()
	out.run = data.run
	out.won = bool(data.get("won", false))
	out.ending = str(data.get("ending", ""))
	out.result = data.get("result", {})
	for side: String in ["left", "right"]:
		out.add_theme_constant_override("margin_" + side, PAD_X)
	out.add_theme_constant_override("margin_top", 24)
	out.add_theme_constant_override("margin_bottom", 26)
	out.custom_minimum_size.x = WIDTH
	out.paper = UI.tone(UI.PAPER)
	out._fill()
	return out


func inner() -> float:
	return WIDTH - PAD_X * 2.0


func _fill() -> void:
	var col := UI.column(12)
	add_child(col)
	_head(col)
	col.add_child(_title("ROUTE, WITH INTEGRITY AT EACH STOP"))
	col.add_child(ReportRoute.make(run, won))
	var columns := UI.row(GAP)
	columns.add_child(_figures())
	columns.add_child(_points())
	columns.add_child(_contents())
	col.add_child(columns)
	col.add_child(_title("SERVICE RECORD OF " + str(Content.character(run.character).name)))
	track = RankTrack.make(run.character, int(result.get("xp", 0)) - int(result.get("score", 0)), inner(), 46.0)
	col.add_child(track)


static func _title(text: String) -> Label:
	return UI.label(text, 22, UI.INK_SOFT, "mono")


# --- What happened ----------------------------------------------------------------------------------

func _head(col: VBoxContainer) -> void:
	var top := UI.row(12)
	top.add_child(UI.label("PERFORMANCE REPORT", 22, UI.INK, "mono"))
	top.add_child(UI.spacer())
	top.add_child(UI.label("Run %04d   %s" % [Profile.stat("runs"), Time.get_date_string_from_system()], 22, UI.INK_SOFT, "mono"))
	col.add_child(top)
	var room := Control.new()
	room.custom_minimum_size = Vector2(inner(), HEAD_HEIGHT)
	room.mouse_filter = Control.MOUSE_FILTER_IGNORE
	stamp = RubberStamp.make(verdict(), 56, UI.SOLDER if won else UI.OXBLOOD, -6.0)
	stamp.position = Vector2(inner() - stamp.size.x - 6.0, 14)
	stamp.visible = false
	var words := UI.column(2)
	words.add_child(UI.label(headline(), 56, UI.INK, "display"))
	words.add_child(UI.rich(summary(), 25, UI.INK, stamp.position.x - 40.0))
	words.minimum_size_changed.connect(func() -> void: room.custom_minimum_size.y = maxf(HEAD_HEIGHT, words.get_combined_minimum_size().y))
	room.add_child(words)
	room.add_child(stamp)
	col.add_child(room)


func verdict() -> String:
	if won:
		return "KNOWN GOOD"
	return "UNPLUGGED" if run.killer == "abandoned" else "FAULTY"


func headline() -> String:
	return "It worked." if won else "It stopped."


func summary() -> String:
	var who: String = Content.character(run.character).name
	if won:
		var story: Dictionary = Content.story.get("endings", {}).get(ending, {})
		return "%s got all the way.\nEnding: [b]%s[/b]." % [who, story.get("title", "none on file")]
	if run.killer == "abandoned":
		return "%s was switched off by the operator.\n%s" % [who, _place()]
	if Content.enemies.has(run.killer):
		return "%s was stopped by [b]%s[/b].\n%s" % [who, Content.enemy(run.killer).name, _place()]
	return "%s stopped. No further details.\n%s" % [who, _place()]


## Where the run came to an end: "The Cooling Chambers, act 2, stop 19."
func _place() -> String:
	var region := str(Content.region(run.region).name).capitalize() if Content.regions.has(run.region) else "No known place"
	var act := "act %d" % run.act if run.loop == 0 else "loop %d, act %d" % [run.loop + 1, run.act]
	return "%s, %s, stop %d." % [region, act, run.history.size()]


static func clock(seconds: float) -> String:
	var all := int(seconds)
	if all >= 3600:
		return "%d h %02d min" % [all / 3600, all / 60 % 60]
	return "%d min %02d s" % [all / 60, all % 60]


# --- Columns ----------------------------------------------------------------------------------------

func _column(title: String) -> VBoxContainer:
	var col := UI.column(3)
	col.custom_minimum_size.x = COLUMN
	col.add_child(_title(title))
	return col


## A name, a row of dots and a figure.
func _line(name: String, value: String, is_strong := false) -> Control:
	var row := UI.row(6)
	row.add_child(UI.label(name, LINE, UI.INK, "bold" if is_strong else "regular"))
	var dots := Control.new()
	dots.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	dots.mouse_filter = Control.MOUSE_FILTER_IGNORE
	dots.draw.connect(func() -> void:
		var x := dots.size.x - 4.0
		while x > 2.0:
			dots.draw_rect(Rect2(x, dots.size.y - 10.0, 2, 2), UI.PUTTY_DARK.darkened(0.1))
			x -= 8.0)
	row.add_child(dots)
	row.add_child(UI.label(value, LINE, UI.INK, "bold"))
	return row


func _figures() -> Control:
	var col := _column("FIGURES")
	for entry: Array in figures(run):
		col.add_child(_line(entry[0], entry[1]))
	return col


static func figures(run_data: RunState) -> Array:
	var out := []
	for entry: Array in [["damage", "Damage dealt"], ["max_hit", "Biggest hit"], ["damage_taken", "Damage taken"], ["cards_played", "Cards played"],
			["turns", "Turns"], ["fights", "Fights"], ["perfect_fights", "Fights without a scratch"], ["tasks_started", "Things installed"],
			["overclocks", "Overclocks"], ["overheats", "Overheats"]]:
		out.append([entry[1], RankTrack.grouped(int(run_data.stats.get(entry[0], 0)))])
	out.append(["Time", clock(run_data.seconds)])
	return out


## The score, item by item: [name, points]. Adds up to RunFlow.score(), which a test makes sure of.
static func score_lines(data: RunState, has_won: bool) -> Array:
	var elites := int(data.stats.get("elites", 0))
	var bosses := int(data.stats.get("bosses", 0))
	var clean := int(data.stats.get("perfect_fights", 0))
	var out := [["%d stops" % data.history.size(), data.history.size() * 5], ["Elites, %d" % elites, elites * 25], ["Bosses, %d" % bosses, bosses * 60],
		["Without a scratch, %d" % clean, clean * 10], ["Scrap, %d" % data.scrap, data.scrap / 10], ["Corrupted cards, %d" % data.corrupted_count(), data.corrupted_count() * 3],
		["Key fragments, %d" % data.fragments, data.fragments * 20], ["Loops, %d" % data.loop, data.loop * 200], ["It worked", 150 if has_won else 0]]
	var plain: int = out.reduce(func(sum: int, line: Array) -> int: return sum + int(line[1]), 0)
	if data.level > 0:
		out.append(["Deprecation Level %d" % data.level, RunFlow.score(data, has_won) - plain])
	return out.filter(func(line: Array) -> bool: return int(line[1]) != 0)


func _points() -> Control:
	var col := _column("SCORE")
	for line: Array in score_lines(run, won):
		col.add_child(_line(line[0], RankTrack.grouped(int(line[1]))))
	var rule := ColorRect.new()
	rule.color = UI.INK
	rule.custom_minimum_size.y = 3
	col.add_child(rule)
	var total := UI.row(6)
	total.add_child(UI.label("Total", 28, UI.INK, "bold"))
	total.add_child(UI.spacer())
	total.add_child(UI.label(RankTrack.grouped(int(result.get("score", RunFlow.score(run, won)))), 40, UI.INK, "heavy"))
	col.add_child(total)
	return col


func _contents() -> Control:
	var col := _column("DECK, %d CARDS" % run.deck.size())
	var kinds := deck_lines(run)
	for i in mini(kinds.size(), DECK_LINES if kinds.size() > DECK_LINES + 1 else DECK_LINES + 1):
		var name := UI.label("%s%s" % ["%d x " % kinds[i][1] if kinds[i][1] > 1 else "", kinds[i][0]], LINE, UI.MAGENTA.darkened(0.25) if kinds[i][2] else UI.INK)
		name.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		col.add_child(name)
	deck_button = UI.button("See the deck" if kinds.size() <= DECK_LINES + 1 else "See the deck (%d more)" % (kinds.size() - DECK_LINES), func() -> void: deck_requested.emit(), "normal", "ui/deck")
	deck_button.add_theme_font_size_override("font_size", UI.fs(20))
	deck_button.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	col.add_child(deck_button)
	if not run.hardware.is_empty():
		col.add_child(_title("HARDWARE, %d" % run.hardware.size()))
		col.add_child(_parts())
	return col


## The deck as [name, how many, is it corrupted], most frequent first.
static func deck_lines(data: RunState) -> Array:
	var found := {}
	for card: CardInst in data.deck:
		var key := card.display_name() + ("/bad" if card.corrupted else "")
		var before: Array = found.get(key, [card.display_name(), 0, card.corrupted])
		found[key] = [before[0], int(before[1]) + 1, before[2]]
	var out := found.values()
	out.sort_custom(func(a: Array, b: Array) -> bool: return a[1] > b[1] if a[1] != b[1] else str(a[0]) < str(b[0]))
	return out


func _parts() -> Control:
	var flow := HFlowContainer.new()
	flow.custom_minimum_size.x = COLUMN
	flow.add_theme_constant_override("h_separation", 5)
	flow.add_theme_constant_override("v_separation", 5)
	for id: String in run.hardware.slice(0, PARTS_SHOWN):
		var def := Content.hardware(id)
		var icon := UI.icon_rect("hardware/" + id, PART)
		icon.mouse_filter = Control.MOUSE_FILTER_STOP
		Tips.attach(icon, [{"title": def.name, "body": CardText.describe_hardware(def), "flavor": def.flavor, "icon": "hardware/" + id}])
		flow.add_child(icon)
	if run.hardware.size() > PARTS_SHOWN:
		flow.add_child(UI.label("+%d" % (run.hardware.size() - PARTS_SHOWN), 22, UI.INK_SOFT, "mono"))
	return flow
