class_name CardOps
extends RefCounted
## Ops that move, make and change cards.

const HANDLERS := {
	"draw": true, "discard": true, "delete": true, "retrieve": true, "add_card": true, "copy": true, "upgrade": true,
	"corrupt": true, "cleanse": true, "cost": true, "play_top": true, "replay_last": true, "store": true,
	"run_tasks": true, "end_tasks": true, "recharge": true, "install": true, "mutate": true,
	"_install": true, "_finish_card": true, "_task_fire": true, "_hardware_fire": true,
}


static func run_op(c: Combat, name: String, op: Dictionary, ctx: Dictionary) -> void:
	match name:
		"draw": draw(c, CombatOps.amount(c, op, ctx))
		"discard", "delete", "retrieve", "store", "upgrade", "corrupt", "cleanse", "cost", "end_tasks", "copy", "mutate":
			_select(c, op, ctx)
		"add_card": _add_card(c, op, ctx)
		"play_top": _play_top(c, CombatOps.amount(c, op, ctx))
		"replay_last": _replay_last(c, ctx)
		"run_tasks": _run_tasks(c, op, ctx)
		"recharge":
			for inst in c.tasks:
				if inst.def.type == "peripheral":
					inst.charges += CombatOps.amount(c, op, ctx)
					c.ev("charge", {"uid": inst.uid, "left": inst.charges})
		"install": _install_new(c, op, ctx)
		"_install": _install(c, ctx.card)
		"_finish_card": _finish_card(c, ctx)
		"_task_fire": _task_fire(c, op, ctx)
		"_hardware_fire": c.ev("hardware", {"id": op.id})


# --- Selection: every op that acts on "some cards" goes through here ---------------------------------

static func _select(c: Combat, op: Dictionary, ctx: Dictionary) -> void:
	var how := _how(op)
	var pool := _pool(c, op, ctx, how)
	var n := _count_for(c, op, ctx, pool.size())
	if n <= 0:
		ctx.last_count = 0
		return
	if how == "choose" and pool.size() > n:
		c.ask(op, ctx, pool, {"min": n, "max": n, "prompt": _prompt(op, n), "zone": _zone(op)})
		return
	if how == "random":
		c.shuffle(pool)
	elif how == "top" and _zone(op) in ["discard", "deleted"]:
		pool.reverse()  # These piles grow at the back, so the newest card is on top.
	apply_choice(c, op, ctx, pool.slice(0, n).map(func(i: CardInst) -> int: return i.uid))


## As many cards as an effect will reach. When somebody or something picks among more, these are just examples.
static func reach(c: Combat, op: Dictionary, ctx: Dictionary) -> Array[CardInst]:
	var pool := _pool(c, op, ctx, _how(op))
	return pool.slice(0, _count_for(c, op, ctx, pool.size()))


static func _count_for(c: Combat, op: Dictionary, ctx: Dictionary, available: int) -> int:
	var is_whole := _how(op) in ["all", "drawn", "self", "last_played"]
	var n := available if is_whole else mini(_select_count(c, op, ctx), available)
	return maxi(0, mini(n, c.storage_max() - c.storage.size()) if op.op == "store" else n)


## For "cost" and "copy", n is the change or the number of copies, so the number of cards is "count".
static func _select_count(c: Combat, op: Dictionary, ctx: Dictionary) -> int:
	if op.op in ["cost", "copy"]:
		return int(op.get("count", 1))
	return CombatOps.amount(c, op, ctx)


static func _how(op: Dictionary) -> String:
	if op.has("mode"):
		return str(op.mode)
	match str(op.get("what", "choose")):
		"hand": return "all"
		"random", "random_hand": return "random"
		"draw_top": return "top"
		"stored": return "random"
		var other: return other


static func _zone(op: Dictionary) -> String:
	if op.op == "end_tasks":
		return "tasks"
	if op.get("what", "") == "draw_top":
		return "draw"
	if op.get("what", "") == "stored":
		return "storage"
	return str(op.get("from", "discard" if op.op == "retrieve" else "hand"))


## Free copies of a card that makes free copies would never end, so such a card cannot pick its own kind.
static func _is_endless_copy(op: Dictionary, ctx: Dictionary, inst: CardInst) -> bool:
	var source: CardInst = ctx.get("card")
	return op.op == "copy" and bool(op.get("free", false)) and source != null and source.def.id == inst.def.id


static func _pool(c: Combat, op: Dictionary, ctx: Dictionary, how: String) -> Array[CardInst]:
	var out: Array[CardInst] = []
	if how == "self":
		if ctx.get("card") != null:
			out.append(ctx.card)
		return out
	if how == "last_played":
		var last := c.prev_played if c.last_played == ctx.get("card") else c.last_played
		if last != null and not _is_endless_copy(op, ctx, last):
			out.append(last)
		return out
	var pile: Array[CardInst] = _pile(c, _zone(op))
	for inst in pile:
		if inst == ctx.get("card") and not op.op == "end_tasks":
			continue
		if _is_endless_copy(op, ctx, inst):
			continue
		if not Amounts.matches_filter(inst, op.get("filter")):
			continue
		if how == "drawn" and not inst.get_meta("drawn_turn", -1) == c.turn:
			continue
		if op.op == "upgrade" and (inst.upgraded or inst.def.up.is_empty()):
			continue
		if op.op == "corrupt" and inst.corrupted or op.op == "cleanse" and not inst.corrupted:
			continue
		if op.op == "mutate" and inst.base_cost() < 0:
			continue
		out.append(inst)
	return out


static func _pile(c: Combat, zone: String) -> Array[CardInst]:
	match zone:
		"draw": return c.draw_pile
		"discard": return c.discard_pile
		"deleted": return c.deleted_pile
		"storage": return c.storage
		"tasks": return c.tasks
	return c.hand


static func _prompt(op: Dictionary, n: int) -> String:
	var verb: String = {"discard": "discard", "delete": "delete", "retrieve": "retrieve", "store": "save to Storage",
		"upgrade": "patch", "corrupt": "corrupt", "cleanse": "cleanse", "cost": "change the cost of", "copy": "copy",
		"end_tasks": "end", "mutate": "mutate"}.get(op.op, "use")
	var noun := "task" if op.op == "end_tasks" else "card"
	return "Choose %d %s to %s" % [n, noun + ("" if n == 1 else "s"), verb]


static func apply_choice(c: Combat, op: Dictionary, ctx: Dictionary, uids: Array) -> void:
	ctx.last_count = uids.size()
	for uid: Variant in uids:
		var inst := c.card_by_uid(int(uid))
		if inst != null:
			_apply_one(c, op, ctx, inst)


static func _apply_one(c: Combat, op: Dictionary, ctx: Dictionary, inst: CardInst) -> void:
	match str(op.op):
		"discard": discard(c, inst, true)
		"delete": delete(c, inst)
		"retrieve": _retrieve(c, inst, str(op.get("to", "hand")))
		"store": store(c, inst)
		"upgrade":
			inst.upgraded = true
			c.ev("card_changed", {"uid": inst.uid})
		"corrupt": corrupt(c, inst)
		"cleanse":
			inst.corrupted = false
			c.ev("card_changed", {"uid": inst.uid})
		"cost": _change_cost(c, inst, op, ctx)
		"copy":
			for i in clampi(CombatOps.amount(c, op, ctx), 0, 10):
				_place_new(c, c.copy_card(inst), op)
		"mutate": mutate(c, inst)
		"end_tasks":
			finish_task(c, inst, "card")
			c.push_front(op.get("then", []), ctx)


# --- Moving cards -----------------------------------------------------------------------------------

static func draw(c: Combat, n: int) -> void:
	for i in maxi(0, n):
		if c.hand.size() >= c.hand_max():
			c.ev("note", {"text": "Hand is full."})
			return
		if c.draw_pile.is_empty():
			if c.discard_pile.is_empty():
				return
			c.draw_pile.assign(c.discard_pile)
			c.discard_pile.clear()
			c.shuffle(c.draw_pile)
			c.ev("shuffle")
			c.triggers.player("shuffle")
		var inst: CardInst = c.draw_pile.pop_front()
		inst.set_meta("drawn_turn", c.turn)
		c.hand.append(inst)
		c.count("drawn")
		c.ev("draw", {"uid": inst.uid})
		var on_draw: Array = inst.field("drawn")
		if not on_draw.is_empty():
			c.react(on_draw, c.make_ctx(c.player, null, "card", {"card": inst}))
		c.triggers.player("card_drawn", null, 1, {"card": inst})


static func discard(c: Combat, inst: CardInst, by_effect := false) -> void:
	_detach(c, inst)
	c.discard_pile.append(inst)
	c.ev("discard", {"uid": inst.uid})
	if by_effect:
		c.triggers.player("card_discarded", null, 1, {"card": inst})


static func delete(c: Combat, inst: CardInst) -> void:
	_detach(c, inst)
	c.deleted_pile.append(inst)
	c.stat("cards_deleted")
	c.ev("delete", {"uid": inst.uid})
	c.triggers.player("card_deleted", null, 1, {"card": inst})


static func store(c: Combat, inst: CardInst) -> void:
	if c.storage.size() >= c.storage_max():
		c.ev("note", {"text": "Storage is full."})
		return
	_detach(c, inst)
	c.storage.append(inst)
	c.count("stored")
	c.stat("cards_stored")
	c.ev("store", {"uid": inst.uid})
	c.triggers.player("card_stored", null, 1, {"card": inst})


static func corrupt(c: Combat, inst: CardInst) -> void:
	if inst.corrupted:
		return
	inst.corrupted = true
	c.stat("cards_corrupted")
	c.ev("corrupt", {"uid": inst.uid})
	c.triggers.player("card_corrupted", null, 1, {"card": inst})


static func _detach(c: Combat, inst: CardInst) -> void:
	for pile: Array[CardInst] in [c.hand, c.draw_pile, c.discard_pile, c.deleted_pile, c.storage, c.tasks, c.limbo]:
		pile.erase(inst)


static func _retrieve(c: Combat, inst: CardInst, to: String) -> void:
	if to == "hand" and c.hand.size() >= c.hand_max():
		c.ev("note", {"text": "Hand is full."})
		return
	_detach(c, inst)
	_put(c, inst, to)
	c.triggers.player("card_retrieved", null, 1, {"card": inst})


static func _put(c: Combat, inst: CardInst, to: String) -> void:
	if to == "hand" and c.hand.size() < c.hand_max():
		c.hand.append(inst)
		c.ev("hand_add", {"uid": inst.uid})
		return
	if to == "draw":
		c.draw_pile.push_front(inst)
	elif to == "draw_random":
		c.draw_pile.insert(c.rng.randi_range(0, c.draw_pile.size()), inst)
	else:
		c.discard_pile.append(inst)
		to = "discard"
	c.ev("pile_add", {"uid": inst.uid, "to": to})


static func _change_cost(c: Combat, inst: CardInst, op: Dictionary, ctx: Dictionary) -> void:
	var change := Amounts.value(op.get("n", -1), c, ctx)
	match str(op.get("until", "turn")):
		"fight": inst.cost_fight += change
		"played": inst.cost_until_played += change
		_: inst.cost_turn += change
	c.ev("card_changed", {"uid": inst.uid})


# --- Making cards -----------------------------------------------------------------------------------

static func _add_card(c: Combat, op: Dictionary, ctx: Dictionary) -> void:
	for i in clampi(CombatOps.amount(c, op, ctx), 0, 20):
		var id := str(op.get("card", ""))
		if id == "":
			id = Content.random_card_id(str(op.pool), c.run.character, c.rng)
		var inst := c.new_card(id, bool(op.get("upgraded", false)), bool(op.get("corrupt", false)))
		_place_new(c, inst, op)


static func _place_new(c: Combat, inst: CardInst, op: Dictionary) -> void:
	inst.free = bool(op.get("free", inst.free))
	inst.made_volatile = bool(op.get("volatile", inst.made_volatile))
	var to := str(op.get("to", "hand"))
	_put(c, inst, "draw_random" if to == "draw" else to)


static func mutate(c: Combat, inst: CardInst) -> void:
	const FACTORS := [0.5, 0.75, 1.25, 1.5, 1.75, 2.0]
	inst.mutated_cost = c.rng.randi_range(0, 3)
	inst.mutated_mult = FACTORS[c.rng.randi() % FACTORS.size()]
	c.ev("mutate", {"uid": inst.uid})


static func _play_top(c: Combat, n: int) -> void:
	for i in clampi(n, 0, 20):
		if c.draw_pile.is_empty() and not c.discard_pile.is_empty():
			c.draw_pile.assign(c.discard_pile)
			c.discard_pile.clear()
			c.shuffle(c.draw_pile)
			c.ev("shuffle")
		if c.draw_pile.is_empty():
			return
		var inst: CardInst = c.draw_pile.pop_front()
		var fits := not inst.is_task() or int(inst.field("size")) <= c.ram_max() - c.ram_used()
		if inst.has_keyword("unplayable") or not fits:
			discard(c, inst)
			continue
		c.ev("play", {"uid": inst.uid, "target": -1, "cost": 0, "auto": true})
		c.begin_card(inst, c.random_enemy(), 0)


static func _replay_last(c: Combat, ctx: Dictionary) -> void:
	var last := c.prev_played if c.last_played == ctx.get("card") else c.last_played
	if last == null or last.is_task():
		return
	c.ev("replay", {"uid": last.uid})
	var safe_ops := last.ops().filter(func(o: Dictionary) -> bool: return o.op != "replay_last")
	c.push_front(safe_ops, c.make_ctx(c.player, ctx.get("target"), "card", {"card": last, "mult": last.number_mult(c.mod("corrupt_bonus"))}))


# --- Tasks ------------------------------------------------------------------------------------------

static func _install(c: Combat, inst: CardInst) -> void:
	c.limbo.erase(inst)
	if int(inst.field("size")) > c.ram_max() - c.ram_used():
		discard(c, inst)
		return
	inst.charges = int(inst.field("charges")) + (int(c.mod("charges")) if inst.def.type == "peripheral" else 0)
	c.tasks.append(inst)
	c.stat("tasks_started")
	c.ev("install", {"uid": inst.uid})
	var is_uniform := c.tasks.size() > 1 and c.tasks.all(func(t: CardInst) -> bool: return t.def.id == inst.def.id)
	if is_uniform and c.ram_used() == c.ram_max():
		c.run.flags["full_ram_same"] = true
	c.triggers.player("task_started", null, 1, {"card": inst})


static func _install_new(c: Combat, op: Dictionary, _ctx: Dictionary) -> void:
	var id := str(op.get("card", ""))
	if id == "":
		id = Content.random_card_id(str(op.get("pool", "process")), c.run.character, c.rng)
	var inst := c.new_card(id, bool(op.get("upgraded", false)))
	if bool(op.get("free_ram", false)):
		c.ram_bonus += int(inst.field("size"))
	_install(c, inst)


static func _task_fire(c: Combat, op: Dictionary, ctx: Dictionary) -> void:
	var inst := c.find(c.tasks, int(op.uid))
	if inst == null:
		return
	var is_peripheral := inst.def.type == "peripheral"
	if is_peripheral and inst.charges <= 0:
		return
	c.ev("task_fire", {"uid": inst.uid})
	if is_peripheral:
		inst.charges -= 1
		c.ev("charge", {"uid": inst.uid, "left": inst.charges})
	c.push_front(op.ops, ctx)
	if is_peripheral and inst.charges <= 0:
		finish_task(c, inst, "empty")


static func finish_task(c: Combat, inst: CardInst, reason: String) -> void:
	if not (inst in c.tasks):
		return
	c.count("tasks_ended")
	c.ev("task_end", {"uid": inst.uid, "reason": reason})
	c.tasks.erase(inst)
	if inst.has_keyword("delete"):
		c.deleted_pile.append(inst)
	else:
		c.discard_pile.append(inst)
	var on_end: Array = inst.field("on_end")
	if not on_end.is_empty():
		c.react(on_end, c.make_ctx(c.player, null, "task", {"card": inst, "mult": inst.number_mult(c.mod("corrupt_bonus"))}))
	c.triggers.player("task_ended", null, 1, {"card": inst})


static func _run_tasks(c: Combat, op: Dictionary, ctx: Dictionary) -> void:
	var kind := str(op.get("kind", "any"))
	for i in clampi(CombatOps.amount(c, op, ctx), 0, 10):
		for inst in c.tasks.duplicate():
			if kind != "any" and inst.def.type != kind:
				continue
			for trigger: Dictionary in inst.field("triggers"):
				var task_ctx := c.make_ctx(c.player, null, "task", {"card": inst, "mult": inst.number_mult(c.mod("corrupt_bonus")), "n": 1})
				c.react([{"op": "_task_fire", "uid": inst.uid, "ops": trigger.ops}], task_ctx)


static func _finish_card(c: Combat, ctx: Dictionary) -> void:
	var inst: CardInst = ctx.card
	inst.cost_until_played = 0
	if not (inst in c.limbo):
		return
	c.limbo.erase(inst)
	if inst.has_keyword("delete"):
		delete(c, inst)
	else:
		c.discard_pile.append(inst)
		c.ev("discard", {"uid": inst.uid, "played": true})
