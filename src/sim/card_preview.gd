class_name CardPreview
extends RefCounted
## What a card would do to one enemy if it were played now. The fight is put back exactly as it was, nothing is
## announced and nobody reacts. Left out on purpose is what the player cannot know either: random targets,
## chances, and how others respond.

const COUNTED := ["delete", "discard", "retrieve", "store", "upgrade", "corrupt", "cleanse", "copy", "end_tasks", "mutate"]
const PILES := ["hand", "draw_pile", "discard_pile", "deleted_pile", "tasks"]

var c: Combat
var dst: Unit
var ctx := {}
var ahead := WhatIf.new()
var damage := 0  ## Before Firewall.
var lost := 0  ## Integrity.
var dodged := 0  ## Blows that Phase swallows.


## {"damage": before Firewall, "lost": Integrity, "dodged": blows, "lethal": whether it ends the target}
static func of(combat: Combat, inst: CardInst, target: Unit) -> Dictionary:
	var look := CardPreview.new()
	look.c = combat
	look.dst = target
	if inst == null or target == null or target.is_player or not target.alive:
		return look._result()
	var x := combat.cost_of(inst) if inst.base_cost() == -1 else 0
	combat.as_played(inst, look._play.bind(inst, x))
	return look._result()


func _result() -> Dictionary:
	return {"damage": damage, "lost": lost, "dodged": dodged, "lethal": dst != null and lost > 0 and lost >= dst.hp}


func _play(inst: CardInst, x: int) -> void:
	ahead.borrow(c, PILES + ["heat"])
	for who: Unit in [c.player, dst]:
		ahead.borrow(who, ["hp", "firewall", "statuses"])
	ctx = c.card_ctx(inst, dst, x)
	if ctx.stealth:
		_change(c.player, "stealth", -1)
	for i in 2 if c.player.status("fork") > 0 else 1:
		_walk(inst.ops())
	ahead.give_back()


func _walk(ops: Array) -> void:
	for op: Dictionary in ops:
		match str(op.op):
			"damage": _strike(op)
			"hurt", "lose_hp": _wound(op)
			"execute": _execute(op)
			"detonate": _detonate(op)
			"firewall":
				if op.get("target", "self") == "self":
					c.player.firewall += CombatOps.firewall_value(c, c.player, CombatOps.amount(c, op, ctx), ctx)
			"strip_firewall", "steal_firewall": _strip(op)
			"heat": _warm(CombatOps.amount(c, op, ctx))
			"status", "multiply_status": _mark(op)
			"repeat":
				for i in clampi(CombatOps.amount(c, op, ctx), 0, 50):
					_walk(op.ops)
			"if":
				if not (op.cond as Dictionary).has("chance"):
					_walk(op.then if Amounts.cond(op.cond, c, ctx) else op.get("else", []))
			var other:
				if other in COUNTED:
					_handle_cards(op)


## Which cards the player will pick is unknown, but how many is not.
func _handle_cards(op: Dictionary) -> void:
	var picked := CardOps.reach(c, op, ctx)
	ctx.last_count = picked.size()
	for inst: CardInst in picked:
		match str(op.op):
			"delete", "discard", "end_tasks":
				for pile: String in PILES:
					(c.get(pile) as Array).erase(inst)
				(c.discard_pile if op.op == "discard" else c.deleted_pile).append(inst)
			"corrupt":
				ahead.borrow(inst, ["corrupted"])
				inst.corrupted = true
	if op.op == "end_tasks":
		for inst: CardInst in picked:
			_walk(op.get("then", []))


func _warm(n: int) -> void:
	c.heat = maxi(0, c.heat + (maxi(0, n + int(c.mod("heat_gain"))) if n > 0 else n))


func _aims_here(op: Dictionary, usual := "enemy") -> bool:
	return op.get("target", usual) in ["enemy", "all"]


func _strike(op: Dictionary) -> void:
	var times := clampi(Amounts.value(op.get("times", 1), c, ctx), 0, 99)
	var base := CombatOps.amount(c, op, ctx)
	ctx.last_damage = 0
	ctx.killed = false
	if not _aims_here(op):
		return
	for i in times:
		if dst.hp <= 0:
			return
		if dst.status("phase") > 0:
			_change(dst, "phase", -1)
			dodged += 1
			continue
		var n := CombatOps.attack_value(c, ctx, dst, base)
		damage += n
		ctx.last_damage += _take(n, bool(op.get("pierce", false)))


func _wound(op: Dictionary) -> void:
	var n := CombatOps.amount(c, op, ctx)
	if _aims_here(op, "enemy" if op.op == "hurt" else "self"):
		_take(n, op.op == "lose_hp" or bool(op.get("pierce", false)))
	elif op.get("target", "self") == "self":
		c.player.hp = maxi(0, c.player.hp - n)


func _execute(op: Dictionary) -> void:
	if not _aims_here(op):
		return
	if dst.tier() == "boss":
		_take(CombatOps.EXECUTE_BOSS_DAMAGE, false)
	elif dst.hp_ratio() <= float(op.pct):
		_take(dst.hp, true)


func _detonate(op: Dictionary) -> void:
	var id := str(op.get("id", "infection"))
	var stacks := dst.status(id)
	if stacks <= 0 or not _aims_here(op):
		return
	if bool(op.get("consume", true)):
		_change(dst, id, -stacks)
	ctx.last_damage = _take(floori(stacks * float(op.get("x", 1))), true)


func _strip(op: Dictionary) -> void:
	if not _aims_here(op):
		return
	if op.op == "steal_firewall":
		c.player.firewall += dst.firewall
	dst.firewall = 0


func _mark(op: Dictionary) -> void:
	var id := str(op.id)
	var usual := "enemy" if op.op == "multiply_status" or id in CombatOps.DEBUFFS else "self"
	var who := dst if _aims_here(op, usual) else c.player
	if op.get("target", usual) == "random":
		return
	var now := who.status(id)
	_change(who, id, int(now * float(op.x)) - now if op.op == "multiply_status" else CombatOps.amount(c, op, ctx))


func _change(who: Unit, id: String, n: int) -> void:
	var total := who.status(id) + n
	who.statuses[id] = total if id in CombatOps.CAN_BE_NEGATIVE else maxi(0, total)


## Returns what got past the Firewall, like a real hit.
func _take(n: int, pierce: bool) -> int:
	var blocked := 0 if pierce else mini(dst.firewall, n)
	dst.firewall -= blocked
	var gone := mini(n - blocked, dst.hp)
	dst.hp -= gone
	lost += gone
	ctx.killed = dst.hp <= 0
	return n - blocked
