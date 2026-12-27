class_name EnemyAI
extends RefCounted
## Enemy decisions, phases and the ops only enemies use. What they announce is worked out in Intents.


static func enter(c: Combat, enemy: Unit) -> void:
	c.ev("spawn", {"dst": enemy.uid, "id": enemy.def.id})
	var voltage := int(c.mod("enemy_start_voltage"))
	if voltage > 0:
		CombatOps.add_status(c, enemy, "voltage", voltage, enemy)
	c.react(enemy.def.start, c.make_ctx(enemy, c.player, "enemy"))
	choose(c, enemy)


static func choose(c: Combat, enemy: Unit, reroll := false) -> void:
	if enemy.forced_move != "" and not reroll:
		enemy.move_id = enemy.forced_move
		enemy.forced_move = ""
	else:
		enemy.move_id = _pick(c, enemy, reroll)
	enemy.move_history.append(enemy.move_id)
	c.ev("intent", {"src": enemy.uid})


static func _pick(c: Combat, enemy: Unit, reroll: bool) -> String:
	var ai := enemy.ai
	if reroll:
		var pool: Array = (ai.order if ai.type == "cycle" else ai.weights.keys()) as Array
		var others := pool.filter(func(m: String) -> bool: return m != enemy.move_id)
		return enemy.move_id if others.is_empty() else others[c.rng.randi() % others.size()]
	if ai.type == "cycle":
		var order: Array = ai.order
		if enemy.cycle_index >= order.size():
			enemy.cycle_index = clampi(int(ai.get("loop_from", 0)), 0, order.size() - 1)
		enemy.cycle_index += 1
		return order[enemy.cycle_index - 1]
	if enemy.move_history.is_empty() and ai.has("first"):
		return ai.first
	return _pick_weighted(c, enemy, ai)


static func _pick_weighted(c: Combat, enemy: Unit, ai: Dictionary) -> String:
	var streak := int(ai.get("no_repeat", 2))
	var recent := enemy.move_history.slice(-streak)
	var total := 0.0
	var options := {}
	for id: String in ai.weights:
		var is_streak := recent.size() == streak and recent.all(func(m: String) -> bool: return m == id)
		if not is_streak or ai.weights.size() == 1:
			options[id] = float(ai.weights[id])
			total += options[id]
	var r := c.rng.randf() * total
	for id: String in options:
		r -= options[id]
		if r <= 0.0:
			return id
	return options.keys().back()


static func act(c: Combat, enemy: Unit) -> void:
	if enemy == null or not enemy.alive:
		return
	if enemy.status("lag") >= enemy.lag_limit():
		CombatOps.add_status(c, enemy, "lag", -enemy.status("lag"), enemy)
		c.ev("lag", {"dst": enemy.uid})
		c.stat("lag_skips")
		return
	var move := enemy.move()
	if move.is_empty():
		return
	var ctx := c.make_ctx(enemy, c.player, "enemy", {"own_move": true})
	if enemy.status("spoofed") > 0 and _has_attack(move.ops):
		ctx.spoofed = true
		CombatOps.add_status(c, enemy, "spoofed", -1, enemy)
	enemy.forced_move = str(move.get("next", ""))
	c.ev("move", {"src": enemy.uid, "id": enemy.move_id, "name": move.name, "say": move.get("say", ""), "attack": _has_attack(move.ops)})
	c.push_front(move.ops, ctx)


static func _has_attack(ops: Array) -> bool:
	return ops.any(func(o: Dictionary) -> bool:
		return o.op == "damage" or (o.has("ops") and _has_attack(o.ops)) or (o.has("then") and _has_attack(o.then)))


# --- Phases -----------------------------------------------------------------------------------------

static func check_phase(c: Combat, enemy: Unit) -> void:
	while enemy.phase_index < enemy.def.phases.size():
		var next: Dictionary = enemy.def.phases[enemy.phase_index]
		if enemy.hp_ratio() > float(next.get("below", 0.5)):
			return
		_enter_phase(c, enemy, next)


static func _enter_phase(c: Combat, enemy: Unit, next: Dictionary) -> void:
	enemy.phase_index += 1
	c.ev("phase", {"src": enemy.uid, "n": enemy.phase_index + 1, "say": next.get("say", "")})
	c.push_front(next.get("ops", []), c.make_ctx(enemy, c.player, "enemy", {"own_move": true}))
	if next.has("ai"):
		enemy.ai = next.ai
		enemy.cycle_index = 0
		enemy.forced_move = ""
		enemy.move_history.clear()
		# Mid-turn changes while acting must not replace the move already being resolved.
		choose(c, enemy)
	c.triggers.enemy(enemy, "phase", c.player, enemy.phase_index + 1)


# --- Enemy-only ops ---------------------------------------------------------------------------------

static func run_op(c: Combat, name: String, op: Dictionary, ctx: Dictionary) -> void:
	var src: Unit = ctx.src
	if name in ["steal_scrap", "steal_card"] and not src.alive:
		return  # Nobody would be left to give it back.
	match name:
		"summon":
			for i in Amounts.value(op.get("n", 1), c, ctx):
				var minion := c.spawn(str(op.enemy))
				if minion != null:
					minion.hp = maxi(1, roundi(minion.max_hp * float(op.get("hp_pct", 1.0))))
					enter(c, minion)
		"steal_scrap":
			var taken := mini(c.run.scrap, Amounts.value(op.get("n", 0), c, ctx))
			src.stolen_scrap += taken
			CombatOps.gain_scrap(c, -taken)
		"steal_card": _steal_card(c, src)
		"lock_card": c.pending_locks += Amounts.value(op.get("n", 1), c, ctx)
		"next": _force_next(c, src, str(op.move))
		"flee":
			src.alive = false
			src.fled = true
			c.ev("flee", {"dst": src.uid})
		"phase_to": src.phase_index = Amounts.value(op.get("n", 1), c, ctx)


## During your turn a triggered "next" replaces the shown intent; during its own action it queues.
static func _force_next(c: Combat, src: Unit, move_id: String) -> void:
	if c.player_side:
		src.move_id = move_id
		c.ev("intent", {"src": src.uid})
	else:
		src.forced_move = move_id


static func _steal_card(c: Combat, src: Unit) -> void:
	for pile: Array[CardInst] in [c.draw_pile, c.discard_pile]:
		var options := pile.filter(func(i: CardInst) -> bool: return i.def.char != "junk")
		if options.is_empty():
			continue
		var inst: CardInst = options[c.rng.randi() % options.size()]
		pile.erase(inst)
		src.stolen_cards.append(inst)
		c.ev("steal", {"src": src.uid, "uid": inst.uid})
		return


static func return_stolen(c: Combat, enemy: Unit) -> void:
	if enemy.stolen_scrap > 0:
		CombatOps.gain_scrap(c, enemy.stolen_scrap)
		enemy.stolen_scrap = 0
	for inst: CardInst in enemy.stolen_cards:
		c.discard_pile.append(inst)
		c.ev("pile_add", {"uid": inst.uid, "to": "discard"})
	enemy.stolen_cards.clear()
