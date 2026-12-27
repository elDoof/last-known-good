class_name OpsFlow
extends Node
## Runs RunOps with windows for the questions it asks. While a question is open, what is left to do is kept
## in run.screen.todo, so quitting in the middle neither loses nor repeats anything.
##
## Set the screen's own state (page, claimed, used) BEFORE starting; `then` receives the notes when all is done.

var run: RunState
var _flow: RunOps
var _then: Callable


func start(list: Array, then := Callable()) -> void:
	_run(func(flow: RunOps) -> void: flow.begin(list), then)


func fire(event: String, then := Callable()) -> void:
	_run(func(flow: RunOps) -> void: flow.fire(event), then)


func gain_hardware(id: String, then := Callable()) -> void:
	_run(func(flow: RunOps) -> void:
		flow.gain_hardware(id)
		flow.begin([]), then)


func gain_card(offer: Dictionary, then := Callable()) -> void:
	_run(func(flow: RunOps) -> void:
		flow.gain_card(offer.id, offer.up, offer.cor)
		flow.begin([]), then)


func has_todo() -> bool:
	return run.screen.has("todo")


## Continues what a reload interrupted.
func resume(then := Callable()) -> void:
	var todo: Dictionary = run.screen.todo
	_run(func(flow: RunOps) -> void:
		flow.notes.assign(todo.notes)
		flow._queue = todo.queue
		flow.pending = todo.pending
		flow.begin([]), then)


func _run(begin: Callable, then: Callable) -> void:
	_flow = RunOps.new(run)
	_then = then
	begin.call(_flow)
	_step()


func _step() -> void:
	if _flow.is_done():
		run.screen.erase("todo")
		_discover(_flow.notes)
		Game.save()
		if _then.is_valid():
			_then.call(_flow.notes)
		return
	run.screen["todo"] = {"pending": _flow.pending.duplicate(true), "queue": _flow._queue.duplicate(true), "notes": _flow.notes.duplicate(true)}
	Game.save()
	match str(_flow.pending.kind):
		"choose_card": _choose_cards()
		"card_reward": CardOffer.open_window(_flow.pending.cards, func(index: int) -> void:
			_flow.resolve_reward(index)
			_step())
		"fight": _fight()


func _choose_cards() -> void:
	var pending := _flow.pending
	var cards: Array = (pending.uids as Array).map(run.card_by_uid)
	var done := func(uids: Array) -> void:
		Audio.play({"remove_card": "card_delete", "upgrade_card": "rest_patch", "corrupt_card": "corrupt"}.get(pending.op.op, "card_store"))
		_flow.resolve_cards(uids)
		_step()
	if pending.op.op == "upgrade_card" and int(pending.n) == 1:
		PatchPicker.open(cards, done, false)
	else:
		DeckView.open(str(pending.prompt).to_upper(), cards, {"pick": int(pending.n), "on_done": done})


## Events can pick a fight. What the event still had to say waits in `resume` until the loot is taken.
func _fight() -> void:
	var pending := _flow.pending
	var back := {}
	var page := str(run.screen.get("page", "end"))
	if run.screen.type == "event" and (page != "end" or not _flow._queue.is_empty()):
		back = {"type": "event", "id": run.screen.id, "page": page, "todo": {"pending": {}, "queue": _flow._queue.duplicate(true), "notes": []}}
	RunFlow.start_fight(run, "event", pending.enemies, {"event_reward": pending.reward, "resume": back})
	Game.commit.call_deferred()


static func _discover(notes: Array) -> void:
	for note: Dictionary in notes:
		var kind: String = {"card": "cards", "hardware": "hardware", "disk": "disks", "lore": "lore"}.get(note.kind, "")
		if kind != "":
			Profile.see(kind, str(note.id))


static func note_icon(note: Dictionary) -> String:
	match str(note.kind):
		"hardware", "hardware_lost": return "hardware/" + str(note.id)
		"disk": return "disks/" + str(note.id)
	return {"scrap": "ui/scrap", "hp": "ui/integrity", "max_hp": "ui/integrity", "card": "ui/deck", "removed": "ui/deleted_pile",
		"upgraded": "ui/check", "corrupted": "ui/corruption", "cleansed": "ui/check", "lore": "ui/app_files",
		"fragment": "ui/key_fragment"}.get(note.kind, "ui/info")
