class_name Bot
extends RefCounted
## A greedy player for balance runs. Scores every legal play by what it does right now. It does not plan
## combos, so its win rate is a floor for a decent human, useful for comparing content rather than as truth.

const MAX_TURNS := 45
const MAX_ROUNDS := 200  ## Ends fights in which the turn never passes.
const JUNK_COST := 3.0
const STATUS_VALUE := {"voltage": 7.0, "shielding": 5.0, "exposed": 4.0, "throttled": 4.0, "leaky": 1.5, "infection": 1.6,
	"lag": 2.2, "backdoor": 3.5, "phase": 8.0, "stealth": 6.0, "retaliate": 2.5, "insulated": 3.0, "repair": 2.5, "fork": 7.0,
	"spoofed": 7.0, "overvolt": 12.0, "encrypted": -4.0, "hardened": 1.0}

var c: Combat


func _init(combat: Combat) -> void:
	c = combat
	c.record = false


## Plays to the end. Returns true on a win.
func play() -> bool:
	c.start()
	for round_no in MAX_ROUNDS:
		if c.phase in ["won", "lost"] or c.turn > MAX_TURNS:
			break
		_play_turn()
	return c.phase == "won"


func _play_turn() -> void:
	for guard in 80:
		if c.phase == "choice":
			c.resolve_choice(_choose())
			continue
		if c.phase != "player":
			return
		if not _best_action():
			_save_leftovers()
			c.end_turn()
			return
	if c.phase == "player":
		c.end_turn()


func _best_action() -> bool:
	_use_disk()
	if c.phase != "player":
		return true
	for inst in c.storage.duplicate():
		if (inst.field("stored") as Array).is_empty():
			c.load_card(inst.uid)
	var pick := best_play()
	if not pick.is_empty():
		return c.play_card(pick.card, pick.target)
	if wants_overclock():
		return c.overclock()
	return false


## The most useful card to play now as {card, target} uids, or {} if nothing is worth playing.
func best_play() -> Dictionary:
	var enders := c.hand.filter(func(i: CardInst) -> bool: return _ends_turn(i) and c.can_play(i.uid) == "")
	var reserve := 0
	for inst: CardInst in enders:
		reserve = maxi(reserve, c.cost_of(inst))
	var first := _best_of(c.hand.filter(func(i: CardInst) -> bool: return not _ends_turn(i)), c.cpu - reserve)
	return first if not first.is_empty() else _best_of(enders, c.cpu)


func _best_of(cards: Array, budget: int) -> Dictionary:
	var best := 0.35
	var out := {}
	for inst: CardInst in cards:
		if c.can_play(inst.uid) != "" or c.cost_of(inst) > budget:
			continue
		var options: Array = c.living() if inst.field("target") == "enemy" else [null]
		for target: Unit in options:
			var worth := _card_value(inst, target) / (0.45 + c.cost_of(inst))
			if worth > best:
				best = worth
				out = {"card": inst.uid, "target": target.uid if target != null else -1}
	return out


func wants_overclock() -> bool:
	var spare := c.hand.filter(func(i: CardInst) -> bool: return not i.has_keyword("unplayable") and c.cost_of(i) > c.cpu)
	return not spare.is_empty() and c.can_overclock() == "" and c.heat + c.overclock_heat() < c.heat_cap() - 1


## Unspent cards are worth more in Storage than in the discard pile.
func _save_leftovers() -> void:
	var spare := c.hand.filter(func(i: CardInst) -> bool: return i.def.char != "junk" and not i.has_keyword("resident"))
	spare.sort_custom(func(a: CardInst, b: CardInst) -> bool: return _static_value(a) > _static_value(b))
	for inst: CardInst in spare:
		if c.phase != "player" or c.can_save(inst.uid) != "":
			return
		c.save_card(inst.uid)


func _incoming() -> float:
	var total := 0.0
	for enemy in c.living():
		for intent: Dictionary in c.intent_of(enemy):
			if intent.kind in ["attack", "attack_flat"]:
				total += intent.n * intent.times
	return maxf(0.0, total - c.player.firewall)


func _card_value(inst: CardInst, target: Unit) -> float:
	var ctx := c.make_ctx(c.player, target, "card", {"card": inst, "x": c.cpu if inst.base_cost() == -1 else 0, "mult": inst.number_mult()})
	ctx.stealth = inst.def.type == "exploit" and c.player.status("stealth") > 0
	var total := _ops_value(inst.ops(), ctx)
	if inst.def.type == "junk":
		return 0.5 if inst.has_keyword("delete") else 0.0
	if inst.is_task():
		var fires := minf(4.0, float(inst.field("charges")) if inst.def.type == "peripheral" else 3.5)
		for trigger: Dictionary in inst.field("triggers"):
			total += _ops_value(trigger.ops, c.make_ctx(c.player, null, "task", {"card": inst})) * fires / float(trigger.get("every", 1)) * 0.8
		total += (inst.field("mods") as Array).size() * 9.0
		total += _ops_value(inst.field("on_end"), ctx) * 0.4
	return total


func _ops_value(ops: Array, ctx: Dictionary) -> float:
	var total := 0.0
	for op: Dictionary in ops:
		total += _op_value(op, ctx)
	return total


func _op_value(op: Dictionary, ctx: Dictionary) -> float:
	match str(op.op):
		"damage": return _damage_value(op, ctx)
		"hurt": return CombatOps.amount(c, op, ctx) * (c.living().size() if op.get("target", "") == "all" else 1)
		"detonate": return _detonate_value(op, ctx.target)
		"firewall":
			var gained := CombatOps.firewall_value(c, c.player, CombatOps.amount(c, op, ctx), ctx)
			var useful := minf(gained, _incoming())
			return useful * 1.25 + (gained - useful) * 0.1
		"heal": return minf(CombatOps.amount(c, op, ctx), c.player.max_hp - c.player.hp) * 1.2
		"lose_hp": return _own_loss_value(CombatOps.amount(c, op, ctx)) if op.get("target", "self") == "self" else 3.0
		"max_hp": return 2.0 * CombatOps.amount(c, op, ctx)
		"scrap": return 0.1 * CombatOps.amount(c, op, ctx)
		"heat": return _heat_value(CombatOps.amount(c, op, ctx))
		"set_heat": return _heat_value(CombatOps.amount(c, op, ctx) - c.heat)
		"draw_next": return 2.8 * CombatOps.amount(c, op, ctx)
		"draw": return (2.8 if _cpu_after(ctx) > 0 else 0.7) * CombatOps.amount(c, op, ctx)
		"cpu", "cpu_next": return 5.0 * CombatOps.amount(c, op, ctx)
		"status": return _status_value(op, ctx)
		"if":
			if (op.cond as Dictionary).has("chance"):
				return 0.5 * _ops_value(op.then, ctx)
			return _ops_value(op.then if Amounts.cond(op.cond, c, ctx) else op.get("else", []), ctx)
		"repeat": return Amounts.value(op.n, c, ctx) * _ops_value(op.ops, ctx)
		"random_of": return _ops_value(op.options[0], ctx)
		"extra_turn": return 25.0
		"add_card": return _added_card_value(op)
		"copy", "retrieve": return 2.5
		"run_tasks": return 5.0 * c.tasks.size()
		"end_tasks", "discard", "delete": return -1.0
		"end_turn": return -_rest_of_turn(ctx.get("card"))
	return 2.0


## Integrity is worth more the less there is of it, and the last point is not for sale.
func _own_loss_value(n: int) -> float:
	if n >= c.player.hp:
		return -1000.0
	return -n * (1.8 + 1.5 * (1.0 - float(c.player.hp) / c.player.max_hp))


## New cards are of little use without CPU to play them.
func _cpu_after(ctx: Dictionary) -> int:
	var card: CardInst = ctx.get("card")
	return c.cpu - (c.cost_of(card) if card != null and card in c.hand else 0)


## Burning a stack gives up what it would still have dealt turn by turn.
func _detonate_value(op: Dictionary, target: Unit) -> float:
	if target == null:
		return 6.0
	var stacks := target.status("infection")
	var now := floorf(stacks * float(op.get("x", 1)))
	if now >= target.hp:
		return target.hp + 9.0
	return now - (minf(target.hp, stacks * (stacks + 1) * 0.5) * 0.7 if op.get("consume", false) else 0.0)


func _added_card_value(op: Dictionary) -> float:
	var is_junk: bool = str(op.get("pool", "")) == "junk" or (op.has("card") and Content.card(op.card).char == "junk")
	return (-JUNK_COST if is_junk else 2.5) * float(op.get("n", 1) if op.get("n", 1) is not Dictionary else 1)


## What the other cards in hand could still do this turn: the price of a card that ends it.
func _rest_of_turn(ender: CardInst) -> float:
	var budget := c.cpu - (c.cost_of(ender) if ender != null else 0)
	var options := []
	for inst in c.hand:
		if inst == ender or c.can_play(inst.uid) != "" or _ends_turn(inst):
			continue
		var worth := _card_value(inst, c.living().front() if inst.field("target") == "enemy" else null)
		if worth > 0.0:
			options.append({"worth": worth, "cost": maxi(0, c.cost_of(inst))})
	options.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.worth / (0.45 + a.cost) > b.worth / (0.45 + b.cost))
	var total := 0.0
	for option: Dictionary in options:
		if option.cost <= budget:
			budget -= option.cost
			total += option.worth
	return total


func _ends_turn(inst: CardInst) -> bool:
	return inst.ops().any(func(op: Dictionary) -> bool: return op.op == "end_turn")


func _damage_value(op: Dictionary, ctx: Dictionary) -> float:
	var times := Amounts.value(op.get("times", 1), c, ctx)
	var base := CombatOps.amount(c, op, ctx)
	var spec := str(op.get("target", "enemy"))
	var total := 0.0
	var targets: Array = c.living() if spec == "all" else [ctx.target if ctx.target != null else c.living().front()]
	for dst: Unit in targets:
		if dst == null:
			continue
		var dealt := CombatOps.attack_value(c, ctx, dst, base) * times
		var health := dst.hp + dst.firewall
		total += minf(dealt, health)
		if dealt >= health:
			total += 9.0
		else:
			total += 2.0 * (1.0 - float(health) / maxf(1.0, dst.max_hp))
	return total


func _heat_value(n: int) -> float:
	if n < 0:
		return minf(-n, c.heat) * (1.6 if c.heat >= c.heat_cap() - 3 else 0.4)
	return -float(c.heat + n) * 1.2 if c.heat + n >= c.heat_cap() else -0.35 * n


func _status_value(op: Dictionary, ctx: Dictionary) -> float:
	var n := CombatOps.amount(c, op, ctx)
	var worth := float(STATUS_VALUE.get(op.id, 2.0)) * n
	if op.id == "infection" and op.get("target", "enemy") != "self":
		return _infection_value(op, ctx, n)
	var harmful: bool = op.id in CombatOps.DEBUFFS
	var spec := str(op.get("target", "enemy" if harmful else "self"))
	if spec == "self":
		return -worth if harmful else worth
	return (worth if harmful else -worth) * (c.living().size() if spec == "all" else 1)


## Infection deals its stack every turn, so new stacks are worth more on top of old ones.
func _infection_value(op: Dictionary, ctx: Dictionary, n: int) -> float:
	var total := 0.0
	var targets: Array = c.living() if op.get("target", "") in ["all", "random"] else [ctx.target if ctx.target != null else c.living().front()]
	for dst: Unit in targets:
		if dst != null:
			total += minf(dst.hp, n * dst.status("infection") + n * (n + 1) * 0.5) * 0.7
	return total / targets.size() if op.get("target", "") == "random" else total


## Throws away the worst cards, keeps or copies the best.
func _choose() -> Array:
	var uids: Array = (c.choice.uids as Array).duplicate()
	var wants_worst: bool = c.choice.op.op in ["discard", "delete", "end_tasks"]
	uids.sort_custom(func(a: int, b: int) -> bool:
		var va := _static_value(c.card_by_uid(a))
		var vb := _static_value(c.card_by_uid(b))
		return va < vb if wants_worst else va > vb)
	return uids.slice(0, int(c.choice.min))


func _static_value(inst: CardInst) -> float:
	return Bot.rate(inst.def) + (1.0 if inst.upgraded else 0.0)


## Rough worth of a card outside any situation.
static func rate(def: CardDef) -> float:
	return {"starter": 1.0, "common": 3.0, "uncommon": 4.2, "rare": 5.5, "special": 3.0}.get(def.rarity, 2.0) if def.char != "junk" else -5.0


func _use_disk() -> void:
	var danger := _incoming() >= c.player.hp * 0.5 or c.living().any(func(e: Unit) -> bool: return e.tier() in ["boss", "elite"])
	if danger and not c.run.disks.is_empty():
		var target := c.random_enemy()
		c.use_disk(0, target.uid if target != null else -1)
