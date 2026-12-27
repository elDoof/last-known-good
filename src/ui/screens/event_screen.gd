class_name EventScreen
extends RunScreen
## Somewhere on the network, something wants a word. The place on the left, the printout on the right.

const PAPER_WIDTH := 850.0
const LETTERS_PER_SECOND := 110.0
const LETTERS_PER_CLICK := 3

var _def: EventDef
var _paper: Printout
var _results: HFlowContainer
var _scroll: KeyScroll
var _text: RichTextLabel
var _choices: VBoxContainer
var _shown := 0.0
var _typing := false
var _busy := false


func _open() -> void:
	_def = Content.event(run.screen.id)
	Profile.see("events", _def.id)
	set_stage(EventScenes.make(_def.scene, run.character))
	Audio.music("event")
	_build()
	if ops.has_todo():
		_busy = true
		ops.resume(_after)
	elif str(run.screen.page) == "end":
		Game.leave_node.call_deferred()
	else:
		Audio.play("event_open")
		_show_page()


func _build() -> void:
	_paper = Printout.make(66, 26)
	_paper.set_anchors_preset(Control.PRESET_RIGHT_WIDE)
	_paper.offset_left = _paper_edge()
	_paper.offset_right = -56
	_paper.offset_top = 64
	_paper.offset_bottom = 24
	add_child(_paper)
	var col := UI.column(14)
	_paper.add_child(col)
	var head := UI.row(10)
	head.add_child(UI.icon_rect("ui/node_event", 30))
	head.add_child(UI.label("UNKNOWN HOST", 22, UI.INK_SOFT, "mono"))
	head.add_child(UI.spacer())
	head.add_child(UI.label(str(Content.region(run.region).get("name", "")), 22, UI.INK_SOFT, "mono"))
	col.add_child(head)
	var title := UI.label(_def.title, 44, UI.INK, "heavy")
	title.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	col.add_child(title)
	_results = HFlowContainer.new()
	_results.add_theme_constant_override("h_separation", 8)
	_results.add_theme_constant_override("v_separation", 8)
	col.add_child(_results)
	_scroll = KeyScroll.new()
	_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	col.add_child(_scroll)
	_text = UI.rich("", 26, UI.INK)
	_text.bbcode_enabled = false
	_text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_text.add_theme_constant_override("line_separation", 5)
	_scroll.add_child(_text)
	_choices = UI.column(9)
	col.add_child(_choices)
	col.add_child(UI.spacer(14))


# --- Pages ------------------------------------------------------------------------------------------

func _page() -> Dictionary:
	return _def.pages[run.screen.page]


func _show_page() -> void:
	_busy = false
	UI.clear(_results)
	for note: Dictionary in run.screen.get("notes", []):
		_results.add_child(_chip(note))
	_results.visible = _results.get_child_count() > 0
	_text.text = _page().text
	_scroll.scroll_vertical = 0
	_scroll.is_reading = false
	_queue_layout()
	_build_choices()
	_shown = 0.0
	_typing = not Settings.val("reduce_motion")
	_text.visible_characters = 0 if _typing else -1
	_choices.modulate.a = 0.0 if _typing else 1.0


## Larger text gets wider paper.
func _paper_edge() -> float:
	return -PAPER_WIDTH * maxf(1.0, float(Settings.val("text_scale"))) - 56.0


## A page that does not fit is something to stop at with the keys. This only ever switches it on: the focus border
## takes room of its own, so a page that just about fits would otherwise switch back and forth for ever.
func _settle_layout() -> void:
	if not is_equal_approx(_paper.offset_left, _paper_edge()):
		_paper.offset_left = _paper_edge()
		_queue_layout()  # The text has to be wrapped again first.
	elif not _scroll.is_reading and _text.size.y > _scroll.size.y + 1.0:
		_scroll.is_reading = true


func _chip(note: Dictionary) -> Control:
	var is_lore: bool = note.kind == "lore"
	var text := str(note.text) if not is_lore else "Recovered: %s" % Content.lore[note.id].title
	if is_lore:
		return UI.button(text, func() -> void: LoreWindow.open(note.id), "normal", "ui/app_files")
	var chip := UI.panel("sunken")
	var row := UI.row(8)
	if note.kind != "none":
		row.add_child(UI.icon_rect(OpsFlow.note_icon(note), 28))
	var bad: bool = note.kind in ["corrupted", "hardware_lost"] or (note.kind in ["hp", "scrap", "max_hp"] and int(note.n) < 0)
	row.add_child(UI.label(text, 22, UI.OXBLOOD if bad else UI.INK, "bold"))
	chip.add_child(row)
	if note.kind == "hardware":
		Tips.attach(chip, Tips.simple(Content.hardware(note.id).name, CardText.describe_hardware(Content.hardware(note.id))))
	elif note.kind == "disk" and int(note.n) > 0:
		Tips.attach(chip, Tips.simple(Content.disk(note.id).name, CardText.describe_disk(Content.disk(note.id))))
	return chip


func _build_choices() -> void:
	UI.clear(_choices)
	var number := 0
	for choice: Dictionary in _page().choices:
		var req: Dictionary = choice.get("req", {})
		if _is_hidden(req):
			continue
		number += 1
		var only := "Because you are %s. " % Content.character(run.character).name if req.has("char") else ""
		var options := {"hint": only + str(choice.get("hint", "")), "key": str(number)}
		if not run.meets(req):
			options["locked"] = requirement(req)
		var button := ChoiceButton.make(choice.label, _choose.bind(choice), options)
		_choices.add_child(button)


## Other characters' options and unmet story flags stay secret. Costs you cannot pay are shown.
func _is_hidden(req: Dictionary) -> bool:
	for key: String in ["char", "flag", "not_flag", "act", "act_gte", "level_gte"]:
		if req.has(key) and not run.meets({key: req[key]}):
			return true
	return false


static func requirement(req: Dictionary) -> String:
	var parts: Array[String] = []
	for key: String in req:
		var v: Variant = req[key]
		match key:
			"scrap_gte": parts.append("Needs %d scrap." % int(v))
			"hp_pct_gte": parts.append("Needs %d%% Integrity or more." % roundi(float(v) * 100))
			"hp_pct_lte": parts.append("Only at %d%% Integrity or less." % roundi(float(v) * 100))
			"corrupted_gte": parts.append("Needs %d corrupted cards." % int(v) if int(v) != 1 else "Needs a corrupted card.")
			"deck_gte": parts.append("Needs a deck of %d or more." % int(v))
			"hardware": parts.append("Needs %s." % Content.hardware(v).name)
			"fragments_gte": parts.append("Needs %d Key Fragments." % int(v))
	return " ".join(parts)


func _process(delta: float) -> void:
	if not _typing:
		return
	var before := int(_shown)
	_shown += delta * LETTERS_PER_SECOND * float(Settings.val("game_speed"))
	_text.visible_characters = int(_shown)
	if before / LETTERS_PER_CLICK != int(_shown) / LETTERS_PER_CLICK:
		Audio.play("ui_type", 1.0, -7.0)
	if _shown >= _text.get_total_character_count():
		_finish_typing()


func _finish_typing() -> void:
	_typing = false
	_text.visible_characters = -1
	_choices.create_tween().tween_property(_choices, "modulate:a", 1.0, 0.08)
	grab_first_focus()


## Any press while it is still printing shows the rest at once.
func _input(event: InputEvent) -> void:
	if not _typing or OsWindow.covers(self):
		return
	var clicked: bool = event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT and event.position.y > 64
	if clicked or event.is_action_pressed("ui_accept"):
		_finish_typing()
		get_viewport().set_input_as_handled()


func _unhandled_input(event: InputEvent) -> void:
	if OsWindow.covers(self):
		return
	for i in _choices.get_child_count():
		if event.is_action_pressed("card_%d" % (i + 1)) and not _typing and not _busy:
			var button: ChoiceButton = _choices.get_child(i)
			if not button.disabled:
				button.pressed.emit()
			return


func first_focus() -> Control:
	for button: ChoiceButton in _choices.get_children():
		if not button.disabled:
			return button
	return null


# --- Consequences -----------------------------------------------------------------------------------

func _choose(choice: Dictionary) -> void:
	if _busy or _typing:
		return
	_busy = true
	var list: Array = choice.get("ops", [])
	var branch := choice
	if choice.has("random"):
		branch = Rewards.weighted(choice.random, run.rng("event_roll"))
		list = list + branch.get("ops", [])
	run.screen["page"] = str(branch.get("goto", "end"))
	run.screen["notes"] = []
	ops.start(list, _after)


func _after(notes: Array) -> void:
	run.screen["notes"] = notes.duplicate(true)
	Game.save()
	for note: Dictionary in notes:
		_sound(note)
	var parts := notes.filter(func(n: Dictionary) -> bool: return n.kind == "hardware")
	_show_parts(parts, notes)


func _show_parts(parts: Array, notes: Array) -> void:
	if parts.is_empty():
		_show_files(notes.filter(func(n: Dictionary) -> bool: return n.kind == "lore"), notes)
		return
	HardwareInstall.play(parts[0].id, func() -> void: _show_parts(parts.slice(1), notes))


func _show_files(files: Array, notes: Array) -> void:
	if not files.is_empty():
		LoreWindow.open(files[0].id).closed.connect(func() -> void: _show_files(files.slice(1), notes))
	elif str(run.screen.page) == "end":
		toast_notes(notes.filter(func(n: Dictionary) -> bool: return not (n.kind in ["hardware", "lore"])))
		Game.leave_node.call_deferred()
	else:
		_show_page()


func _sound(note: Dictionary) -> void:
	match str(note.kind):
		"scrap": Audio.play("scrap")
		"hp": Audio.play("heal" if int(note.n) > 0 else "hit_heavy")
		"max_hp": Audio.play("status_buff" if int(note.n) > 0 else "status_debuff")
		"corrupted":
			Audio.play("corrupt")
			Game.main.glitch(0.7, 0.4)
		"card", "disk": Audio.play("card_store")
		"upgraded", "cleansed": Audio.play("rest_patch")
		"removed": Audio.play("card_delete")
		"hardware_lost": Audio.play("task_end")
		"fragment": Audio.play("achievement")
	if note.kind == "hp" and int(note.n) < 0 and stage is Diorama:
		(stage as Diorama).shake(0.8)
		(stage as Diorama).hero.hit(0.5)
