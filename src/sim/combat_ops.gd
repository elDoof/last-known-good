class_name CombatOps
extends RefCounted
## Ops that act on units and resources. Card-pile ops live in CardOps.

const BUFFS := ["voltage", "shielding", "phase", "stealth", "retaliate", "insulated", "repair", "fork", "overvolt", "hardened"]
const DEBUFFS := ["exposed", "throttled", "leaky", "infection", "lag", "backdoor", "spoofed", "encrypted"]
const CAN_BE_NEGATIVE := ["voltage", "shielding"]
const SCALED := ["damage", "hurt", "firewall", "heal", "status", "heat"]
const EXECUTE_BOSS_DAMAGE := 20

const HANDLERS := {
	"damage": true, "hurt": true, "lose_hp": true, "firewall": true, "heal": true, "max_hp": true, "heat": true,
	"set_heat": true, "cpu": true, "cpu_next": true, "ram": true, "slots": true, "status": true,
	"multiply_status": true, "clear_status": true, "spread": true, "detonate": true, "scrap": true,
	"steal_firewall": true, "strip_firewall": true, "scramble": true, "execute": true, "random_of": true, "if": true,
	"repeat": true, "end_turn": true, "extra_turn": true, "summon": true, "steal_scrap": true, "steal_card": true,
	"lock_card": true, "next": true, "flee": true, "phase_to": true, "draw_next": true, "glitch": true,
}


static func run_op(c: Combat, name: String, op: Dictionary, ctx: Dictionary) -> void:
	match name:
		"damage": _damage(c, op, ctx)
		"hurt":
			for dst in targets(c, op.get("target", "enemy"), ctx):
				hit(c, ctx.src, dst, amount(c, op, ctx), bool(op.get("pierce", false)), "hurt")
		"lose_hp":
			for dst in targets(c, op.get("target", "self"), ctx):
				hit(c, ctx.src, dst, amount(c, op, ctx), true, "loss")
		"firewall":
			for dst in targets(c, op.get("target", "self"), ctx):
				gain_firewall(c, dst, amount(c, op, ctx), ctx)
		"heal":
			for dst in targets(c, op.get("target", "self"), ctx):
				heal(c, dst, amount(c, op, ctx))
		"max_hp": _max_hp(c, amount(c, op, ctx))
		"heat": add_heat(c, amount(c, op, ctx), ctx.kind == "card")
		"set_heat": add_heat(c, amount(c, op, ctx) - c.heat, false)
		"cpu":
			c.cpu = maxi(0, c.cpu + amount(c, op, ctx))
			c.ev("cpu", {"total": c.cpu})
		"cpu_next": c.cpu_next += amount(c, op, ctx)
		"draw_next": c.draw_next += amount(c, op, ctx)
		"ram": c.ram_bonus += amount(c, op, ctx)
		"slots": c.slot_bonus += amount(c, op, ctx)
		"status":
			for dst in targets(c, op.get("target", _default_target(str(op.id))), ctx):
				add_status(c, dst, str(op.id), amount(c, op, ctx), ctx.src)
		"scrap": gain_scrap(c, amount(c, op, ctx))
		"random_of": c.push_front(op.options[c.rng.randi() % (op.options as Array).size()], ctx)
		"if": c.push_front(op.then if Amounts.cond(op.cond, c, ctx) else op.get("else", []), ctx)
		"repeat":
			for i in clampi(amount(c, op, ctx), 0, 50):
				c.push_front(op.ops, ctx)
		"end_turn": c.push_flow(["_forced_end"])
		"extra_turn": _extra_turn(c, ctx)
		"glitch": Glitch.roll(c, op, ctx)
		_: _run_status_or_enemy_op(c, name, op, ctx)


static func _run_status_or_enemy_op(c: Combat, name: String, op: Dictionary, ctx: Dictionary) -> void:
	match name:
		"multiply_status":
			for dst in targets(c, op.get("target", "enemy"), ctx):
				var now := dst.status(str(op.id))
				add_status(c, dst, str(op.id), int(now * float(op.x)) - now, ctx.src)
		"clear_status":
			for dst in targets(c, op.get("target", "self"), ctx):
				_clear_status(c, dst, op, ctx)
		"spread": _spread(c, op, ctx)
		"detonate": _detonate(c, op, ctx)
		"steal_firewall":
			for dst in targets(c, op.get("target", "enemy"), ctx):
				var taken := strip_firewall(c, dst)
				if taken > 0:
					gain_firewall(c, ctx.src, taken, {"kind": "system"})
		"strip_firewall":
			for dst in targets(c, op.get("target", "enemy"), ctx):
				strip_firewall(c, dst)
		"scramble":
			for dst in targets(c, op.get("target", "enemy"), ctx):
				if not dst.is_player:
					EnemyAI.choose(c, dst, true)
		"execute": _execute_below(c, op, ctx)
		_: EnemyAI.run_op(c, name, op, ctx)


# --- Amounts and targets ----------------------------------------------------------------------------

static func amount(c: Combat, op: Dictionary, ctx: Dictionary) -> int:
	var n := Amounts.value(op.get("n", 1), c, ctx)
	var mult := float(ctx.get("mult", 1.0))
	if mult == 1.0 or not (op.op in SCALED):
		return n
	return ceili(n * mult) if n > 0 else floori(n * mult)


static func _default_target(status_id: String) -> String:
	return "enemy" if status_id in DEBUFFS else "self"


static func targets(c: Combat, spec: String, ctx: Dictionary) -> Array[Unit]:
	var out: Array[Unit] = []
	var src: Unit = ctx.src
	if spec == "self":
		out.append(src)
		return out
	if not src.is_player:
		return _enemy_side_targets(c, spec, src, ctx)
	match spec:
		"all": return c.living()
		"random":
			_append_unit(out, c.random_enemy())
		_:
			var chosen: Unit = ctx.get("target")
			_append_unit(out, chosen if chosen != null and chosen.alive and not chosen.is_player else c.random_enemy())
	return out


static func _enemy_side_targets(c: Combat, spec: String, src: Unit, ctx: Dictionary) -> Array[Unit]:
	var out: Array[Unit] = []
	match spec:
		"allies": return c.living().filter(func(e: Unit) -> bool: return e != src)
		"all_allies": return c.living()
		"ally": _append_unit(out, c.random_enemy(src))
		_:
			if ctx.get("spoofed", false):
				var victim := c.random_enemy(src)
				out.append(victim if victim != null else src)
			else:
				out.append(c.player)
	return out


static func _append_unit(list: Array[Unit], who: Unit) -> void:
	if who != null:
		list.append(who)


# --- Damage -----------------------------------------------------------------------------------------

static func _damage(c: Combat, op: Dictionary, ctx: Dictionary) -> void:
	var times := Amounts.value(op.get("times", 1), c, ctx)
	var base := amount(c, op, ctx)
	var src: Unit = ctx.src
	var was_standing := src.alive  # What a death sets off may still strike.
	ctx.last_damage = 0
	ctx.killed = false
	for i in clampi(times, 0, 99):
		var struck := targets(c, op.get("target", "enemy"), ctx)
		if not struck.is_empty():
			c.ev("attack", {"src": src.uid, "dst": struck[0].uid, "all": struck.size() > 1, "again": i > 0, "by": ctx.kind})
		for dst in struck:
			var was_alive := dst.alive
			ctx.last_damage += attack(c, ctx, dst, base, bool(op.get("pierce", false)))
			if was_alive and not dst.alive:
				ctx.killed = true
		if c.living().is_empty() or c.player.hp <= 0 or (was_standing and not src.alive):
			break


## Damage one attack hit would do before Firewall. Pure, so previews and rules text share it.
static func attack_value(c: Combat, ctx: Dictionary, dst: Unit, base: int) -> int:
	var src: Unit = ctx.src
	var n := float(base + src.status("voltage"))
	var pct := src.damage_pct
	var card: CardInst = ctx.get("card")
	if src.is_player:
		pct += c.mod("damage_pct")
		if card != null and card.def.type == "exploit":
			n += c.mod("damage")
			if c.turn_count("exploit") == (1 if card in c.limbo else 0):  # A card being played has been counted.
				n += c.mod("first_exploit")
	if ctx.get("stealth", false):
		pct += 1.0
	n *= 1.0 + pct
	if src.status("throttled") > 0:
		n *= 0.75
	if dst != null:
		if dst.status("exposed") > 0:
			n *= 1.5
		if dst.status("stealth") > 0:
			n *= 0.5
		n += dst.status("backdoor")
		if dst.status("hardened") > 0:
			n = minf(n, dst.status("hardened"))
	return maxi(0, floori(n))


static func attack(c: Combat, ctx: Dictionary, dst: Unit, base: int, pierce: bool) -> int:
	if not dst.alive:
		return 0
	var src: Unit = ctx.src
	if dst.status("phase") > 0:
		add_status(c, dst, "phase", -1, dst)
		c.ev("dodge", {"dst": dst.uid})
		if dst.is_player:
			c.stat("hits_phased")
			c.triggers.player("dodge", src, 1)
		return 0
	var dealt := hit(c, src, dst, attack_value(c, ctx, dst, base), pierce, "attack")
	if dst.status("retaliate") > 0 and src != dst and src.alive:
		hit(c, dst, src, dst.status("retaliate"), false, "retaliate")
	return dealt


## Applies damage and returns Integrity lost.
static func hit(c: Combat, src: Unit, dst: Unit, n: int, pierce: bool, kind: String) -> int:
	if not dst.alive or n < 0:
		return 0
	var blocked := 0 if pierce else mini(dst.firewall, n)
	dst.firewall -= blocked
	var lost := mini(n - blocked, dst.hp)
	var overkill := n - blocked
	dst.hp -= lost
	c.ev("damage", {"src": src.uid, "dst": dst.uid, "n": overkill, "blocked": blocked, "hp": dst.hp, "fw": dst.firewall, "kind": kind})
	if dst.is_player:
		_after_player_hit(c, src, lost, blocked, kind)
	else:
		_after_enemy_hit(c, src, dst, overkill, blocked, kind)
	return overkill


static func _after_player_hit(c: Combat, src: Unit, lost: int, blocked: int, kind: String) -> void:
	if kind == "attack":
		c.triggers.player("hit_taken", src, lost)
	if blocked > 0 and c.player.firewall == 0:
		c.triggers.player("firewall_broken", src, blocked)
	if lost <= 0:
		return
	c.stat("damage_taken", lost)
	c.triggers.player("hp_lost", src if not src.is_player else null, lost)
	if kind == "attack" and c.player.status("stealth") > 0:
		add_status(c, c.player, "stealth", -1, c.player)


static func _after_enemy_hit(c: Combat, src: Unit, dst: Unit, n: int, blocked: int, kind: String) -> void:
	if src.is_player:
		c.stat("damage", n)
		c.stats["max_hit"] = maxi(int(c.stats.get("max_hit", 0)), n)
		if kind == "attack":
			c.triggers.player("exploit_hit", dst, n)
	if kind == "attack":
		c.triggers.enemy(dst, "hit_taken", src, n)
	if blocked > 0 and dst.firewall == 0:
		c.triggers.enemy(dst, "firewall_broken", src, blocked)
	if n > 0:
		c.triggers.enemy(dst, "hp_lost", src, n)
	if dst.hp <= 0:
		kill(c, dst)
	else:
		EnemyAI.check_phase(c, dst)


static func kill(c: Combat, dst: Unit) -> void:
	dst.alive = false
	dst.hp = 0
	c.ev("death", {"dst": dst.uid})
	c.stat("kills")
	EnemyAI.return_stolen(c, dst)
	c.triggers.enemy(dst, "death", c.player)
	for other in c.living():
		c.triggers.enemy(other, "ally_death", dst)
	c.triggers.player("enemy_killed", dst, 1)


static func _execute_below(c: Combat, op: Dictionary, ctx: Dictionary) -> void:
	for dst in targets(c, op.get("target", "enemy"), ctx):
		if dst.tier() == "boss":
			hit(c, ctx.src, dst, EXECUTE_BOSS_DAMAGE, false, "hurt")
		elif dst.hp_ratio() <= float(op.pct):
			hit(c, ctx.src, dst, dst.hp, true, "execute")
			ctx.killed = not dst.alive


# --- Defence, healing, heat -------------------------------------------------------------------------

static func firewall_value(c: Combat, dst: Unit, n: int, ctx: Dictionary) -> int:
	var total := float(n)
	if ctx.get("kind", "") in ["card", "task", "enemy"]:
		total += dst.status("shielding")
		if dst.is_player:
			total += c.mod("firewall")
	if dst.status("leaky") > 0:
		total *= 0.75
	return maxi(0, floori(total))


static func gain_firewall(c: Combat, dst: Unit, n: int, ctx: Dictionary) -> void:
	var gained := firewall_value(c, dst, n, ctx)
	if gained <= 0:
		return
	dst.firewall += gained
	c.ev("firewall", {"dst": dst.uid, "n": gained, "fw": dst.firewall})
	if dst.is_player:
		c.count("firewall", gained)
		c.triggers.player("firewall_gained", null, gained)


static func strip_firewall(c: Combat, dst: Unit) -> int:
	var taken := dst.firewall
	dst.firewall = 0
	if taken > 0:
		c.ev("firewall", {"dst": dst.uid, "n": -taken, "fw": 0})
	return taken


static func heal(c: Combat, dst: Unit, n: int) -> void:
	if dst.is_player:
		n = floori(n * (1.0 + c.mod("heal_pct")))
	var healed := clampi(n, 0, dst.max_hp - dst.hp)
	if healed > 0 and dst.alive:
		dst.hp += healed
		c.ev("heal", {"dst": dst.uid, "n": healed, "hp": dst.hp})


static func _max_hp(c: Combat, n: int) -> void:
	c.player.max_hp = maxi(1, c.player.max_hp + n)
	c.player.hp = clampi(c.player.hp + maxi(0, n), 0, c.player.max_hp)
	c.run.max_hp = c.player.max_hp
	c.ev("heal", {"dst": 0, "n": maxi(0, n), "hp": c.player.hp})


static func add_heat(c: Combat, n: int, from_card: bool) -> void:
	if n > 0 and from_card:
		n = maxi(0, n + int(c.mod("heat_gain")))
	var before := c.heat
	c.heat = maxi(0, c.heat + n)
	var change := c.heat - before
	if change == 0:
		return
	c.ev("heat", {"n": change, "total": c.heat})
	if change > 0:
		c.triggers.player("heat_gained", null, change)
	else:
		c.triggers.player("heat_vented", null, -change)


static func gain_scrap(c: Combat, n: int) -> void:
	var before := c.run.scrap
	c.run.scrap = maxi(0, before + n)
	if n > 0:
		c.stat("scrap_earned", n)
	c.ev("scrap", {"n": c.run.scrap - before})


# --- Statuses ---------------------------------------------------------------------------------------

static func add_status(c: Combat, dst: Unit, id: String, n: int, src: Unit) -> void:
	if n == 0 or not dst.alive:
		return
	if n > 0 and id == "infection" and src.is_player and not dst.is_player:
		n += int(c.mod("infection"))
		c.stat("infection_applied", n)
	var total := dst.status(id) + n
	if not (id in CAN_BE_NEGATIVE):
		total = maxi(0, total)
	if total == 0:
		dst.statuses.erase(id)
	else:
		dst.statuses[id] = total
	c.ev("status", {"dst": dst.uid, "id": id, "n": n, "total": total})
	if n <= 0:
		return
	if dst.is_player:
		if not c.player_side:
			dst.fresh[id] = true
		c.triggers.player("status_received", src if not src.is_player else null, n, {"id": id})
	elif src.is_player:
		c.triggers.player("status_applied", dst, n, {"id": id})


static func _clear_status(c: Combat, dst: Unit, op: Dictionary, ctx: Dictionary) -> void:
	var ids: Array = [op.id] if op.has("id") else (DEBUFFS if op.get("kind", "debuff") == "debuff" else BUFFS)
	var cleared := 0
	for id: String in ids:
		var now := dst.status(id)
		if now > 0 or (now < 0 and op.has("id")):
			cleared += absi(now)
			add_status(c, dst, id, -now, ctx.src)
	if not op.has("id") and op.get("kind", "debuff") == "debuff":
		for id: String in CAN_BE_NEGATIVE:
			if dst.status(id) < 0:
				add_status(c, dst, id, -dst.status(id), ctx.src)
	ctx.last_count = cleared


static func _spread(c: Combat, op: Dictionary, ctx: Dictionary) -> void:
	var origin: Unit = ctx.get("target")
	if op.get("target", "enemy") == "self":
		origin = ctx.src
	if origin == null:
		origin = c.random_enemy()
	if origin == null:
		return
	var n := origin.status(str(op.id))
	for other in c.living():
		if other != origin and n > 0:
			add_status(c, other, str(op.id), n, ctx.src)


static func _detonate(c: Combat, op: Dictionary, ctx: Dictionary) -> void:
	for dst in targets(c, op.get("target", "enemy"), ctx):
		var id := str(op.get("id", "infection"))
		var stacks := dst.status(id)
		if stacks <= 0:
			continue
		if bool(op.get("consume", true)):
			add_status(c, dst, id, -stacks, ctx.src)
		ctx.last_damage = hit(c, ctx.src, dst, floori(stacks * float(op.get("x", 1))), true, "detonate")
		ctx.killed = not dst.alive


## Every card gives one extra turn per fight. All copies made during the fight share one, so that a machine that
## makes copies cannot stop time for good. Disks are used up anyway.
static func _extra_turn(c: Combat, ctx: Dictionary) -> void:
	var card: CardInst = ctx.get("card")
	var key := str(ctx.kind)
	if card != null:
		key = "copy of " + card.def.id if card.temporary else str(card.uid)
	if key != "disk" and c.extra_turn_sources.has(key):
		c.ev("note", {"text": "%s has given its extra turn already." % (card.def.name if card != null else "This")})
		return
	c.extra_turn_sources[key] = true
	c.extra_turn_pending = true
