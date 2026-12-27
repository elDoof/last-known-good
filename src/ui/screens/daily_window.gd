class_name DailyWindow
extends RefCounted
## The Daily Job: today's page of the calendar, what the job is, and the button that starts it.

const DAY := 86400
const DAYS_BACK := 7
const PORTRAIT := Vector2(250, 270)
const RIGHT := 720.0
const KINDS := {"good": ["IN YOUR FAVOUR", UI.SOLDER], "bad": ["AGAINST YOU", UI.OXBLOOD], "weird": ["BOTH WAYS", UI.TEAL]}

var _win: OsWindow
var _page: HBoxContainer
var _clock: Label
var _job := {}


static func open() -> OsWindow:
	return Apps.present(DailyWindow.new()._build(), "daily")


func _build() -> OsWindow:
	_win = Apps.window("DAILY JOB", Vector2(Apps.roomy(1190), 0), "ui/app_daily")
	_win.set_meta("owner", self)
	_page = UI.row(26)
	_win.body.add_child(_page)
	_fill()
	var minute := Timer.new()
	minute.wait_time = 5.0
	minute.autostart = true
	minute.timeout.connect(_tick)
	_win.add_child(minute)
	return _win


func _tick() -> void:
	if DailyJob.today() != _job.date:
		var holder := _page.get_viewport().gui_get_focus_owner()
		var had_focus := holder != null and _page.is_ancestor_of(holder)
		_fill()
		if had_focus:
			_page.find_next_valid_focus().grab_focus()
		Game.main.toast("New day", "Yesterday's job has been filed.")
	_clock.text = _time_line()


static func _time_line() -> String:
	return "The next one comes in %s." % DailyJob.time_left()


func _fill() -> void:
	_job = DailyJob.for_date(DailyJob.today())
	UI.clear(_page)
	var left := UI.column(12)
	_page.add_child(left)
	left.add_child(DayPage.make(_job.date))
	_clock = UI.label(_time_line(), 20, UI.INK_SOFT)
	_clock.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	left.add_child(_clock)
	left.add_child(_week())
	var right := UI.column(14)
	right.custom_minimum_size.x = RIGHT
	right.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_page.add_child(right)
	right.add_child(_machine())
	for entry: Dictionary in _job.mods:
		right.add_child(_modifier(entry))
	right.add_child(UI.spacer())
	right.add_child(_foot())


# --- What the job is ---------------------------------------------------------------------------------------

func _machine() -> Control:
	var info := Content.character(_job.character)
	var region := Content.region(_job.region)
	var row := UI.row(20)
	var frame := UI.panel("glass")
	frame.add_theme_stylebox_override("panel", BevelBox.make(BevelBox.Look.SUNKEN, UI.GLASS, 3.0, Vector2(4, 4)))
	var picture := MachineStudio.portrait(_job.character, false)
	picture.custom_minimum_size = PORTRAIT
	frame.add_child(picture)
	row.add_child(frame)
	var words := UI.column(3)
	words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	words.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	words.add_child(UI.label("On duty today", 20, UI.INK_SOFT))
	words.add_child(UI.label(info.name, 40, UI.INK, "display"))
	var wide := RIGHT - PORTRAIT.x - 40.0
	words.add_child(UI.rich("[b]%s.[/b] %s" % [info.passive, info.passive_text], 21, UI.INK, wide))
	words.add_child(UI.spacer(8))
	words.add_child(UI.label("Starts in %s" % RunRecord.region_name(_job.region), 25, UI.INK, "bold"))
	words.add_child(UI.rich("[b]%s.[/b] %s" % [region.rule, region.rule_text], 21, UI.INK, wide))
	row.add_child(words)
	return row


static func _modifier(entry: Dictionary) -> Control:
	var look: Array = KINDS.get(entry.kind, KINDS.weird)
	var plate := UI.panel("paper")
	var row := UI.row(16)
	plate.add_child(row)
	var stripe := ColorRect.new()
	stripe.color = look[1]
	stripe.custom_minimum_size.x = 8
	row.add_child(stripe)
	var words := UI.column(0)
	words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	words.add_child(UI.label(entry.name, 25, UI.INK, "bold"))
	words.add_child(UI.rich(entry.desc, 22, UI.INK, RIGHT - 260.0))
	row.add_child(words)
	var stamp := UI.label(look[0], 22, look[1], "mono")
	stamp.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(stamp)
	return plate


# --- Results -----------------------------------------------------------------------------------------------

## The last seven days as a strip of small pages.
func _week() -> Control:
	var row := UI.row(6)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	var today := Time.get_unix_time_from_datetime_string(_job.date + "T00:00:00")
	for i in range(DAYS_BACK - 1, -1, -1):
		row.add_child(_day_cell(Time.get_date_string_from_unix_time(int(today) - DAY * i), i == 0))
	return row


static func _day_cell(date: String, is_today: bool) -> Control:
	var best: Dictionary = Profile.daily.get(date, {})
	var cell := PanelContainer.new()
	var look := BevelBox.make(BevelBox.Look.FLAT, UI.PUTTY if best.is_empty() else UI.PAPER, 0.0, Vector2(4, 3))
	look.outline = 2.0 if is_today else 1.0
	look.edge = UI.INK if is_today else UI.PUTTY_DARK
	cell.add_theme_stylebox_override("panel", look)
	cell.custom_minimum_size = Vector2(42, 54)
	var words := UI.column(-3)
	for spec: Array in [[str(date.right(2).to_int()), 19, UI.INK_SOFT, "regular"], ["-" if best.is_empty() else str(int(best.score)), 19, UI.SOLDER if best.get("won", false) else UI.INK, "bold"]]:
		var line := UI.label(spec[0], spec[1], spec[2], spec[3])
		line.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		words.add_child(line)
	cell.add_child(words)
	Tips.attach(cell, Tips.simple(RunRecord.date_text(date), "No result." if best.is_empty() else "%d points as %s. %s." % [int(best.score), RunRecord.machine_name(best.character), "Won" if best.won else "Stopped"]))
	return cell


func _foot() -> Control:
	var best: Dictionary = Profile.daily.get(_job.date, {})
	var row := UI.row(16)
	var words := UI.column(0)
	words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	words.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	words.add_child(UI.label("Not played yet" if best.is_empty() else "Best today: %d points%s" % [int(best.score), ", won" if best.won else ""], 25, UI.INK, "bold"))
	words.add_child(UI.label("Seed %d. The same for everybody. Try as often as you like." % _job.seed, 19, UI.INK_SOFT))
	row.add_child(words)
	var button := UI.button("Resume the job" if _is_running() else ("Start the job" if best.is_empty() else "Try it again"), _on_start, "primary", "ui/app_run")
	button.custom_minimum_size.y = 66
	UI.text_size(button, 28)
	row.add_child(button)
	return row


## Whether the saved run is today's job.
func _is_running() -> bool:
	var run := SaveManager.load_run() if SaveManager.has_run() else null
	return run != null and run.daily_date == _job.date


func _on_start() -> void:
	if _is_running():
		Apps.continue_run()
		return
	var run := SaveManager.load_run() if SaveManager.has_run() else null
	if run == null:
		DailyJob.start(_job.date)
		return
	Apps.ask_to_replace(run, DailyJob.start.bind(_job.date))
