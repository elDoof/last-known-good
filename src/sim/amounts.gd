class_name Amounts
extends RefCounted
## Resolves numbers and conditions written in the data language (CONTRACT sections 2 and 3).


static func value(raw: Variant, c: Combat, ctx: Dictionary) -> int:
	if raw is Dictionary:
		var base := float(raw.get("base", 0))
		var x := float(raw.get("x", 1))
		var total := base + floorf(x * counter(str(raw.per), c, ctx))
		if raw.has("max"):
			total = minf(total, float(raw.max))
		return int(total)
	return int(raw)


static func counter(name: String, c: Combat, ctx: Dictionary) -> int:
	var src: Unit = ctx.get("src", c.player)
	if name.begins_with("self:"):
		return src.status(name.substr(5))
	if name.begins_with("target:"):
		return _target_counter(name.substr(7), ctx.get("target"))
	match name:
		"heat": return c.heat
		"heat_room": return maxi(0, c.heat_cap() - c.heat)
		"cpu": return c.cpu
		"turn": return c.turn
		"hand_size": return c.hand.size()
		"cards_played": return c.turn_count("cards")
		"exploits_played": return c.turn_count("exploit")
		"utilities_played": return c.turn_count("utility")
		"firewall": return src.firewall
		"missing_hp": return src.max_hp - src.hp
		"hp": return src.hp
		"ram_used": return c.ram_used()
		"ram_free": return c.ram_max() - c.ram_used()
		"processes": return c.count_tasks("process")
		"peripherals": return c.count_tasks("peripheral")
		"running": return c.tasks.size()
		"draw_size": return c.draw_pile.size()
		"discard_size": return c.discard_pile.size()
		"deleted_size": return c.deleted_pile.size()
		"storage_size": return c.storage.size()
		"infection_total": return c.enemies.reduce(func(sum: int, e: Unit) -> int: return sum + (e.status("infection") if e.alive else 0), 0)
		"enemies": return c.living().size()
		"overclocks": return c.overclocks
		"corrupted_in_hand": return c.hand.filter(func(i: CardInst) -> bool: return i.corrupted).size()
		"corrupted_in_deck": return c.all_cards().filter(func(i: CardInst) -> bool: return i.corrupted).size()
		"glitches": return c.turn_count("glitch")
		"hardware_count": return c.run.hardware.size()
		"scrap": return c.run.scrap
		"x_cpu": return ctx.get("x", 0)
		"last_damage": return ctx.get("last_damage", 0)
		"last_count": return ctx.get("last_count", 0)
		"trigger_n": return ctx.get("n", 0)
		"deck_size": return c.run.deck.size()
		"cards_drawn": return c.turn_count("drawn")
		"firewall_gained": return c.turn_count("firewall")
		"tasks_ended": return c.turn_count("tasks_ended")
	push_error("Unknown counter: " + name)
	return 0


static func _target_counter(name: String, target: Variant) -> int:
	if target == null:
		return 0
	var unit: Unit = target
	match name:
		"firewall": return unit.firewall
		"missing_hp": return unit.max_hp - unit.hp
		"hp": return unit.hp
	return unit.status(name)


static func cond(d: Variant, c: Combat, ctx: Dictionary) -> bool:
	if not (d is Dictionary) or d.is_empty():
		return true
	if d.has("not"):
		return not cond(d["not"], c, ctx)
	if d.has("all_of"):
		return (d.all_of as Array).all(func(sub: Dictionary) -> bool: return cond(sub, c, ctx))
	if d.has("per"):
		return _compare(counter(str(d.per), c, ctx), d)
	var target: Unit = ctx.get("target")
	if d.has("target_has"):
		return target != null and target.status(str(d.target_has)) > 0
	if d.has("self_has"):
		return (ctx.src as Unit).status(str(d.self_has)) > 0
	if d.has("corrupted"):
		return ctx.get("card") != null and (ctx.card as CardInst).corrupted == bool(d.corrupted)
	if d.has("target_intent"):
		return target != null and not target.is_player and Intents.has(c, target, str(d.target_intent))
	if d.has("killed"):
		return bool(ctx.get("killed", false)) == bool(d.killed)
	if d.has("stored_this_turn"):
		return (c.turn_count("stored") > 0) == bool(d.stored_this_turn)
	if d.has("overclocked"):
		return (c.turn_count("overclock") > 0) == bool(d.overclocked)
	if d.has("chance"):
		return c.rng.randf() < float(d.chance)
	push_error("Unknown condition: %s" % d)
	return false


static func _compare(n: int, d: Dictionary) -> bool:
	if d.has("gte") and n < int(d.gte):
		return false
	if d.has("lte") and n > int(d.lte):
		return false
	if d.has("eq") and n != int(d.eq):
		return false
	return true


static func matches_filter(inst: CardInst, filter: Variant) -> bool:
	if not (filter is Dictionary):
		return true
	if filter.has("type") and inst.def.type != filter.type:
		return false
	if filter.has("cost") and inst.base_cost() != int(filter.cost):
		return false
	if filter.has("corrupted") and inst.corrupted != bool(filter.corrupted):
		return false
	if filter.has("char") and inst.def.char != filter.char:
		return false
	if filter.has("rarity") and inst.def.rarity != filter.rarity:
		return false
	return true
