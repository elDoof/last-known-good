class_name EnemyHabits
extends RefCounted
## Enemy moves in words, as seen by the one being hit. The signs are the ones the fight shows above the machine.

const PILES := {"draw": "draw pile", "discard": "discard pile", "deleted": "deleted pile", "hand": "hand"}
const FRIENDS := {"all_allies": " for its whole side", "ally": " for a friend"}


static func icon(ops: Array) -> String:
	for op: Dictionary in ops:
		var kind := _kind(op)
		if kind != "":
			return "ui/intent_" + kind
	return "ui/intent_unknown"


static func _kind(op: Dictionary) -> String:
	match str(op.op):
		"damage": return "attack"
		"random_of": return "unknown"
		"if", "repeat":
			var inner: Array = op.get("then", op.get("ops", []))
			return "" if inner.is_empty() else _kind(inner[0])
	return Intents.kind_of(op)


## One sentence per thing the move does.
static func facts(ops: Array) -> String:
	return " ".join(_facts(ops).map(func(line: String) -> String: return line + "."))


static func _facts(ops: Array) -> Array:
	return ops.map(_fact).filter(func(line: String) -> bool: return line != "")


## The same in the middle of a sentence: "hits for 7, adds 3 Heat".
static func _clause(ops: Array) -> String:
	return ", ".join(_facts(ops).map(func(line: String) -> String: return line.left(1).to_lower() + line.substr(1)))


static func _fact(op: Dictionary) -> String:
	var n := _amount(op)
	var tail := _growth(op) + str(FRIENDS.get(op.get("target", ""), ""))
	match str(op.op):
		"damage": return "Hits for %s%s%s%s" % [n, tail, _times(op.get("times", 1)), ", straight past [b]Firewall[/b]" if op.get("pierce", false) else ""]
		"firewall": return "Gains %s [b]Firewall[/b]%s" % [n, tail]
		"heal": return "Repairs %s%s" % [n, tail]
		"lose_hp": return "Breaks itself" if int(op.n) >= 99 else "Loses %s Integrity" % n
		"heat": return "Adds %s [b]Heat[/b]" % n
		"set_heat": return "Sets your [b]Heat[/b] to %s" % n
		"status": return _status(op, n) + tail
		"random_of": return "At random: " + "; ".join(op.options.map(_clause))
		"if": return _branch(op)
		"repeat": return "%s times: %s" % [n, _clause(op.ops)]
		"summon": return "Calls for %s" % (Content.enemy(op.enemy).name if Content.enemies.has(op.enemy) else "help")
	return _fact_about_you(op, n)


static func _fact_about_you(op: Dictionary, n: String) -> String:
	var pile: String = PILES.get(op.get("to", op.get("from", "")), "deck")
	var cards := "a card" if n == "1" else n + " cards"
	match str(op.op):
		"add_card": return "Puts %s %s in your %s" % [n, Content.card(op.card).name if Content.cards.has(op.card) else "Junk", pile]
		"copy": return "Puts %s copies of your last card in your %s" % [n, pile]
		"delete": return "Deletes %s from your %s" % [cards, pile]
		"retrieve": return "Puts %s back in your hand" % cards
		"corrupt": return "Corrupts %s in your draw pile" % cards
		"lock_card": return "Locks %s in your hand" % cards
		"steal_card": return "Takes a card"
		"steal_scrap": return "Takes %s scrap" % n
		"steal_firewall": return "Takes your [b]Firewall[/b]"
		"strip_firewall": return "Removes your [b]Firewall[/b]"
		"cpu_next": return "%s %s CPU next turn" % ["Gives you" if int(op.n) > 0 else "Costs you", n]
		"draw_next": return "You draw %s %s next turn" % [n, "more" if int(op.n) > 0 else "fewer"]
		"ram": return "%s %s RAM for the fight" % ["Gives you" if int(op.n) > 0 else "Takes", n]
		"end_tasks": return "Ends all your tasks" if op.get("mode", "") == "all" else "Ends one of your tasks"
		"clear_status": return _clear(op)
		"flee": return "Leaves, with whatever it has"
	return ""


static func _status(op: Dictionary, n: String) -> String:
	var is_own: bool = op.get("target", "enemy") in ["self", "ally", "all_allies"]
	var is_less := not (op.get("n", 1) is Dictionary) and int(op.get("n", 1)) < 0
	var verb := ("Loses" if is_less else "Gains") if is_own else ("Costs you" if is_less else "Gives you")
	return "%s %s [b]%s[/b]" % [verb, n, CardText.STATUS_NAMES.get(op.id, op.id)]


static func _clear(op: Dictionary) -> String:
	var is_yours: bool = op.get("target", "enemy") == "enemy"
	if op.has("id"):
		return "%s [b]%s[/b]" % ["Removes your" if is_yours else "Loses its", CardText.STATUS_NAMES.get(op.id, op.id)]
	if op.get("kind", "") == "buff":
		return "Removes what helps you" if is_yours else "Loses what helps it"
	return "Removes what harms you" if is_yours else "Shakes off what harms it"


static func _branch(op: Dictionary) -> String:
	var other := _clause(op.get("else", []))
	return "If %s: %s%s" % [_when(op.cond), _clause(op.then), "" if other == "" else ". Otherwise: " + other]


## Conditions are written for cards, where "you" are the one who acts. Here it is the other way round.
static func _when(cond: Dictionary) -> String:
	if cond.has("all_of"):
		return " and ".join(cond.all_of.map(_when))
	if cond.has("target_has"):
		return "you have %s" % CardText.STATUS_NAMES.get(cond.target_has, cond.target_has)
	if cond.get("per", "") == "enemies" and cond.has("lte"):
		return "there are %d of them or fewer" % int(cond.lte)
	if cond.get("per", "") == "turn" and cond.has("lte"):
		return "it is turn %d or earlier" % int(cond.lte)
	return CardText.cond_text(cond)


## "8". For a number that grows, what it starts from.
static func _amount(op: Dictionary) -> String:
	var raw: Variant = op.get("n", 1)
	if not (raw is Dictionary):
		return str(absi(int(raw)))
	return str(int(raw.base)) if int(raw.get("base", 0)) != 0 else CardText._trim(float(raw.get("x", 1)))


## ", plus 3 per running task (up to 16)"
static func _growth(op: Dictionary) -> String:
	return CardText._per(op, {"c": null}) if op.get("n") is Dictionary else ""


static func _times(raw: Variant) -> String:
	if raw is Dictionary:
		return ", %d to %d times" % [int(raw.get("base", 0)), int(raw.get("max", 9))]
	return ", %d times" % int(raw) if int(raw) > 1 else ""
