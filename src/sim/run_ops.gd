class_name RunOps
extends RefCounted
## Applies run-level effects from events, hardware pickups and maintenance. When an effect needs the player
## it stops with `pending` set; call the matching resolve method to continue.

var run: RunState
var pending := {}
var notes: Array[Dictionary] = []  ## {"kind","id","n","text"} lines for the UI.
var _queue: Array = []


func _init(run_state: RunState) -> void:
	run = run_state


func begin(ops: Array) -> void:
	_queue.append_array(ops)
	_drain()


## Queues effects from hardware that reacts to run events ("rest", "shop", "fight_won", "card_added", "node").
func fire(event: String) -> void:
	for id: String in run.hardware:
		for entry: Dictionary in Content.hardware(id).on_run:
			if entry.on == event:
				_queue.append_array(entry.ops)
	_drain()


func is_done() -> bool:
	return pending.is_empty() and _queue.is_empty()


func resolve_cards(uids: Array) -> void:
	var op: Dictionary = pending.op
	pending = {}
	for uid: Variant in uids:
		_change_card(op, run.card_by_uid(int(uid)))
	_drain()


## Answers a card reward. `index` -1 skips.
func resolve_reward(index: int) -> void:
	var offers: Array = pending.cards
	pending = {}
	if index >= 0 and index < offers.size():
		gain_card(offers[index].id, offers[index].up, offers[index].cor)
	_drain()


func gain_card(id: String, upgraded := false, corrupted := false) -> void:
	var inst := run.add_card(id, upgraded, corrupted)
	if inst == null:
		return
	_note("card", id, 1, "Added %s." % inst.display_name())
	for hw: String in run.hardware:
		for entry: Dictionary in Content.hardware(hw).on_run:
			if entry.on == "card_added":
				_queue.append_array(entry.ops)


func gain_hardware(id: String) -> void:
	if id == "" or id in run.hardware:
		return
	run.gain_hardware(id)
	_note("hardware", id, 1, "Installed %s." % Content.hardware(id).name)
	_queue.append_array(Content.hardware(id).pickup)


func _drain() -> void:
	while pending.is_empty() and not _queue.is_empty():
		_apply(_queue.pop_front())


func _note(kind: String, id: String, n: int, text: String) -> void:
	notes.append({"kind": kind, "id": id, "n": n, "text": text})


func _apply(op: Dictionary) -> void:
	var n := int(op.get("n", 1))
	match str(op.op):
		"scrap":
			var before := run.scrap
			run.change_scrap(n)
			_note("scrap", "", run.scrap - before, "%+d scrap." % (run.scrap - before))
		"hp": _change_hp(n)
		"hp_pct": _change_hp(roundi(run.max_hp * float(op.n)))
		"max_hp":
			run.change_max_hp(n)
			_note("max_hp", "", n, "%+d maximum Integrity." % n)
		"add_card":
			for i in n:
				var id := str(op.get("card", ""))
				if id == "":
					id = Content.random_card_id(str(op.get("pool", "any")), run.character, run.rng("event_card"))
				gain_card(id, bool(op.get("upgraded", false)), bool(op.get("corrupt", false)))
		"remove_card", "upgrade_card", "corrupt_card", "cleanse_card", "duplicate_card", "transform_card": _pick_cards(op, n)
		"hardware": gain_hardware(str(op.id) if op.has("id") else _hardware_from_pool(str(op.get("pool", ""))))
		"lose_hardware": _lose_hardware()
		"disk": _gain_disk(op)
		"card_reward":
			var tier := "boss" if op.get("pool", "") == "rare" else "combat"
			pending = {"kind": "card_reward", "cards": Rewards.card_offer(run, tier, int(op.get("choices", 3)))}
			if n > 1:
				var again := op.duplicate()
				again.n = n - 1
				_queue.push_front(again)
		"fight": pending = {"kind": "fight", "enemies": op.enemies, "reward": op.get("reward", {})}
		"lore": _note("lore", str(op.id), 1, "Recovered a file.")
		"fragment":
			run.fragments = mini(3, run.fragments + 1)
			_note("fragment", "", 1, "Key Fragment %d of 3." % run.fragments)
		"flag": run.flags[op.id] = op.get("value", true)
		_: push_error("Unknown run op: %s" % op.op)


func _change_hp(n: int) -> void:
	var before := run.hp
	run.change_hp(n)
	if run.hp != before:
		_note("hp", "", run.hp - before, "%+d Integrity." % (run.hp - before))


func _hardware_from_pool(pool: String) -> String:
	return Rewards.random_hardware(run, run.rng("event_hw"), "" if pool in ["any", "random"] else pool)


func _lose_hardware() -> void:
	var options := run.hardware.filter(func(id: String) -> bool: return not id.begins_with("starter_"))
	if options.is_empty():
		return
	var rng := run.rng("event_hw")
	var id: String = options[rng.randi() % options.size()]
	run.lose_hardware(id)
	_note("hardware_lost", id, 1, "Lost %s." % Content.hardware(id).name)


func _gain_disk(op: Dictionary) -> void:
	var id := str(op.id) if op.has("id") else Rewards.random_disk(run, run.rng("event_disk"), "" if op.get("pool", "any") == "any" else str(op.pool))
	if run.gain_disk(id):
		_note("disk", id, 1, "Got a %s disk." % Content.disk(id).name)
	else:
		_note("disk", id, 0, "No free disk slot.")


# --- Card selection ---------------------------------------------------------------------------------

func _pick_cards(op: Dictionary, n: int) -> void:
	var options := candidates(run, str(op.op))
	n = mini(n, options.size())
	if n <= 0:
		_note("none", "", 0, "Nothing to change.")
		return
	if op.get("mode", "choose") == "choose" and options.size() > n:
		pending = {"kind": "choose_card", "op": op, "uids": options.map(func(c: CardInst) -> int: return c.uid), "n": n,
			"prompt": _prompt(str(op.op), n)}
		return
	var rng := run.rng("event_pick")
	for i in n:
		_change_card(op, options.pop_at(rng.randi() % options.size()))


static func candidates(run_state: RunState, action: String) -> Array:
	return run_state.deck.filter(func(c: CardInst) -> bool:
		match action:
			"upgrade_card": return not c.upgraded and not c.def.up.is_empty()
			"corrupt_card": return not c.corrupted and c.def.char != "junk"
			"cleanse_card": return c.corrupted
			"transform_card": return true
			"duplicate_card": return c.def.char != "junk"
		return true)


static func _prompt(action: String, n: int) -> String:
	var verb: String = {"remove_card": "remove", "upgrade_card": "patch", "corrupt_card": "corrupt", "cleanse_card": "cleanse",
		"duplicate_card": "duplicate", "transform_card": "transform"}[action]
	return "Choose %s to %s" % ["a card" if n == 1 else "%d cards" % n, verb]


func _change_card(op: Dictionary, inst: CardInst) -> void:
	if inst == null:
		return
	var label := inst.display_name()
	match str(op.op):
		"remove_card":
			run.remove_card(inst.uid)
			_note("removed", inst.def.id, 1, "Removed %s." % label)
		"upgrade_card":
			inst.upgraded = true
			_note("upgraded", inst.def.id, 1, "Patched %s." % inst.display_name())
		"corrupt_card":
			inst.corrupted = true
			run.count("cards_corrupted")
			_note("corrupted", inst.def.id, 1, "%s is corrupted." % label)
		"cleanse_card":
			inst.corrupted = false
			_note("cleansed", inst.def.id, 1, "%s is clean again." % label)
		"duplicate_card":
			run.add_card(inst.def.id, inst.upgraded, inst.corrupted)
			_note("card", inst.def.id, 1, "Copied %s." % label)
		"transform_card":
			var rarity := inst.def.rarity if inst.def.rarity in ["common", "uncommon", "rare"] else "common"
			var id := Content.random_card_id(rarity, run.character, run.rng("transform"))
			run.remove_card(inst.uid)
			var fresh := run.add_card(id, inst.upgraded, false)
			_note("card", id, 1, "%s became %s." % [label, fresh.display_name()])
