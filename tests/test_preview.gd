extends TestCase
## What the game announces is what happens: damage previews for every card, attack intents for every enemy move.

const RANDOM_CARDS_LIMIT := 8  ## More cards than this without a preview would mean that the check is empty.
const STURDY := 900


func test_every_card_does_what_its_preview_says() -> void:
	var skipped := {}
	var compared := 0
	for def: CardDef in _hurting_cards():
		if _has_unknowns(def.ops):
			skipped[def.id] = true
			continue
		for upgraded: bool in [false, true]:
			for corrupted: bool in [false, true]:
				for setup: Callable in [_plain, _messy]:
					_compare(def.id, upgraded, corrupted, setup)
					compared += 1
	ok(compared > 400, "compared only %d plays" % compared)
	ok(skipped.size() <= RANDOM_CARDS_LIMIT, "left out: %s" % ", ".join(skipped.keys()))


func test_looking_leaves_no_trace() -> void:
	for def: CardDef in _hurting_cards():
		var c := _arena(def.id, true, false, _messy)
		var before := _fingerprint(c)
		for uid: int in [1, 2, -1]:
			c.preview(_uid_of(c, def.id), uid)
		CardText.describe(c.hand[0], c, c.enemies[0])
		eq(_fingerprint(c), before, def.id)


func test_reading_intents_leaves_no_trace() -> void:
	Content.ensure()
	for encounter: Dictionary in Content.encounters:
		var c := fight([card("p_idle", {"type": "utility", "cost": 0, "ops": []})], encounter.enemies)
		for i in 2:
			c.end_turn()
		var before := _fingerprint(c)
		for enemy in c.living():
			c.intent_of(enemy)
		eq(_fingerprint(c), before, encounter.id)


func test_only_the_first_exploit_is_the_first() -> void:
	card("p_hit", {"type": "exploit", "cost": 0, "target": "enemy", "ops": [{"op": "damage", "n": 6}]})
	gear("p_pin", {"mods": [{"mod": "first_exploit", "n": 3}]})
	var c := fight(["p_hit", "p_hit", "p_hit", "p_hit", "p_hit"], [foe("p_foe")], ["p_pin"])
	for expected: int in [9, 6, 6]:
		eq(c.preview(c.hand[0].uid, 1).lost, expected, "preview")
		ok(str(expected) in CardText.describe(c.hand[0], c), "text: " + CardText.describe(c.hand[0], c))
		var hp := c.enemies[0].hp
		c.play_card(c.hand[0].uid, 1)
		eq(hp - c.enemies[0].hp, expected, "dealt")


func test_a_card_counts_itself_in_its_text() -> void:
	card("p_review", {"type": "exploit", "cost": 0, "target": "enemy",
		"ops": [{"op": "damage", "n": {"base": 8, "x": 3, "per": "cards_played"}}]})
	var c := fight(["p_review", "p_review", "p_review", "p_review", "p_review"], [foe("p_foe")])
	ok("now 11" in CardText.describe(c.hand[0], c), CardText.describe(c.hand[0], c))
	c.play_card(c.hand[0].uid, 1)
	ok("now 14" in CardText.describe(c.hand[0], c), CardText.describe(c.hand[0], c))


func test_a_blow_that_is_dodged_costs_nothing() -> void:
	card("p_twice", {"type": "exploit", "cost": 0, "target": "enemy", "ops": [{"op": "damage", "n": 30, "times": 2}]})
	var c := fight(["p_twice"], [foe("p_foe")])
	eq(c.preview(c.hand[0].uid, 1).lethal, true, "50 Integrity against 60")
	c.enemies[0].statuses["phase"] = 1
	eq(c.preview(c.hand[0].uid, 1).lost, 30, "one of two lands")
	eq(c.preview(c.hand[0].uid, 1).lethal, false, "and does not kill")


func test_every_attack_lands_as_announced() -> void:
	Content.ensure()
	var compared := 0
	for def: EnemyDef in Content.enemies.values().filter(func(d: EnemyDef) -> bool: return not d.id.begins_with("p_")):
		for move: String in def.moves:
			for turns: int in [0, 1]:
				compared += int(_compare_move(def.id, move, turns))
	ok(compared > 250, "compared only %d moves" % compared)


func test_every_encounter_lands_as_announced() -> void:
	Content.ensure()
	var compared := 0
	for encounter: Dictionary in Content.encounters:
		var c := fight([card("p_idle", {"type": "utility", "cost": 0, "ops": []})], encounter.enemies)
		c.player.max_hp = STURDY
		for round in 4:
			c.player.hp = STURDY
			c.player.statuses.erase("phase")
			compared += _compare_round(c, "%s, turn %d" % [encounter.id, c.turn])
			if c.phase != "player":
				break
	ok(compared > 600, "compared only %d attacks" % compared)


# --- Helpers ----------------------------------------------------------------------------------------

func _hurting_cards() -> Array:
	Content.ensure()
	return Content.cards.values().filter(func(d: CardDef) -> bool:
		return not d.id.begins_with("p_") and d.char != "test" and _has(d.ops, ["damage", "hurt", "execute", "detonate"]))


func _has(ops: Array, names: Array) -> bool:
	return ops.any(func(op: Dictionary) -> bool:
		return op.op in names or ["ops", "then", "else"].any(func(k: String) -> bool: return op.has(k) and _has(op[k], names)))


## Random targets, random effects and chances cannot be previewed.
func _has_unknowns(ops: Array) -> bool:
	return ops.any(func(op: Dictionary) -> bool:
		return op.op in ["random_of", "play_top", "replay_last"] or op.get("target", "") == "random" \
				or (op.has("cond") and (op.cond as Dictionary).has("chance")) \
				or ["ops", "then", "else"].any(func(k: String) -> bool: return op.has(k) and _has_unknowns(op[k])))


func _arena(id: String, upgraded: bool, corrupted: bool, setup: Callable) -> Combat:
	var filler := card("p_filler", {"type": "utility", "cost": 0, "target": "none", "ops": []})
	foe("p_sturdy", {"hp": [STURDY, STURDY]})
	gear("p_first", {"mods": [{"mod": "first_exploit", "n": 3}]})
	var c := fight([filler, filler, filler, filler, filler, filler, filler, filler], ["p_sturdy", "p_sturdy"], ["p_first"])
	c.hand[0] = c.new_card(id, upgraded, corrupted)
	c.cpu = 6
	setup.call(c)
	c.take_events()
	return c


func _plain(_c: Combat) -> void:
	pass


## A bit of everything that can change a number.
func _messy(c: Combat) -> void:
	card("p_poke", {"type": "exploit", "cost": 0, "target": "enemy", "ops": [{"op": "damage", "n": 1}]})
	card("p_task", {"type": "process", "cost": 0, "target": "none", "ram": 1, "ops": []})
	for id: String in ["p_poke", "p_task", "p_task"]:
		c.hand.append(c.new_card(id))
		c.play_card(c.hand.back().uid, 2)
	for i in 3:
		c.deleted_pile.append(c.new_card("p_filler"))
	c.discard_pile.append(c.new_card("p_filler", false, true))
	c.player.hp = 41
	c.player.firewall = 9
	c.heat = 5
	c.player.statuses.merge({"voltage": 2, "stealth": 2, "fork": 1, "phase": 2, "throttled": 1}, true)
	c.enemies[0].firewall = 7
	c.enemies[0].statuses.merge({"exposed": 2, "phase": 1, "backdoor": 2, "infection": 6}, true)


func _uid_of(c: Combat, id: String) -> int:
	for inst in c.hand:
		if inst.def.id == id:
			return inst.uid
	return -1


func _compare(id: String, upgraded: bool, corrupted: bool, setup: Callable) -> void:
	var c := _arena(id, upgraded, corrupted, setup)
	var uid := _uid_of(c, id)
	var target := c.enemies[0]
	var told: Dictionary = c.preview(uid, target.uid)
	var is_played := c.play_card(uid, target.uid)
	while c.phase == "choice":
		c.resolve_choice((c.choice.uids as Array).slice(0, int(c.choice.min)))
	var where := "%s%s%s, %s" % [id, "+" if upgraded else "", " corrupted" if corrupted else "", setup.get_method()]
	ok(is_played, "%s cannot be played: %s" % [where, c.can_play(uid)])
	# A corrupted card can glitch, and a glitch may do anything.
	if c.turn_count("glitch") == 0:
		var by_card := c.take_events().filter(func(e: Dictionary) -> bool:
			return e.t == "damage" and int(e.dst) == target.uid and e.kind in ["attack", "hurt", "loss", "execute", "detonate"])
		eq(by_card.reduce(func(sum: int, e: Dictionary) -> int: return sum + int(e.n), 0), told.get("lost", -1), where)


func _compare_move(id: String, move: String, turns: int) -> bool:
	var c := fight(["p_idle"] if Content.cards.has("p_idle") else [card("p_idle", {"type": "utility", "cost": 0, "ops": []})], [id])
	c.player.max_hp = STURDY
	c.player.hp = STURDY
	for i in turns:
		c.end_turn()
	var enemy := c.enemies[0]
	if not enemy.alive or c.phase != "player":
		return false
	enemy.move_id = move
	c.player.hp = STURDY
	c.player.statuses.erase("phase")
	var intent := c.intent_of(enemy)
	if intent.any(func(i: Dictionary) -> bool: return i.kind in ["unknown", "lag"]):
		return false
	var told := 0
	for part: Dictionary in intent:
		told += int(part.n) * int(part.times) if part.kind == "attack" else 0
	c.take_events()
	c.end_turn()
	var dealt := 0
	for e: Dictionary in c.take_events():
		if e.t == "damage" and e.kind == "attack" and int(e.src) == enemy.uid and int(e.dst) == 0:
			dealt += int(e.n) + int(e.blocked)
	eq(dealt, told, "%s, %s, after %d turns" % [id, move, turns])
	return true


## Compares what every enemy shows with what it does, as long as nothing random comes in between.
func _compare_round(c: Combat, where: String) -> int:
	var told := {}
	for enemy in c.living():
		var intent := c.intent_of(enemy)
		if intent.any(func(i: Dictionary) -> bool: return i.kind in ["unknown", "lag"]) or _buffs_somebody(enemy.move().ops):
			break  # What follows depends on it.
		told[enemy.uid] = 0
		for part: Dictionary in intent:
			told[enemy.uid] += int(part.n) * int(part.times) if part.kind == "attack" else 0
	c.take_events()
	c.end_turn()
	var dealt := {}
	for e: Dictionary in c.take_events():
		if e.t == "damage" and e.kind == "attack" and int(e.dst) == 0:
			dealt[int(e.src)] = int(dealt.get(int(e.src), 0)) + int(e.n) + int(e.blocked)
	for uid: int in told:
		eq(int(dealt.get(uid, 0)), told[uid], "%s: %s" % [where, c.unit(uid).name])
	return told.size()


func _buffs_somebody(ops: Array) -> bool:
	return ops.any(func(op: Dictionary) -> bool: return op.get("target", "") == "ally")


func _fingerprint(c: Combat) -> String:
	var units := [c.player] + c.enemies
	return str([units.map(func(u: Unit) -> Array: return [u.hp, u.firewall, u.statuses, u.alive]),
		c.hand.map(func(i: CardInst) -> int: return i.uid), c.limbo.size(), c.cpu, c.heat, c.run.scrap, c.rng.state,
		c._counts, c._events.size(), c._main.size(), c._reactions.size()])
