class_name Intents
extends RefCounted
## What an enemy shows above its head. The numbers are the ones that will land: a look ahead goes through the
## moves of everyone who acts earlier, because by then a colleague's Voltage or your being Exposed counts.
## Random parts show as "unknown", and looking never consumes the fight's random numbers.

const DEBUFF_OPS := ["lock_card", "heat", "cpu_next", "draw_next", "corrupt", "discard", "delete", "strip_firewall", "steal_firewall"]


static func of(c: Combat, enemy: Unit) -> Array:
	var move := enemy.move()
	if move.is_empty() or not enemy.alive:
		return []
	if _is_stuck(enemy):
		return [{"kind": "lag", "n": 0, "times": 1, "name": "Not responding"}]
	var ahead := WhatIf.new()
	ahead.borrow(c, ["enemies"])
	for who: Unit in [c.player] + c.living():
		ahead.borrow(who, ["statuses"])
	if c.player_side:
		_let_earlier_ones_act(c, enemy)
	var out := []
	if move.get("wind_up", false):
		out.append({"kind": "charge", "n": 0, "times": 1, "name": move.name})
	_collect(c, enemy, move.ops, move.name, out, 1)
	ahead.give_back()
	if out.is_empty():
		out.append({"kind": "unknown", "n": 0, "times": 1, "name": move.name})
	return out


static func has(c: Combat, enemy: Unit, kind: String) -> bool:
	return of(c, enemy).any(func(i: Dictionary) -> bool: return i.kind == kind)


static func _is_stuck(enemy: Unit) -> bool:
	return enemy.status("lag") >= enemy.lag_limit()


static func _let_earlier_ones_act(c: Combat, enemy: Unit) -> void:
	for who in c.living():
		who.statuses["voltage"] = who.status("voltage") + who.status("overvolt")
	for who in c.living():
		if who == enemy:
			return
		var breaks_first := who.status("infection") >= who.hp
		if not breaks_first and not _is_stuck(who) and not who.move().is_empty():
			_collect(c, who, who.move().ops, "", [], 1)


static func _collect(c: Combat, enemy: Unit, ops: Array, name: String, out: Array, repeat: int) -> void:
	var ctx := c.make_ctx(enemy, c.player, "enemy")
	for op: Dictionary in ops:
		match str(op.op):
			"damage":
				if op.get("target", "enemy") in ["self", "allies", "all_allies", "ally"]:
					continue
				var n := CombatOps.attack_value(c, ctx, c.player, Amounts.value(op.get("n", 0), c, ctx))
				out.append({"kind": "attack", "n": n, "times": Amounts.value(op.get("times", 1), c, ctx) * repeat, "name": name})
			"repeat": _collect(c, enemy, op.ops, name, out, repeat * Amounts.value(op.get("n", 1), c, ctx))
			"if":
				if (op.cond as Dictionary).has("chance"):
					_add_kind(out, "unknown", name, 0)
					continue
				var branch: Array = op.then if Amounts.cond(op.cond, c, ctx) else op.get("else", [])
				_collect(c, enemy, branch, name, out, repeat)
			"random_of": _add_kind(out, "unknown", name, 0)
			_:
				var n := Amounts.value(op.get("n", 0), c, ctx)
				_add_kind(out, kind_of(op), name, n)
				if op.op == "status":
					_foresee_status(c, enemy, op, n)
				elif op.op == "summon":
					_foresee_arrivals(c, Amounts.value(op.get("n", 1), c, ctx))


## A status handed out earlier in the turn counts for what comes after it.
static func _foresee_status(c: Combat, enemy: Unit, op: Dictionary, n: int) -> void:
	var id := str(op.id)
	var receivers: Array[Unit] = []
	match str(op.get("target", "enemy" if id in CombatOps.DEBUFFS else "self")):
		"self": receivers = [enemy]
		"all_allies": receivers = c.living()
		"allies": receivers = c.living().filter(func(u: Unit) -> bool: return u != enemy)
		"enemy", "all": receivers = [c.player]
	for who in receivers:
		who.statuses[id] = who.status(id) + n


## Some moves depend on how much room is left.
static func _foresee_arrivals(c: Combat, n: int) -> void:
	for i in mini(n, Combat.MAX_ENEMIES - c.living().size()):
		c.enemies.append(Unit.new())


static func kind_of(op: Dictionary) -> String:
	var name := str(op.op)
	if name in DEBUFF_OPS:
		return "debuff"
	match name:
		"firewall": return "firewall"
		"heal": return "heal"
		"hurt", "lose_hp": return "heal" if op.get("target", "enemy") == "self" else "attack_flat"
		"summon": return "summon"
		"steal_card", "steal_scrap": return "steal"
		"add_card": return "junk"
		"flee": return "flee"
		"status":
			var harmful := str(op.id) in CombatOps.DEBUFFS or _is_negative(op)
			return "debuff" if harmful and op.get("target", "enemy") in ["enemy", "all", "random"] else "buff"
		"next": return ""
	return "buff"


static func _is_negative(op: Dictionary) -> bool:
	return not (op.get("n", 1) is Dictionary) and float(op.get("n", 1)) < 0


static func _add_kind(out: Array, kind: String, name: String, n: int) -> void:
	if kind == "" or out.any(func(i: Dictionary) -> bool: return i.kind == kind):
		return
	out.append({"kind": kind, "n": n, "times": 1, "name": name})
