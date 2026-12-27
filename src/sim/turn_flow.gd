class_name TurnFlow
extends RefCounted
## The fixed steps of a round. Each step is queued so triggers and choices can resolve in between.

const DECAYS := ["exposed", "throttled", "leaky", "encrypted"]


static func run_step(c: Combat, name: String, op: Dictionary, _ctx: Dictionary) -> void:
	match name:
		"_begin_turn": _begin_turn(c)
		"_forced_end": _forced_end(c)
		"_end_hand": _end_hand(c)
		"_discard_hand": _discard_hand(c)
		"_overheat": _overheat(c)
		"_enemies_begin": _enemies_begin(c)
		"_enemy_act": EnemyAI.act(c, c.unit(int(op.uid)))
		"_enemies_end": _enemies_end(c)
		_: push_error("Unknown op: " + name)


static func _begin_turn(c: Combat) -> void:
	c.phase = "player"
	c.player_side = true
	c.turn += 1
	c.reset_turn_counts()
	c.triggers.new_turn()
	c.ev("turn", {"side": "player", "turn": c.turn})
	if c.turn > 1:
		_clear_firewall(c, c.player)
		CombatOps.add_heat(c, -maxi(0, Combat.BASE_COOLING + int(c.mod("cooling"))), false)
	_tick(c, c.player)
	# On turn 1 this keeps CPU granted by "fight_start" effects.
	var carried := c.cpu if c.turn == 1 or c.mod("cpu_carry") > 0 else 0
	c.cpu = maxi(0, c.cpu_max() + c.cpu_next + carried)
	c.cpu_next = 0
	c.ev("cpu", {"total": c.cpu})
	var lag := c.player.status("lag")
	if lag > 0:
		CombatOps.add_status(c, c.player, "lag", -lag, c.player)
	var draws := Combat.BASE_DRAW + int(c.mod("draw")) + c.draw_next - lag
	c.draw_next = 0
	CardOps.draw(c, maxi(1, draws))
	_apply_locks(c)
	c.triggers.player("turn_start", null, c.turn)


static func _apply_locks(c: Combat) -> void:
	var open := c.hand.filter(func(i: CardInst) -> bool: return not i.has_keyword("unplayable"))
	for i in mini(c.pending_locks, open.size()):
		var pick: CardInst = open.pop_at(c.rng.randi() % open.size())
		pick.locked = true
		c.ev("lock", {"uid": pick.uid})
	c.pending_locks = 0


static func _clear_firewall(c: Combat, who: Unit) -> void:
	if who.is_player and c.mod("keep_firewall") > 0:
		return
	if who.status("insulated") > 0:
		CombatOps.add_status(c, who, "insulated", -1, who)
		return
	if who.firewall > 0:
		CombatOps.strip_firewall(c, who)


## Start-of-turn status effects.
static func _tick(c: Combat, who: Unit) -> void:
	var infection := who.status("infection")
	if infection > 0:
		CombatOps.add_status(c, who, "infection", -1, who)
		CombatOps.hit(c, c.player, who, infection, true, "infection")
	if who.alive and who.status("overvolt") > 0:
		CombatOps.add_status(c, who, "voltage", who.status("overvolt"), who)


static func _forced_end(c: Combat) -> void:
	if c.phase != "player" or not c.player_side:
		return
	c.phase = "busy"
	c.triggers.player("turn_end")
	c.push_flow(["_end_hand", "_overheat", "_enemies_begin"])


static func _end_hand(c: Combat) -> void:
	for inst in c.hand:
		var held: Array = inst.field("held")
		if not held.is_empty():
			c.react(held, c.make_ctx(c.player, null, "card", {"card": inst}))
	c._main.push_front({"op": {"op": "_discard_hand"}, "ctx": c.make_ctx(c.player, null, "flow")})


static func _discard_hand(c: Combat) -> void:
	var keep := c.mod("keep_hand") > 0
	for inst: CardInst in c.hand.duplicate():
		if inst.has_keyword("volatile"):
			CardOps.delete(c, inst)
		elif not keep and not inst.has_keyword("resident"):
			CardOps.discard(c, inst)
	for inst in c.all_cards():
		inst.end_turn_reset()


static func _overheat(c: Combat) -> void:
	if c.heat < c.heat_cap():
		return
	var n := c.heat
	c.heat = 0
	c.cpu_next -= 1
	c.stat("overheats")
	c.ev("overheat", {"n": n})
	c.ev("heat", {"n": -n, "total": 0})
	CombatOps.hit(c, c.player, c.player, n, true, "heat")
	if c.player.hp <= 0:
		c.run.flags["overheat_kill"] = true
	c.triggers.player("overheat", null, n)


static func _enemies_begin(c: Combat) -> void:
	if c.extra_turn_pending:
		c.extra_turn_pending = false
		c.push_flow(["_begin_turn"])
		return
	c.player_side = false
	c.ev("turn", {"side": "enemy", "turn": c.turn})
	c.triggers.player("enemy_turn_start")
	for enemy in c.living():
		_clear_firewall(c, enemy)
		_tick(c, enemy)
		if enemy.alive:
			c.triggers.enemy(enemy, "turn_start", c.player, c.turn)
	var steps := []
	for enemy in c.living():
		steps.append({"op": "_enemy_act", "uid": enemy.uid})
	steps.append("_enemies_end")
	c.push_flow(steps)


static func _enemies_end(c: Combat) -> void:
	for enemy in c.living():
		c.triggers.enemy(enemy, "turn_end", c.player, c.turn)
		_decay(c, enemy)
	_decay(c, c.player)
	c.player.fresh.clear()
	for enemy in c.living():
		EnemyAI.choose(c, enemy)
	c.push_flow(["_begin_turn"])


static func _decay(c: Combat, who: Unit) -> void:
	if who.status("repair") > 0:
		CombatOps.heal(c, who, who.status("repair"))
		CombatOps.add_status(c, who, "repair", -1, who)
	for id: String in DECAYS:
		if who.status(id) > 0 and not who.fresh.has(id):
			CombatOps.add_status(c, who, id, -1, who)
