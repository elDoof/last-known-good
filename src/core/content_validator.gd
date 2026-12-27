class_name ContentValidator
extends RefCounted
## Checks every definition against the data language. Returns readable error lines.

const TARGETS := ["enemy", "all", "random", "self", "allies", "all_allies", "ally"]
const EVENTS := ["fight_start", "turn_start", "turn_end", "card_played", "exploit_hit", "enemy_killed", "hit_taken", "hp_lost",
	"firewall_gained", "firewall_broken", "heat_gained", "heat_vented", "overheat", "overclock", "shuffle", "card_drawn",
	"card_discarded", "card_deleted", "card_retrieved", "dodge", "task_started", "task_ended", "status_applied",
	"status_received", "card_stored", "card_loaded", "glitch", "card_corrupted", "enemy_turn_start", "death", "ally_death",
	"player_card_played", "phase"]
const MODS := ["cpu", "ram", "storage", "heat_cap", "cooling", "draw", "hand_max", "damage", "damage_pct", "first_exploit",
	"firewall", "heat_gain", "infection", "charges", "overclock_cpu", "overclock_heat", "overclock_uses", "save_uses",
	"glitch_good", "corrupt_bonus", "shop_discount", "scrap_pct", "heal_pct", "card_choices", "rest_heal", "potion_slots",
	"max_hp", "keep_firewall", "keep_hand", "cpu_carry", "overclock_scrap", "enemy_hp_pct", "enemy_dmg_pct", "elite_hp_pct",
	"boss_hp_pct", "elite_dmg_pct", "boss_dmg_pct", "start_hp_pct", "start_junk", "start_corrupt", "extra_elites",
	"enemy_start_voltage"]
const COUNTERS := ["heat", "heat_room", "cpu", "turn", "hand_size", "cards_played", "exploits_played", "utilities_played",
	"firewall", "missing_hp", "hp", "ram_used", "ram_free", "processes", "peripherals", "running", "draw_size", "discard_size",
	"deleted_size", "storage_size", "infection_total", "enemies", "overclocks", "corrupted_in_hand", "corrupted_in_deck",
	"glitches", "hardware_count", "scrap", "x_cpu", "last_damage", "last_count", "trigger_n", "deck_size", "cards_drawn",
	"firewall_gained", "tasks_ended"]
const CONDS := ["per", "gte", "lte", "eq", "target_has", "self_has", "corrupted", "target_intent", "killed", "stored_this_turn",
	"overclocked", "chance", "not", "all_of"]
const POOLS := ["exploit", "utility", "process", "peripheral", "anomaly", "junk", "common", "uncommon", "rare", "any", "zero_cost"]
const RUN_OPS := ["scrap", "hp", "hp_pct", "max_hp", "add_card", "remove_card", "upgrade_card", "corrupt_card", "cleanse_card",
	"duplicate_card", "transform_card", "hardware", "lose_hardware", "disk", "card_reward", "fight", "lore", "fragment", "flag"]
const REQS := ["scrap_gte", "hp_pct_lte", "hp_pct_gte", "char", "corrupted_gte", "flag", "not_flag", "hardware", "deck_gte",
	"act", "act_gte", "level_gte", "fragments_gte"]
const NEEDS_ID := ["status", "multiply_status", "spread"]

var errors: Array[String] = []


func run() -> Array[String]:
	Content.ensure()
	errors.append_array(Content.load_errors)
	for def: CardDef in Content.cards.values():
		_card(def)
	for def: EnemyDef in Content.enemies.values():
		_enemy(def)
	for def: HardwareDef in Content.hardware_defs.values():
		_triggers("hardware/" + def.id, def.triggers)
		_mods("hardware/" + def.id, def.mods)
		_run_ops("hardware/" + def.id, def.pickup)
		for entry: Dictionary in def.on_run:
			_run_ops("hardware/" + def.id, entry.get("ops", []))
	for def: DiskDef in Content.disks.values():
		_ops("disk/" + def.id, def.ops)
	for def: EventDef in Content.events.values():
		_event(def)
	for entry: Dictionary in Content.encounters:
		for id: String in entry.enemies:
			if not Content.enemies.has(id):
				_fail("encounter/" + str(entry.id), "unknown enemy " + id)
	for region: Dictionary in Content.regions.values():
		_triggers("region/" + region.id, region.triggers)
		_mods("region/" + region.id, region.mods)
	for character: Dictionary in Content.characters.values():
		_triggers("character/" + character.id, character.triggers)
		_mods("character/" + character.id, character.mods)
		for id: String in character.deck:
			if not Content.cards.has(id):
				_fail("character/" + character.id, "unknown card " + id)
	for entry: Dictionary in Content.levels + Content.daily_mods:
		_mods("rule/" + str(entry.name), entry.mods)
	return errors


func _fail(where: String, what: String) -> void:
	errors.append("%s: %s" % [where, what])


func _card(def: CardDef) -> void:
	var where := "card/" + def.id
	if not def.type in ["exploit", "utility", "process", "peripheral", "anomaly", "junk"]:
		_fail(where, "bad type " + def.type)
	if not def.target in ["enemy", "none"]:
		_fail(where, "bad target " + def.target)
	if def.char != "junk" and def.up.is_empty():
		_fail(where, "has no upgrade")
	if def.type == "peripheral" and def.charges <= 0:
		_fail(where, "peripheral without charges")
	for key: String in def.up:
		if not (key in def):
			_fail(where, "unknown upgrade key " + key)
	for source: Dictionary in [{}, def.up]:
		for key: String in ["ops", "on_end", "drawn", "held"]:
			_ops(where, source.get(key, def.get(key)))
		for key: String in ["triggers", "stored"]:
			_triggers(where, source.get(key, def.get(key)))
		_mods(where, source.get("mods", def.mods))


func _enemy(def: EnemyDef) -> void:
	var where := "enemy/" + def.id
	var ais := [def.ai] + def.phases.filter(func(p: Dictionary) -> bool: return p.has("ai")).map(func(p: Dictionary) -> Dictionary: return p.ai)
	for ai: Dictionary in ais:
		var ids: Array = ai.get("order", []) if ai.get("type", "") == "cycle" else ai.get("weights", {}).keys()
		if ids.is_empty():
			_fail(where, "ai has no moves")
		for id: String in ids + ([ai.first] if ai.has("first") else []):
			if not def.moves.has(id):
				_fail(where, "ai uses missing move " + id)
	for id: String in def.moves:
		var move: Dictionary = def.moves[id]
		if not move.has("name"):
			_fail(where, "move %s has no name" % id)
		if move.has("next") and not def.moves.has(move.next):
			_fail(where, "missing next move " + str(move.next))
		_ops(where + "/" + id, move.get("ops", []))
	_ops(where, def.start)
	_triggers(where, def.triggers)
	for p: Dictionary in def.phases:
		_ops(where, p.get("ops", []))


func _ops(where: String, ops: Variant) -> void:
	if not (ops is Array):
		_fail(where, "ops is not a list")
		return
	for op: Variant in ops:
		if not (op is Dictionary) or not op.has("op"):
			_fail(where, "bad op entry %s" % op)
			continue
		_op(where, op)


func _op(where: String, op: Dictionary) -> void:
	var name := str(op.op)
	if name.begins_with("_") or not (CombatOps.HANDLERS.has(name) or CardOps.HANDLERS.has(name)):
		_fail(where, "unknown op " + name)
	if op.has("target") and not op.target in TARGETS:
		_fail(where, "bad target " + str(op.target))
	if name in NEEDS_ID and not _is_status(op.get("id", "")):
		_fail(where, "bad status '%s'" % op.get("id", ""))
	for key: String in ["n", "times", "x"]:
		if op.has(key):
			_amount(where, op[key])
	if op.has("card") and not Content.cards.has(op.card):
		_fail(where, "unknown card " + str(op.card))
	if op.has("enemy") and not Content.enemies.has(op.enemy):
		_fail(where, "unknown enemy " + str(op.enemy))
	if op.has("pool") and not op.pool in POOLS:
		_fail(where, "bad pool " + str(op.pool))
	if op.has("cond"):
		_cond(where, op.cond)
	for key: String in ["ops", "then", "else"]:
		if op.has(key):
			_ops(where, op[key])
	for option: Variant in op.get("options", []):
		_ops(where, option)


func _is_status(id: Variant) -> bool:
	return id in CombatOps.BUFFS or id in CombatOps.DEBUFFS


func _amount(where: String, raw: Variant) -> void:
	if raw is Dictionary:
		_counter(where, str(raw.get("per", "")))
	elif not (raw is int or raw is float):
		_fail(where, "bad amount %s" % raw)


func _counter(where: String, name: String) -> void:
	for prefix: String in ["self:", "target:"]:
		if name.begins_with(prefix):
			var rest := name.substr(prefix.length())
			if not _is_status(rest) and not rest in ["firewall", "missing_hp", "hp"]:
				_fail(where, "bad counter " + name)
			return
	if not name in COUNTERS:
		_fail(where, "bad counter '%s'" % name)


func _cond(where: String, d: Variant) -> void:
	if not (d is Dictionary):
		_fail(where, "bad condition %s" % d)
		return
	for key: String in d:
		if not key in CONDS:
			_fail(where, "unknown condition " + key)
	if d.has("per"):
		_counter(where, str(d.per))
	if d.has("not"):
		_cond(where, d["not"])
	for sub: Variant in d.get("all_of", []):
		_cond(where, sub)


func _triggers(where: String, list: Variant) -> void:
	for trigger: Dictionary in list:
		if not trigger.get("on", "") in EVENTS:
			_fail(where, "unknown trigger " + str(trigger.get("on", "")))
		if trigger.has("if"):
			_cond(where, trigger["if"])
		_ops(where, trigger.get("ops", []))


func _mods(where: String, list: Variant) -> void:
	for entry: Dictionary in list:
		if not entry.get("mod", "") in MODS:
			_fail(where, "unknown mod " + str(entry.get("mod", "")))
		if entry.has("if"):
			_cond(where, entry["if"])


func _run_ops(where: String, ops: Array) -> void:
	for op: Dictionary in ops:
		if not op.get("op", "") in RUN_OPS:
			_fail(where, "unknown run op " + str(op.get("op", "")))
		if op.has("card") and not Content.cards.has(op.card):
			_fail(where, "unknown card " + str(op.card))
		if op.op == "hardware" and op.has("id") and not Content.hardware_defs.has(op.id):
			_fail(where, "unknown hardware " + str(op.id))
		if op.op == "disk" and op.has("id") and not Content.disks.has(op.id):
			_fail(where, "unknown disk " + str(op.id))
		if op.op == "lore" and not Content.lore.has(op.id):
			_fail(where, "unknown lore " + str(op.id))
		for id: String in op.get("enemies", []):
			if not Content.enemies.has(id):
				_fail(where, "unknown enemy " + id)


func _event(def: EventDef) -> void:
	var where := "event/" + def.id
	_req(where, def.req)
	if not def.pages.has("start"):
		_fail(where, "no start page")
	for page: Dictionary in def.pages.values():
		for choice: Dictionary in page.get("choices", []):
			_req(where, choice.get("req", {}))
			_run_ops(where, choice.get("ops", []))
			for branch: Dictionary in choice.get("random", [choice]):
				_run_ops(where, branch.get("ops", []))
				var goto := str(branch.get("goto", "end"))
				if goto != "end" and not def.pages.has(goto):
					_fail(where, "missing page " + goto)


func _req(where: String, req: Dictionary) -> void:
	for key: String in req:
		if not key in REQS:
			_fail(where, "unknown requirement " + key)
