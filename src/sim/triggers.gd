class_name Triggers
extends RefCounted
## Finds everything that listens for an event and queues its effects. Also sums passive mods.

var c: Combat
var _counters := {}
var _turn_uses := {}
var _fight_uses := {}
var _static_mods := {}
var _conditional_mods: Array[Dictionary] = []
var _player_sources: Array[Dictionary] = []


func _init(combat: Combat) -> void:
	c = combat
	_counters = combat.run.counters
	var character := Content.character(c.run.character)
	_add_source("character", c.run.character, character.get("triggers", []), character.get("mods", []))
	for id: String in c.run.hardware:
		var def := Content.hardware(id)
		_add_source("hardware", id, def.triggers, def.mods)
	var region := Content.region(c.run.region)
	_add_source("region", c.run.region, region.get("triggers", []), region.get("mods", []))
	_add_source("rules", "rules", [], c.run.rule_mods())


func _add_source(kind: String, id: String, list: Array, mods: Array) -> void:
	if not list.is_empty():
		_player_sources.append({"kind": kind, "id": id, "triggers": list})
	for entry: Dictionary in mods:
		if entry.has("if"):
			_conditional_mods.append(entry)
		else:
			_static_mods[entry.mod] = float(_static_mods.get(entry.mod, 0.0)) + float(entry.n)


func mod(name: String) -> float:
	var total := float(_static_mods.get(name, 0.0))
	for entry in _conditional_mods:
		if entry.mod == name and Amounts.cond(entry["if"], c, {"src": c.player}):
			total += float(entry.n)
	for inst in c.tasks:
		for entry: Dictionary in inst.field("mods"):
			if entry.mod == name and Amounts.cond(entry.get("if", {}), c, {"src": c.player}):
				total += float(entry.n)
	return total


func new_turn() -> void:
	_turn_uses = {}


## Fires a player-side event. `subject` is the enemy involved, if any.
func player(event: String, subject: Unit = null, n := 0, extra := {}) -> void:
	for source in _player_sources:
		_scan(source.triggers, source.id, source.kind, event, subject, n, extra, null)
	for inst in c.tasks.duplicate():
		_scan(inst.field("triggers"), str(inst.uid), "task", event, subject, n, extra, inst)
	for inst in c.storage:
		_scan(inst.field("stored"), "s%d" % inst.uid, "stored", event, subject, n, extra, inst)


func enemy(owner: Unit, event: String, subject: Unit = null, n := 0, extra := {}) -> void:
	var list: Array = owner.def.triggers
	for i in list.size():
		var trigger: Dictionary = list[i]
		if trigger.on != event or not _passes(trigger, "e%d:%d" % [owner.uid, i], owner, subject, n, extra):
			continue
		c.react(trigger.ops, c.make_ctx(owner, c.player, "enemy", {"n": n, "subject": subject}))


func _scan(list: Array, id: String, kind: String, event: String, subject: Unit, n: int, extra: Dictionary, inst: CardInst) -> void:
	for i in list.size():
		var trigger: Dictionary = list[i]
		if trigger.on != event or not _passes(trigger, "%s:%d" % [id, i], c.player, subject, n, extra):
			continue
		var ctx := c.make_ctx(c.player, subject, kind, {"n": n, "event_card": extra.get("card")})
		if kind == "task":
			ctx.card = inst
			ctx.mult = inst.number_mult(mod("corrupt_bonus"))
			c.react([{"op": "_task_fire", "uid": inst.uid, "ops": trigger.ops}], ctx)
			continue
		if kind == "hardware":
			c.react([{"op": "_hardware_fire", "id": id}], ctx)
		c.react(trigger.ops, ctx)


func _passes(trigger: Dictionary, key: String, owner: Unit, subject: Unit, n: int, extra: Dictionary) -> bool:
	if trigger.has("type"):
		var card: CardInst = extra.get("card")
		if card == null or card.def.type != trigger.type:
			return false
	if trigger.has("id") and extra.get("id", "") != trigger.id:
		return false
	if trigger.has("if") and not Amounts.cond(trigger["if"], c, {"src": owner, "target": subject, "n": n, "card": extra.get("card")}):
		return false
	if trigger.has("limit") and int(_turn_uses.get(key, 0)) >= int(trigger.limit):
		return false
	if trigger.has("per_fight") and int(_fight_uses.get(key, 0)) >= int(trigger.per_fight):
		return false
	if trigger.has("every"):
		_counters[key] = int(_counters.get(key, 0)) + 1  # Shown by RunState.counted().
		if int(_counters[key]) < int(trigger.every):
			return false
		_counters[key] = 0
	_turn_uses[key] = int(_turn_uses.get(key, 0)) + 1
	_fight_uses[key] = int(_fight_uses.get(key, 0)) + 1
	return true

