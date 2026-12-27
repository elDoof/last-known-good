class_name PauseMenu
extends RefCounted
## The menu during a run. Everything is saved as you go, so leaving is never a decision.

const SETTINGS := "res://src/ui/screens/settings_window.gd"

static var _open_window: OsWindow


## The key that opens the menu also closes it, unless something else has been opened on top.
static func open() -> void:
	if is_instance_valid(_open_window) and _open_window.is_inside_tree():
		if not OsWindow.covers(_open_window):
			_open_window.close_window()
		return
	var run := Game.run
	var win := OsWindow.make("PAUSED", Vector2(560, 0), "ui/clock")
	_open_window = win
	win.body.add_theme_constant_override("separation", 12)
	win.body.add_child(_card(run))
	var resume := _entry("Resume", win.close_window, "primary")
	win.body.add_child(resume)
	if ResourceLoader.exists(SETTINGS):
		win.body.add_child(_entry("Settings", func() -> void: (load(SETTINGS) as GDScript).call("open")))
	win.body.add_child(_entry("Save and return to the desktop", func() -> void:
		win.close_window()
		Game.quit_to_desktop.call_deferred()))
	win.body.add_child(_entry("Save and quit the game", func() -> void: Game.quit()))
	var gap := UI.spacer(4)
	win.body.add_child(gap)
	win.body.add_child(_entry("Abandon this run", _abandon.bind(win), "quiet"))
	win.open_modal()
	RunScreen.focus_in_window(resume)


static func _entry(text: String, action: Callable, kind := "normal") -> Button:
	var out := UI.button(text, action, kind)
	out.custom_minimum_size.y = 58
	return out


## Who, where, how long, and the seed for telling somebody else about it.
static func _card(run: RunState) -> Control:
	var paper := UI.panel("paper")
	var col := UI.column(4)
	paper.add_child(col)
	var place := Content.region(run.region)
	col.add_child(UI.label(str(Content.character(run.character).name), 34, UI.INK, "heavy"))
	col.add_child(UI.label("%s, stop %d" % [str(place.get("name", "")).capitalize(), run.history.size()], 23, UI.INK))
	var minutes := int(run.seconds) / 60
	var facts := ["%d min" % minutes, "%d fights" % int(run.stats.get("fights", 0)), "%d cards" % run.deck.size()]
	if run.level > 0:
		facts.append("Deprecation %d" % run.level)
	col.add_child(UI.label("   ".join(facts), 21, UI.INK_SOFT))
	if run.screen.get("type", "") == "fight":
		col.add_child(UI.label("If you leave now, this fight starts over when you return.", 21, UI.OXBLOOD, "medium"))
	var row := UI.row(10)
	row.add_child(UI.label("SEED %d" % run.seed_value, 22, UI.INK_SOFT, "mono"))
	row.add_child(UI.spacer())
	var copy := UI.button("Copy", Callable(), "quiet")
	copy.add_theme_font_size_override("font_size", UI.fs(20))
	copy.pressed.connect(func() -> void:
		DisplayServer.clipboard_set(str(run.seed_value))
		copy.text = "Copied")
	row.add_child(copy)
	col.add_child(row)
	return paper


static func _abandon(menu: OsWindow) -> void:
	OsWindow.ask("ABANDON RUN", "This run ends here and cannot be continued. What you have discovered is kept.", [
		["Keep going", Callable()],
		["Abandon the run", func() -> void:
			menu.close_window()
			Game.run.killer = "abandoned"
			Game.finish_run.call_deferred(false), "primary"]], "ui/app_recycle")
