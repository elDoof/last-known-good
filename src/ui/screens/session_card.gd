class_name SessionCard
extends PanelContainer
## The obvious thing to click: continue the saved run, or start one.

const WIDTH := 640.0

var main_button: Button


static func make() -> SessionCard:
	var card := SessionCard.new()
	card._build()
	return card


func _build() -> void:
	custom_minimum_size.x = WIDTH
	add_theme_stylebox_override("panel", BevelBox.make(BevelBox.Look.RAISED, UI.tone(UI.PUTTY), 4.0, Vector2(8, 8), 12.0))
	var stack := UI.column(8)
	add_child(stack)
	var bar := PanelContainer.new()
	bar.add_theme_stylebox_override("panel", BevelBox.make(BevelBox.Look.FLAT, UI.GRAPHITE, 0.0, Vector2(12, 4)))
	bar.add_child(UI.label("SESSION 0", 22, UI.PUTTY_LIGHT, "mono"))
	stack.add_child(bar)
	var body := UI.column(14)
	stack.add_child(UI.margin(body, 12, 8))
	var run := SaveManager.load_run() if SaveManager.has_run() else null
	if run != null:
		_build_saved(body, run)
	else:
		_build_fresh(body)


func _build_saved(body: VBoxContainer, run: RunState) -> void:
	var info := Content.character(run.character)
	var glass := UI.panel("glass")
	var row := UI.row(22)
	glass.add_child(row)
	var words := UI.column(2)
	words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	words.add_child(UI.label(info.name, 33, UI.AMBER, "mono"))
	var place := "Act %d. %s" % [mini(run.act, 3), Content.region(run.region).get("name", "")]
	if Game.is_at_ending(run):
		place = "Won. The ending is still waiting."
	words.add_child(UI.label(place if run.loop == 0 else "Loop %d. %s" % [run.loop + 1, place], 21, UI.PUTTY))
	row.add_child(words)
	for pair: Array in [["ui/integrity", "%d/%d" % [run.hp, run.max_hp]], ["ui/scrap", str(run.scrap)], ["ui/deck", str(run.deck.size())]]:
		var cell := UI.row(7)
		cell.add_child(UI.icon_rect(pair[0], 30))
		cell.add_child(UI.label(pair[1], 24, UI.PUTTY_LIGHT, "bold"))
		row.add_child(cell)
	body.add_child(glass)
	main_button = _big_button("RESTORE SESSION", Apps.continue_run, "ui/app_continue")
	body.add_child(main_button)
	var others := UI.row(12)
	others.add_child(_wide(UI.button("Start a new run", Apps.launch.bind("run"))))
	others.add_child(_daily_button())
	body.add_child(others)


func _build_fresh(body: VBoxContainer) -> void:
	main_button = _big_button("START A RUN", Apps.launch.bind("run"), "ui/app_run")
	body.add_child(main_button)
	if Profile.stat("runs") == 0:
		body.add_child(UI.rich("You are [b]DIAG[/b], a diagnostic program with no ticket, no owner, and one instruction: find the fault.", 22, UI.INK_SOFT, WIDTH - 60))
		return
	body.add_child(UI.rich("[b]Tip.[/b] " + _tip(), 21, UI.INK_SOFT, WIDTH - 60))
	body.add_child(_daily_button())


static func _tip() -> String:
	return "" if Content.tips.is_empty() else str(Content.tips[Profile.stat("runs") * 7 % Content.tips.size()])


func _big_button(text: String, action: Callable, icon: String) -> Button:
	var button := UI.button(text, action, "primary", icon)
	button.custom_minimum_size.y = 84
	UI.text_size(button, 38)
	button.add_theme_constant_override("icon_max_width", 48)
	button.add_theme_constant_override("h_separation", 16)
	return button


static func _wide(button: Button) -> Button:
	button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return button


func _daily_button() -> Button:
	var best: Dictionary = Profile.daily.get(DailyJob.today(), {})
	return _wide(UI.button("Daily Job" if best.is_empty() else "Daily Job: %d points" % int(best.score), Apps.launch.bind("daily")))
