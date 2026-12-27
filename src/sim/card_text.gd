class_name CardText
extends RefCounted
## Turns effects into English. Text is generated from the same data the engine runs, so it is always true.
## In a fight, numbers show their real value: green when raised, red when lowered.

const UP := "#2f7d3a"
const DOWN := "#b23a24"

const STATUS_NAMES := {"voltage": "Voltage", "shielding": "Shielding", "exposed": "Exposed", "throttled": "Throttled",
	"leaky": "Leaky", "infection": "Infection", "lag": "Lag", "backdoor": "Backdoor", "phase": "Phase", "stealth": "Stealth",
	"retaliate": "Retaliate", "insulated": "Insulated", "repair": "Self-Repair", "fork": "Fork", "spoofed": "Spoofed",
	"overvolt": "Overvolt", "encrypted": "Encrypted", "hardened": "Hardened"}

const COUNTER_NAMES := {"heat": "Heat", "heat_room": "Heat below capacity", "cpu": "unspent CPU", "turn": "turn elapsed",
	"hand_size": "card in hand", "cards_played": "card played this turn", "exploits_played": "exploit played this turn",
	"utilities_played": "utility played this turn", "firewall": "Firewall", "missing_hp": "missing Integrity", "hp": "Integrity",
	"ram_used": "RAM in use", "ram_free": "free RAM", "processes": "running process", "peripherals": "running peripheral",
	"running": "running task", "draw_size": "card in your draw pile", "discard_size": "card in your discard pile",
	"deleted_size": "deleted card", "storage_size": "stored card", "infection_total": "Infection on all enemies",
	"enemies": "enemy", "overclocks": "Overclock this fight", "corrupted_in_hand": "corrupted card in hand",
	"corrupted_in_deck": "corrupted card you have", "glitches": "glitch this turn", "hardware_count": "hardware installed",
	"scrap": "scrap", "x_cpu": "CPU spent", "last_damage": "damage dealt", "last_count": "card moved this way", "trigger_n": "point",
	"deck_size": "card in your deck", "cards_drawn": "card drawn this turn", "firewall_gained": "Firewall gained this turn",
	"tasks_ended": "task ended this turn"}

const KEYWORD_NAMES := {"delete": "Delete", "volatile": "Volatile", "resident": "Resident", "autorun": "Autorun",
	"unplayable": "Unplayable"}

const EVENT_PHRASES := {"fight_start": "at the start of each fight", "turn_start": "at the start of your turn",
	"turn_end": "at the end of your turn", "exploit_hit": "when your attack hits", "enemy_killed": "when an enemy dies",
	"hit_taken": "when you are attacked", "hp_lost": "when you lose Integrity", "firewall_gained": "when you gain Firewall",
	"firewall_broken": "when your Firewall breaks", "heat_gained": "when you gain Heat", "heat_vented": "when you lose Heat",
	"overheat": "when you Overheat", "overclock": "when you Overclock", "shuffle": "when you shuffle your deck",
	"task_started": "when you start a task", "task_ended": "when a task ends", "status_applied": "when you apply a status",
	"status_received": "when you receive a status", "glitch": "when a glitch happens", "dodge": "when you Phase a hit",
	"enemy_turn_start": "at the start of the enemy turn"}

const UNCOUNTED := ["heat", "firewall", "hp", "missing_hp", "scrap", "cpu", "ram_free", "ram_used", "heat_room",
	"infection_total", "hardware_count", "x_cpu", "last_damage", "firewall_gained", "last_count"]

const CARD_EVENT_VERBS := {"card_played": "play", "card_drawn": "draw", "card_discarded": "discard", "card_deleted": "Delete",
	"card_retrieved": "retrieve", "card_stored": "Save", "card_loaded": "Load", "card_corrupted": "corrupt"}


static func describe(inst: CardInst, c: Combat = null, target: Unit = null) -> String:
	if c != null:
		return c.as_played(inst, _describe.bind(inst, c, target))
	return _describe(inst, c, target)


static func _describe(inst: CardInst, c: Combat, target: Unit) -> String:
	var v := {"inst": inst, "c": c, "target": target, "mult": inst.number_mult(c.mod("corrupt_bonus") if c != null else 0.0), "kind": "card"}
	if inst.def.text != "":
		return _keywords(inst, _fill_override(str(inst.field("text")), inst, v))
	var lines: Array[String] = []
	var body := ops_text(inst.ops(), v)
	if body != "":
		lines.append(body)
	v.kind = "task"
	if inst.def.type == "peripheral":
		lines.append("[b]%d charges[/b]" % int(inst.field("charges")))
	lines.append_array(_trigger_lines(inst.field("triggers"), v))
	lines.append_array(mods_lines(inst.field("mods"), "While running, "))
	_append_zone(lines, "When it ends, ", inst.field("on_end"), v)
	_append_zone(lines, "When drawn, ", inst.field("drawn"), v)
	_append_zone(lines, "If in hand at end of turn, ", inst.field("held"), v)
	for line in _trigger_lines(inst.field("stored"), v):
		lines.append("[i]While stored:[/i] " + _lower_first(line))
	return _keywords(inst, "\n".join(lines))


static func describe_hardware(def: HardwareDef) -> String:
	if def.text != "":
		return def.text
	var v := _plain("hardware")
	var lines: Array[String] = mods_lines(def.mods, "")
	lines.append_array(_trigger_lines(def.triggers, v))
	if not def.pickup.is_empty():
		lines.append("On pickup: " + _lower_first(run_ops_text(def.pickup)))
	for entry: Dictionary in def.on_run:
		var when: String = {"rest": "At each Maintenance Bay, ", "shop": "When you enter a Vendor, ", "fight_won": "After each fight, ",
			"card_added": "When you add a card to your deck, ", "node": "At each new node, "}.get(entry.on, "")
		lines.append(when + _lower_first(run_ops_text(entry.ops)))
	return "\n".join(lines)


static func describe_disk(def: DiskDef) -> String:
	return def.text if def.text != "" else ops_text(def.ops, _plain("disk"))


static func _plain(kind: String) -> Dictionary:
	return {"inst": null, "c": null, "target": null, "mult": 1.0, "kind": kind}


static func _keywords(inst: CardInst, body: String) -> String:
	var words: Array[String] = []
	for keyword: String in KEYWORD_NAMES:
		if inst.has_keyword(keyword):
			words.append("[b]%s.[/b]" % KEYWORD_NAMES[keyword])
	return body if words.is_empty() else (" ".join(words) + ("\n" + body if body != "" else ""))


static func _append_zone(lines: Array[String], lead: String, ops: Array, v: Dictionary) -> void:
	if not ops.is_empty():
		lines.append(lead + _clause(ops, v))


## "{0}" in an override refers to the nth number in op order.
static func _fill_override(text: String, inst: CardInst, v: Dictionary) -> String:
	var values: Array[String] = []
	_collect_numbers(inst.ops(), v, values)
	for key: String in ["triggers", "stored"]:
		for trigger: Dictionary in inst.field(key):
			_collect_numbers(trigger.ops, v, values)
	for key: String in ["on_end", "drawn", "held"]:
		_collect_numbers(inst.field(key), v, values)
	for i in values.size():
		text = text.replace("{%d}" % i, values[i])
	return text


static func _collect_numbers(ops: Array, v: Dictionary, into: Array[String]) -> void:
	for op: Dictionary in ops:
		if op.has("n"):
			into.append(_number(op, v))
		for key: String in ["ops", "then", "else"]:
			if op.has(key):
				_collect_numbers(op[key], v, into)


# --- Numbers ----------------------------------------------------------------------------------------

static func _number(op: Dictionary, v: Dictionary, absolute := false) -> String:
	var raw: Variant = op.get("n", 1)
	if raw is Dictionary:
		raw = raw.get("base", 0) if float(raw.get("base", 0)) != 0 else raw.get("x", 1)
		if float(raw) > 0 and float(raw) < 1:
			raw = 1  # "1 for every 50 scrap"
	var base := int(raw)
	var shown := _scale(op, base, v)
	if v.c != null and v.kind in ["card", "task"]:
		shown = _live(op, shown, v)
	if absolute:
		base = absi(base)
		shown = absi(shown)
	if shown == base:
		return str(shown)
	return "[color=%s]%d[/color]" % [UP if shown > base else DOWN, shown]


static func _scale(op: Dictionary, n: int, v: Dictionary) -> int:
	if v.mult == 1.0 or not (op.op in CombatOps.SCALED):
		return n
	return ceili(n * v.mult) if n > 0 else floori(n * v.mult)


static func _live(op: Dictionary, n: int, v: Dictionary) -> int:
	var c: Combat = v.c
	if op.op == "damage":
		var card: CardInst = v.inst
		var ctx := c.make_ctx(c.player, v.target, v.kind, {"card": card})
		ctx.stealth = card.def.type == "exploit" and c.player.status("stealth") > 0
		return CombatOps.attack_value(c, ctx, v.target, n)
	if op.op == "firewall" and op.get("target", "self") == "self":
		return CombatOps.firewall_value(c, c.player, n, {"kind": v.kind})
	return n


## " per Heat" or ", plus 2 per Heat" for scaling amounts, with the live total in a fight.
static func _per(op: Dictionary, v: Dictionary, key := "n") -> String:
	var raw: Variant = op.get(key)
	if not (raw is Dictionary):
		return ""
	var x := float(raw.get("x", 1))
	var unit := counter_name(str(raw.per))
	var notes: Array[String] = []
	if v.c != null and not str(raw.per) in ["last_damage", "last_count", "trigger_n", "x_cpu"]:
		notes.append("now %d" % Amounts.value(raw, v.c, {"src": v.c.player, "target": v.target, "card": v.inst}))
	if raw.has("max"):
		notes.append("up to %d" % int(raw.max))
	var note := "" if notes.is_empty() else " (%s)" % ", ".join(notes)
	var has_base := float(raw.get("base", 0)) != 0
	if x > 0 and x < 1:
		var every := "%d %s" % [roundi(1.0 / x), _plural_unit(str(raw.per), unit)]
		return "%s for every %s%s" % [", plus 1" if has_base else "", every, note]
	if has_base:
		return ", %s %s per %s%s" % ["plus" if x > 0 else "minus", _trim(absf(x)), unit, note]
	return " per %s%s" % [unit, note]


static func _trim(x: float) -> String:
	return str(int(x)) if x == floorf(x) else str(x)


static func counter_name(name: String) -> String:
	if name.begins_with("self:"):
		return "%s on you" % STATUS_NAMES.get(name.substr(5), name)
	if name.begins_with("target:"):
		var rest := name.substr(7)
		var plain := {"firewall": "Firewall", "missing_hp": "missing Integrity", "hp": "Integrity"}
		return "%s on the target" % STATUS_NAMES.get(rest, plain.get(rest, rest))
	return COUNTER_NAMES.get(name, "<?%s>" % name)


static func _times(op: Dictionary, v: Dictionary) -> String:
	var raw: Variant = op.get("times", 1)
	if raw is Dictionary:
		if raw.per == "x_cpu" and float(raw.get("x", 1)) == 1:
			return " X times" if int(raw.get("base", 0)) == 0 else " X+%d times" % int(raw.base)
		var lead := " %d time%s" % [int(raw.base), "" if int(raw.base) == 1 else "s"] if int(raw.get("base", 0)) > 0 else ""
		if lead != "":
			return lead + ", plus once per " + counter_name(str(raw.per))
		return " once" + _per(op, v, "times")
	if int(raw) == 2:
		return " twice"
	return "" if int(raw) == 1 else " %d times" % int(raw)


# --- Effects ----------------------------------------------------------------------------------------

static func ops_text(ops: Array, v: Dictionary) -> String:
	var parts: Array[String] = []
	for op: Dictionary in ops:
		var part := op_text(op, v)
		if part != "":
			parts.append(part)
	return " ".join(parts)


## Effects that hang on a condition or an event, as one clause: "gain 1 CPU and draw 1." As separate sentences it would
## be unclear how many of them depend on it.
static func _clause(ops: Array, v: Dictionary) -> String:
	var parts: Array[String] = []
	for op: Dictionary in ops:
		var part := op_text(op, v)
		if ". " in part:  # Several sentences by itself, so it cannot be joined.
			return _lower_first(ops_text(ops, v))
		if part != "":
			var words := _lower_first(part.trim_suffix("."))
			var repeats_verb := not parts.is_empty() and words.begins_with("gain ") and (parts[-1].begins_with("gain ") or parts[-1][0].is_valid_int())
			parts.append(words.trim_prefix("gain ") if repeats_verb else words)
	if parts.size() < 2:
		return "".join(parts) + "."
	return ", ".join(parts.slice(0, -1)) + " and " + parts[-1] + "."


static func _where(op: Dictionary, fallback: String, to := " to ") -> String:
	match str(op.get("target", fallback)):
		"all": return to + "all enemies"
		"random": return to + "a random enemy"
		"self": return to + "yourself"
	return ""


static func op_text(op: Dictionary, v: Dictionary) -> String:
	var n := _number(op, v)
	var per := _per(op, v)
	match str(op.op):
		"damage", "hurt":
			var pierce := " Ignores Firewall." if op.get("pierce", false) else ""
			return "Deal %s damage%s%s%s.%s" % [n, _where(op, "enemy"), _times(op, v), per, pierce]
		"lose_hp": return ("Lose %s Integrity%s." % [n, per]) if op.get("target", "self") == "self" else "Remove %s Integrity%s%s." % [n, _where(op, "enemy", " from "), per]
		"firewall": return "Gain %s [b]Firewall[/b]%s." % [n, per]
		"heal": return "Repair %s%s." % [n, per if per != "" else " Integrity"]
		"max_hp": return "%s maximum Integrity by %s%s." % ["Raise" if _raw(op) >= 0 else "Lower", _number(op, v, true), per]
		"heat": return "%s %s [b]Heat[/b]%s." % ["Gain" if _raw(op) >= 0 else "Vent", _number(op, v, true), per]
		"set_heat": return "Set your [b]Heat[/b] to %s." % (n if not op.n is Dictionary else "your " + counter_name(str(op.n.per)))
		"cpu": return "%s %s CPU%s." % ["Gain" if _raw(op) >= 0 else "Lose", _number(op, v, true), per]
		"cpu_next": return "%s %s CPU next turn%s." % ["Gain" if _raw(op) >= 0 else "Lose", _number(op, v, true), per]
		"draw": return "Draw %s%s." % [n, per]
		"draw_next": return "Draw %s %s next turn%s." % [_number(op, v, true), "more" if _raw(op) >= 0 else "fewer", per]
		"ram": return "%s %s RAM this fight%s." % ["Gain" if _raw(op) >= 0 else "Lose", _number(op, v, true), per]
		"slots": return "%s %s Storage this fight." % ["Gain" if _raw(op) >= 0 else "Lose", _number(op, v, true)]
		"status": return _status_text(op, v, n, per)
		"scrap": return "%s %s scrap%s." % ["Gain" if _raw(op) >= 0 else "Lose", _number(op, v, true), per]
		"glitch": return "Roll %s %sglitch%s%s." % [n, "good " if op.get("good", false) else "", "" if _raw(op) == 1 else "es", per]
		"end_turn": return "End your turn."
		"extra_turn": return "Take another turn."
		"repeat": return "%s times%s: %s" % [n, per, _lower_first(ops_text(op.ops, v))]
		"random_of":
			var choices: Array = (op.options as Array).map(func(o: Array) -> String: return _lower_first(ops_text(o, v)).trim_suffix("."))
			return "At random: %s." % "; or ".join(choices)
		"if":
			var otherwise: String = " Otherwise, " + _clause(op["else"], v) if not (op.get("else", []) as Array).is_empty() else ""
			return "If %s, %s%s" % [cond_text(op.cond), _clause(op.then, v), otherwise]
	return _op_text_more(op, v, n, per)


static func _raw(op: Dictionary) -> float:
	var raw: Variant = op.get("n", 1)
	if raw is Dictionary:
		return float(raw.get("base", 0)) if float(raw.get("base", 0)) != 0 else float(raw.get("x", 1))
	return float(raw)


static func _status_text(op: Dictionary, v: Dictionary, n: String, per: String) -> String:
	var name := "[b]%s[/b]" % STATUS_NAMES.get(op.id, "<?%s>" % op.id)
	var target := str(op.get("target", "enemy" if op.id in CombatOps.DEBUFFS else "self"))
	var lowered := _raw(op) < 0
	if target == "self":
		return "%s %s %s%s." % ["Lose" if lowered else "Gain", _number(op, v, true), name, per]
	if lowered:
		return "Remove %s %s%s%s." % [_number(op, v, true), name, _where(op, "enemy", " from "), per]
	return "Apply %s %s%s%s." % [n, name, _where(op, "enemy"), per]


static func _op_text_more(op: Dictionary, v: Dictionary, n: String, per: String) -> String:
	match str(op.op):
		"multiply_status":
			if float(op.x) == 1.5:
				return "Raise [b]%s[/b]%s by half." % [STATUS_NAMES[op.id], {"self": " on yourself", "all": " on all enemies"}.get(op.get("target", "enemy"), " on the target")]
			var verb: String = {2.0: "Double", 3.0: "Triple", 0.5: "Halve"}.get(float(op.x), "Multiply by %s" % _trim(float(op.x)))
			return "%s %s[b]%s[/b]%s." % [verb, "your " if op.get("target", "enemy") == "self" else "the target's " if op.get("target", "enemy") == "enemy" else "", STATUS_NAMES[op.id], _where(op, "enemy", " on ") if op.get("target", "enemy") != "self" else ""]
		"clear_status":
			var what: String = "[b]%s[/b]" % STATUS_NAMES[op.id] if op.has("id") else ("all debuffs" if op.get("kind", "debuff") == "debuff" else "all buffs")
			return "Remove %s from %s." % [what, {"self": "yourself", "all": "all enemies", "random": "a random enemy"}.get(op.get("target", "self"), "the target")]
		"spread": return "Copy %s [b]%s[/b] to all other enemies." % ["your" if op.get("target", "") == "self" else "its", STATUS_NAMES[op.id]]
		"detonate":
			var id := str(op.get("id", "infection"))
			var times := "" if float(op.get("x", 1)) == 1 else " %s times" % _trim(float(op.x))
			var used := " and remove it" if op.get("consume", true) else ""
			return "Deal damage equal to%s %s [b]%s[/b]%s. Ignores Firewall." % [times, {"all": "each enemy's", "random": "a random enemy's"}.get(op.get("target", "enemy"), "the target's"), STATUS_NAMES[id], used]
		"steal_firewall": return "Steal %s Firewall." % {"all": "all enemies'", "random": "a random enemy's"}.get(op.get("target", "enemy"), "the target's")
		"strip_firewall": return "Remove %s Firewall." % {"all": "all enemies'", "random": "a random enemy's"}.get(op.get("target", "enemy"), "the target's")
		"scramble": return "Reroll %s intent." % {"all": "every enemy's", "random": "a random enemy's"}.get(op.get("target", "enemy"), "the target's")
		"execute": return "Destroy %s below %d%% Integrity. Bosses take 20 damage instead." % [{"all": "all enemies", "random": "a random enemy"}.get(op.get("target", "enemy"), "the target if it is"), roundi(float(op.pct) * 100)]
		"play_top": return "Run the top %s of your draw pile%s." % ["card" if n == "1" else n + " cards", per]
		"replay_last": return "Replay the last card you played."
		"run_tasks": return "[b]Fire[/b] all your %s%s%s." % [{"process": "processes", "peripheral": "peripherals"}.get(op.get("kind", "any"), "tasks"), "" if _raw(op) == 1 else " %s times" % n, per]
		"recharge": return "All peripherals gain %s charge%s%s." % [n, "" if n == "1" else "s", per]
		"install": return "Start %s%s." % ["a copy of %s" % _card_name(op) if op.has("card") else "a random process", " without using RAM" if op.get("free_ram", false) else ""]
	return _pile_text(op, v, n, per)


static func _card_name(op: Dictionary) -> String:
	return "[b]%s%s[/b]" % [Content.card(str(op.card)).name, "+" if op.get("upgraded", false) else ""]


static func _filter_noun(op: Dictionary, one: bool) -> String:
	var filter: Dictionary = op.get("filter", {})
	var noun: String = filter.get("type", "card") if filter.get("type", "") != "utility" else ("utility" if one else "utilitie")
	if filter.get("char", "") == "junk":
		noun = "Junk card"
	if noun in ["process"] and not one:
		noun = "processe"
	var lead := ""
	if filter.has("cost"):
		lead = "%d-cost " % int(filter.cost)
	if filter.has("corrupted"):
		lead += "corrupted " if filter.corrupted else "clean "
	if filter.has("rarity"):
		lead += str(filter.rarity) + " "
	return lead + noun + ("" if one else "s")


const PILES := {"draw": "your draw pile", "discard": "your discard pile", "deleted": "the deleted pile", "hand": "your hand"}


## "a card from your discard pile", or just "your discard pile" when all of it is meant.
static func _selection_from(op: Dictionary, n: String) -> String:
	var pile := str(op.get("from", "hand"))
	if op.get("mode", "") == "all" and not op.has("filter"):
		return PILES[pile]
	return _selection(op, n) + (" from " + PILES[pile] if pile != "hand" else "")


## "a card", "2 random cards", "all exploits" for ops that select from a pile.
static func _selection(op: Dictionary, n: String) -> String:
	var how := str(op.get("mode", {"hand": "all", "random_hand": "random", "drawn": "drawn"}.get(op.get("what", "choose"), op.get("what", "choose"))))
	var one := n == "1"
	match how:
		"all": return "all %s" % _filter_noun(op, false)
		"drawn": return "the cards drawn this turn"
		"self": return "this card"
		"random": return ("a random %s" if one else n + " random %s") % _filter_noun(op, one)
		"top", "draw_top": return ("the top %s" if one else "the top " + n + " %s") % _filter_noun(op, one)
		"stored": return "a random stored card"
		"last_played": return "the last card you played"
	return ("a %s" if one else n + " %s") % _filter_noun(op, one)


static func _pile_text(op: Dictionary, v: Dictionary, n: String, per: String) -> String:
	var picked := _selection(op, n)
	match str(op.op):
		"discard": return "Discard %s%s." % [_selection_from(op, n), per]
		"delete": return "[b]Delete[/b] %s%s." % [_selection_from(op, n), per]
		"retrieve":
			var to := "your hand" if op.get("to", "hand") == "hand" else "the top of your draw pile"
			return "Return %s from %s to %s%s." % [picked, PILES[op.get("from", "discard")], to, per]
		"store": return "[b]Save[/b] %s%s to Storage." % [picked, " from your discard pile" if op.get("from", "hand") == "discard" else ""]
		"upgrade": return "Patch %s for this fight." % picked
		"corrupt": return "[b]Corrupt[/b] %s%s for this fight." % [picked, " of your draw pile" if op.get("what", "") == "draw_top" else ""]
		"cleanse": return "Cleanse %s for this fight." % picked
		"mutate": return "[b]Mutate[/b] %s." % picked
		"cost":
			var sel := _selection(op.merged({"n": 1}, true), str(int(op.get("count", 1))))
			var span: String = {"fight": "this fight", "played": "until played"}.get(op.get("until", "turn"), "this turn")
			return "%s cost%s %s %s %s." % [_upper_first(sel), "" if op.get("what", "") in ["hand", "drawn"] else "s", _number(op, v, true), "less" if _raw(op) < 0 else "more", span]
		"end_tasks":
			var which: String = {"all": "all your tasks", "random": "a random task"}.get(op.get("mode", "choose"), "a task" if n == "1" else n + " tasks")
			var then: Array = op.get("then", [])
			var lead := " If you do, " if op.get("mode", "choose") != "all" and n == "1" else " For each, "
			return "End %s.%s" % [which, "" if then.is_empty() else lead + _clause(then, v)]
		"add_card", "copy": return _add_text(op, n, per)
	return "<?%s>" % op.op


static func _add_text(op: Dictionary, n: String, per: String) -> String:
	const TO := {"hand": "your hand", "draw": "your draw pile", "discard": "your discard pile"}
	var one := n == "1"
	var what := ""
	if op.op == "copy":
		what = "%s of %s" % ["a copy" if one else n + " copies", _selection(op.merged({"n": 1}, true), "1")]
		if op.get("free", false) and op.get("what", "choose") == "choose":
			what = what.replace(" of a ", " of a different ")
	elif op.has("card"):
		what = _card_name(op) if one else "%s %s" % [n, _card_name(op)]
	else:
		var pool := str(op.get("pool", "any")).replace("zero_cost", "0-cost").replace("any", "").replace("junk", "Junk")
		var noun := pool if pool in ["exploit", "utility", "process", "peripheral", "anomaly"] else (pool + " card").strip_edges()
		var plural: String = {"utility": "utilities", "process": "processes", "anomaly": "anomalies"}.get(noun, noun + "s")
		what = "a random %s" % noun if one else "%s random %s" % [n, plural]
	if op.get("corrupt", false):
		what += " (corrupted)"
	var tail := ""
	if op.get("free", false):
		tail += " It costs 0." if one else " They cost 0."
		if op.op == "copy" and op.get("what", "") == "last_played":
			tail += " Does not copy itself."
	if op.get("volatile", false):
		tail += " [b]Volatile[/b]."
	return "Add %s to %s%s.%s" % [what, TO[op.get("to", "hand")], per, tail]


# --- Conditions, triggers, mods ---------------------------------------------------------------------

static func cond_text(d: Dictionary) -> String:
	if d.has("not"):
		var inner: Dictionary = d["not"]
		if inner.has("target_has"):
			return "the target has no %s" % STATUS_NAMES[inner.target_has]
		if inner.has("self_has"):
			return "you have no %s" % STATUS_NAMES[inner.self_has]
		return "not (%s)" % cond_text(inner)
	if d.has("all_of"):
		return " and ".join((d.all_of as Array).map(func(s: Dictionary) -> String: return cond_text(s)))
	if d.has("per"):
		return _compare_text(d)
	if d.has("target_has"):
		return "the target has %s" % STATUS_NAMES[d.target_has]
	if d.has("self_has"):
		return "you have %s" % STATUS_NAMES[d.self_has]
	if d.has("corrupted"):
		return "the card is %scorrupted" % ("" if d.corrupted else "not ")
	if d.has("target_intent"):
		return "the target intends to %s" % {"attack": "attack"}.get(d.target_intent, "use " + str(d.target_intent))
	if d.has("killed"):
		return "this kills" if d.killed else "it survives"
	if d.has("stored_this_turn"):
		return "you Saved a card this turn"
	if d.has("overclocked"):
		return "you Overclocked this turn" if d.overclocked else "you have not Overclocked this turn"
	if d.has("chance"):
		return "a %d%% chance succeeds" % roundi(float(d.chance) * 100)
	return "<?cond>"


static func _compare_text(d: Dictionary) -> String:
	if str(d.per) == "last_count" and int(d.get("gte", 0)) == 1:
		return "you do"
	var name := counter_name(str(d.per))
	var noun := _plural_unit(str(d.per), name)
	if d.has("eq"):
		return "you have no %s" % noun if int(d.eq) == 0 else "you have exactly %d %s" % [int(d.eq), noun]
	if d.has("gte") and d.has("lte"):
		return "you have %d to %d %s" % [int(d.gte), int(d.lte), noun]
	if d.has("gte"):
		return "you have at least %d %s" % [int(d.gte), noun if int(d.gte) != 1 else name]
	if int(d.lte) == 0:
		return "you have no %s" % noun
	return "you have at most %d %s" % [int(d.lte), noun if int(d.lte) != 1 else name]


static func _plural_unit(per: String, unit: String) -> String:
	return unit if per in UNCOUNTED or per.contains(":") else _pluralise(unit)


static func _pluralise(name: String) -> String:
	for pair: Array in [["card ", "cards "], ["exploit ", "exploits "], ["utility ", "utilities "], ["task ", "tasks "], ["glitch ", "glitches "], ["turn ", "turns "], ["Overclock ", "Overclocks "]]:
		if (name + " ").contains(pair[0]):
			return (name + " ").replace(pair[0], pair[1]).strip_edges()
	return {"enemy": "enemies", "running process": "running processes"}.get(name, name + "s")


static func _trigger_lines(list: Array, v: Dictionary) -> Array[String]:
	var out: Array[String] = []
	for trigger: Dictionary in list:
		var lead := _event_text(trigger)
		if trigger.has("if"):
			lead += ", if " + cond_text(trigger["if"])
		var tail := ""
		if trigger.has("limit"):
			tail = " (%s per turn)" % ("Once" if int(trigger.limit) == 1 else "%d times" % int(trigger.limit))
		if trigger.has("per_fight"):
			tail += " (%s per fight)" % ("Once" if int(trigger.per_fight) == 1 else "%d times" % int(trigger.per_fight))
		out.append("%s, %s%s" % [_upper_first(lead), _clause(trigger.ops, v), tail])
	return out


static func _event_text(trigger: Dictionary) -> String:
	var on := str(trigger.on)
	var every := int(trigger.get("every", 1))
	if CARD_EVENT_VERBS.has(on):
		var noun: String = str(trigger.get("type", "card")).replace("junk", "Junk card")
		var article := "an" if noun[0] in "aeiou" and noun != "utility" else "a"
		var what := "%s %s" % [article, noun] if every == 1 else "every %s %s" % [_ordinal(every), noun]
		return "when you %s %s" % [CARD_EVENT_VERBS[on], what] if every == 1 else "for %s you %s" % [what, CARD_EVENT_VERBS[on]]
	var phrase: String = EVENT_PHRASES.get(on, "<?%s>" % on)
	if trigger.has("id") and on.begins_with("status_"):
		phrase = "when you %s %s" % ["apply" if on == "status_applied" else "receive", STATUS_NAMES.get(trigger.id, trigger.id)]
	elif trigger.has("id") and on == "glitch":
		phrase = "when a %s glitch happens" % trigger.id
	if trigger.has("type") and on.begins_with("task_"):
		phrase = "when %s %s %s" % ["you start" if on == "task_started" else "a", "a " + str(trigger.type) if on == "task_started" else trigger.type, "" if on == "task_started" else "ends"]
	if every > 1:
		if on == "turn_start" or on == "turn_end":
			return "%s, every %s turn" % [phrase, _ordinal(every)]
		return "every %s time %s" % [_ordinal(every), phrase.trim_prefix("when ")]
	return phrase.strip_edges()


static func _ordinal(n: int) -> String:
	return {2: "2nd", 3: "3rd"}.get(n, "%dth" % n)


static func mods_lines(mods: Array, lead: String) -> Array[String]:
	var out: Array[String] = []
	for entry: Dictionary in mods:
		var line := mod_text(str(entry.mod), float(entry.n))
		if entry.has("if"):
			line = "while %s, %s" % [cond_text(entry["if"]), _lower_first(line)]
		out.append(_upper_first(lead + (_lower_first(line) if lead != "" else line)))
	return out


static func mod_text(name: String, n: float) -> String:
	var signed := ("+" if n >= 0 else "-") + _trim(absf(n))
	var pct := ("+" if n >= 0 else "-") + "%d%%" % roundi(absf(n) * 100)
	match name:
		"cpu": return "%s CPU each turn." % signed
		"ram": return "%s RAM." % signed
		"storage": return "%s Storage slot%s." % [signed, "" if absf(n) == 1 else "s"]
		"heat_cap": return "%s Heat capacity." % signed
		"cooling": return "You cool %s %s Heat each turn." % [_trim(absf(n)), "more" if n >= 0 else "less"]
		"draw": return "Draw %s %s each turn." % [_trim(absf(n)), "more" if n >= 0 else "fewer"]
		"hand_max": return "%s hand size." % signed
		"damage": return "Exploits deal %s %s damage." % [_trim(absf(n)), "more" if n >= 0 else "less"]
		"damage_pct": return "%s attack damage." % pct
		"first_exploit": return "Your first exploit each turn deals %s more damage." % _trim(n)
		"firewall": return "Cards give %s %s Firewall." % [_trim(absf(n)), "more" if n >= 0 else "less"]
		"heat_gain": return "Cards that add Heat add %s %s." % [_trim(absf(n)), "more" if n >= 0 else "less"]
		"infection": return "Apply %s more Infection each time." % _trim(n)
		"charges": return "Peripherals start with %s %s charge%s." % [_trim(absf(n)), "more" if n >= 0 else "fewer", "" if absf(n) == 1 else "s"]
		"overclock_cpu": return "Overclocking gives %s %s CPU." % [_trim(absf(n)), "more" if n >= 0 else "less"]
		"overclock_heat": return "Overclocking adds %s %s Heat." % [_trim(absf(n)), "more" if n >= 0 else "less"]
		"overclock_uses": return "You can Overclock %s more time%s each turn." % [_trim(n), "" if n == 1 else "s"]
	return _mod_text_more(name, n, signed, pct)


static func _mod_text_more(name: String, n: float, signed: String, pct: String) -> String:
	match name:
		"save_uses": return "You can Save %s more card%s each turn." % [_trim(n), "" if n == 1 else "s"]
		"glitch_good": return "Good glitches are %s likely." % ("%d points %s" % [roundi(absf(n) * 100), "more" if n >= 0 else "less"])
		"corrupt_bonus": return "Corrupted cards' numbers are a further %d%% higher." % roundi(n * 100)
		"shop_discount": return "Vendor prices are %d%% %s." % [roundi(absf(n) * 100), "lower" if n >= 0 else "higher"]
		"scrap_pct": return "%s scrap from fights." % pct
		"heal_pct": return "Repairs give you %d%% %s Integrity." % [roundi(absf(n) * 100), "more" if n >= 0 else "less"]
		"card_choices": return "%s card choice%s after fights." % [signed, "" if absf(n) == 1 else "s"]
		"rest_heal": return "Maintenance Bays repair %d%% %s of your Integrity." % [roundi(absf(n) * 100), "more" if n >= 0 else "less"]
		"potion_slots": return "%s disk slot%s." % [signed, "" if absf(n) == 1 else "s"]
		"max_hp": return "%s maximum Integrity." % signed
		"keep_firewall": return "Your Firewall no longer clears each turn."
		"keep_hand": return "You no longer discard your hand at end of turn."
		"cpu_carry": return "Unspent CPU carries over to your next turn."
		"overclock_scrap": return "Overclocking also costs %s scrap." % _trim(n)
	return "%s %s." % [signed, name.replace("_", " ")]


# --- Run effects ------------------------------------------------------------------------------------

static func run_ops_text(ops: Array) -> String:
	var out: Array[String] = []
	var i := 0
	while i < ops.size():
		var same := 1
		while i + same < ops.size() and ops[i + same] == ops[i] and ops[i].op in ["disk", "hardware"]:
			same += 1
		out.append(_run_op_text(ops[i], same))
		i += same
	return " ".join(out)


## `same` is how many equal gains in a row this line stands for.
static func _run_op_text(op: Dictionary, same := 1) -> String:
	var n := int(op.get("n", 1))
	var gain := "Gain" if n >= 0 else "Lose"
	var random := "random " if op.get("mode", "choose") == "random" else ""
	var some := ("a %scard" % random) if n == 1 else "%d %scards" % [n, random]
	match str(op.op):
		"scrap": return "%s %d scrap." % [gain, absi(n)]
		"hp": return "%s %d Integrity." % ["Repair" if n >= 0 else "Lose", absi(n)]
		"hp_pct": return "%s %d%% of your maximum Integrity." % ["Repair" if float(op.n) >= 0 else "Lose", roundi(absf(float(op.n)) * 100)]
		"max_hp": return "%s maximum Integrity by %d." % ["Raise" if n >= 0 else "Lower", absi(n)]
		"add_card": return "Add %s%s to your deck." % [("%d " % n if n > 1 else "") + (_card_name(op) if op.has("card") else "a random %s card" % str(op.get("pool", "")).replace("any", "").strip_edges()), " (corrupted)" if op.get("corrupt", false) else ""]
		"remove_card": return "Remove %s." % some
		"upgrade_card": return "Patch %s." % some
		"corrupt_card": return "Corrupt %s." % some
		"cleanse_card": return "Cleanse %s." % some
		"duplicate_card": return "Duplicate %s." % some
		"transform_card": return "Transform %s." % some
		"hardware":
			var parts := "a random piece of hardware" if same == 1 else "%d random pieces of hardware" % same
			return "Gain %s." % (Content.hardware(op.id).name if op.has("id") else parts)
		"lose_hardware": return "Lose a random piece of hardware."
		"disk":
			var disks := "a random disk" if same == 1 else "%d random disks" % same
			return "Gain %s." % ("a %s disk" % Content.disk(op.id).name if op.has("id") else disks)
		"card_reward": return "Choose a card to add%s." % ("" if n == 1 else ", %d times" % n)
	return ""


static func _lower_first(text: String) -> String:
	if text == "" or text.begins_with("X ") or text.begins_with("CPU"):
		return text
	return text[0].to_lower() + text.substr(1)


static func _upper_first(text: String) -> String:
	return text if text == "" else text[0].to_upper() + text.substr(1)
