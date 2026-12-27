class_name RestScreen
extends StopScreen
## A maintenance bay. Repair, patch a card or throw one away, once (see RestJobs), and then back to work.

const GAP := 34
const FOOT := 72.0   ## Room under the tickets for the way out.

var bay: RestBay
var tickets := {}    ## Job name: JobTicket.
var _row: HBoxContainer
var _line: Label
var _exit: Button


func _open() -> void:
	Audio.music(run.region, 0.7)
	bay = RestBay.create(run.region, run.character)
	set_stage(bay)
	_build()
	resized.connect(func() -> void: bay.fit(size))
	bay.fit(size)
	if RestJobs.is_used(run):
		bay.show_used(run.screen.did.job)
	else:
		bay.attend("")
	arrive("rest")
	refresh()


# --- Building -----------------------------------------------------------------------------------------

func _build() -> void:
	add_child(_heading())
	_row = UI.row(GAP)
	_row.alignment = BoxContainer.ALIGNMENT_CENTER
	_row.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	_row.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_row.offset_top = -FOOT
	_row.offset_bottom = -FOOT
	_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_row)
	var foot := UI.row()
	foot.alignment = BoxContainer.ALIGNMENT_CENTER
	foot.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	foot.offset_top = -FOOT + 10
	foot.offset_bottom = -8
	foot.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(foot)
	_exit = UI.button("Leave without stopping", go_on, "quiet")
	_exit.custom_minimum_size = Vector2(320, 52)
	foot.add_child(_exit)


func _heading() -> Control:
	var plate := PanelContainer.new()
	plate.add_theme_stylebox_override("panel", BevelBox.make(BevelBox.Look.FLAT, UI.PAPER, 0.0, Vector2(22, 8), 8.0))
	plate.position = Vector2(40, TOP + 8)
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var col := UI.column(0)
	col.add_child(UI.label("Maintenance bay", 42, UI.INK, "heavy"))
	_line = UI.label("", 23, UI.INK_SOFT, "italic")
	_line.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_line.custom_minimum_size.x = 620
	col.add_child(_line)
	plate.add_child(col)
	return plate


## The same thought for the whole visit, without touching the run's random numbers.
func _thought() -> String:
	var lines: Array = Content.story.get("rest", [])
	return "" if lines.is_empty() else lines[absi(hash("%d/%s/%d" % [run.seed_value, run.region, run.history.size()])) % lines.size()]


func _job(job: String) -> Dictionary:
	var cards := run.deck.size()
	var did: Dictionary = run.screen.did if RestJobs.is_used(run) and run.screen.did.job == job else {}
	match job:
		RestJobs.REPAIR:
			var from := int(did.get("from", run.hp))
			var to := int(did.get("to", RestJobs.repaired_hp(run)))
			var text := "Restore %d Integrity." % (to - from) if did.is_empty() else "%d Integrity restored." % (to - from)
			return {"key": 1, "place": "THE BED", "title": "Repair", "icon": "ui/integrity", "action": "Lie down",
				"gauge": [from, to, run.max_hp], "text": text}
		RestJobs.PATCH:
			var open := RunOps.candidates(run, "upgrade_card").size()
			var text := "Upgrade one card for good. You see before and after first. %s of your %d cards can be patched." % ["All" if open == cards else str(open), cards]
			return {"key": 2, "place": "THE BENCH", "title": "Patch a card", "icon": "ui/type_utility", "action": "Take a seat",
				"text": text if did.is_empty() else "%s is patched." % did.card}
	var after := "One card leaves your deck for good. That takes it from %d cards to %d." % [cards, maxi(0, cards - 1)]
	return {"key": 3, "place": "THE BIN", "title": "Remove a card", "icon": "ui/deleted_pile", "action": "Lift the lid",
		"text": after if did.is_empty() else "%s is gone. %d cards left." % [did.card, cards]}


## Rebuilds the tickets with the current numbers. Hardware may have healed the player a moment ago.
func refresh() -> void:
	UI.clear(_row)
	tickets.clear()
	var used := RestJobs.is_used(run)
	var best := RestJobs.suggestion(run)
	for job: String in RestJobs.ALL:
		var ticket := JobTicket.make(_job(job), choose.bind(job))
		ticket.show_state(RestJobs.refusal(run, job), job == best)
		for look: Array in [["mouse_entered", job], ["focus_entered", job], ["mouse_exited", ""]]:
			ticket.connect(look[0], _attend.bind(look[1]))
		_row.add_child(ticket)
		tickets[job] = ticket
		if used and run.screen.did.job == job:
			ticket.stamp_done()
	_line.text = run.screen.did.text if used else _thought()
	_exit.text = "Back to work" if used else "Leave without stopping"
	_exit.theme_type_variation = "PrimaryButton" if used else "QuietButton"
	FocusRows.link([tickets.values(), [_exit]])


func _attend(job: String) -> void:
	if not RestJobs.is_used(run):
		bay.attend(job)


func first_focus() -> Control:
	var best: JobTicket = tickets.get(RestJobs.suggestion(run))
	return _exit if best == null or best.disabled else best


func way_out() -> Control:
	return _exit


func settled(notes: Array) -> void:
	super(notes)
	refresh()


# --- Doing it -----------------------------------------------------------------------------------------

func choose(job: String) -> void:
	if RestJobs.refusal(run, job) != "":
		refuse(tickets[job])
		return
	Audio.play("ui_click")
	match job:
		RestJobs.REPAIR: repair()
		RestJobs.PATCH: PatchPicker.open(RunOps.candidates(run, "upgrade_card"), func(uids: Array) -> void: patch(int(uids[0])))
		RestJobs.REMOVE: DeckView.open("REMOVE A CARD", RunOps.candidates(run, "remove_card"), {"pick": 1, "cancel": true,
			"note": "It leaves your deck for the rest of the run.", "on_done": func(uids: Array) -> void: remove(int(uids[0]))})


func repair() -> void:
	if RestJobs.repair(run):
		_finish(RestJobs.REPAIR)


func patch(uid: int) -> void:
	if RestJobs.patch(run, uid):
		_finish(RestJobs.PATCH)


func remove(uid: int) -> void:
	if RestJobs.remove(run, uid):
		_finish(RestJobs.REMOVE)


## Saved before anything moves, so closing the game now keeps the result.
func _finish(job: String) -> void:
	SaveManager.save_run(run)
	refresh()
	bay.use(job, func() -> void: Game.run_changed.emit())
	if Controls.uses_keys:
		_exit.grab_focus()


func _unhandled_input(event: InputEvent) -> void:
	var is_idle := not RestJobs.is_used(run) and not is_covered()
	if is_idle and event.is_action_pressed("end_turn"):
		# "Next" must not throw a night's rest away. It points at the sensible choice instead.
		get_viewport().set_input_as_handled()
		first_focus().grab_focus()
		return
	if not is_idle:
		return
	for i in RestJobs.ALL.size():
		if event.is_action_pressed("card_%d" % (i + 1)):
			get_viewport().set_input_as_handled()
			choose(RestJobs.ALL[i])
			return
