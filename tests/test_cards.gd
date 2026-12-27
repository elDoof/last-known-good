extends TestCase
## Every card of the game, played in a busy fight in every version: no effect may break, lose a card or bend a limit.

const STURDY := 900
const VERSIONS := [[false, false], [true, false], [false, true], [true, true]]
const PILES := ["hand", "draw_pile", "discard_pile", "deleted_pile", "tasks", "storage", "limbo"]


func test_every_card_can_be_played_and_none_goes_missing() -> void:
	var played := 0
	for id: String in _real_cards():
		for version: Array in VERSIONS:
			var c := _busy_fight(id, version[0], version[1])
			var inst := c.hand[0]
			var name := "%s%s%s" % [id, "+" if version[0] else "", " corrupted" if version[1] else ""]
			if inst.has_keyword("unplayable"):
				continue
			var before := _all_cards(c)
			ok(c.play_card(inst.uid, 1), "%s cannot be played: %s" % [name, c.can_play(inst.uid)])
			_answer(c)
			_check(c, before, name)
			c.end_turn()
			_answer(c)
			_check(c, before, name + ", a turn later")
			played += 1
	ok(played > 800, "only %d plays" % played)


func test_playback_repeats_the_last_card() -> void:
	card("t_hit", {"type": "exploit", "cost": 0, "target": "enemy", "ops": [{"op": "damage", "n": 7}]})
	card("t_again", {"type": "utility", "cost": 0, "ops": [{"op": "replay_last"}]})
	var c := fight(["t_hit", "t_hit", "t_again", "t_again", "t_again"], [foe("f")])
	play(c, "t_again")
	eq(c.enemies[0].hp, 50, "nothing to repeat yet")
	play(c, "t_hit", 1)
	play(c, "t_again", 1)
	eq(c.enemies[0].hp, 36, "7 twice")
	play(c, "t_again", 1)
	eq(c.enemies[0].hp, 36, "a repetition cannot be repeated without end")


func test_lowering_the_maximum_lasts_beyond_the_fight() -> void:
	card("t_sell", {"type": "anomaly", "cost": 0, "ops": [{"op": "max_hp", "n": -3}]})
	card("t_grow", {"type": "anomaly", "cost": 0, "ops": [{"op": "max_hp", "n": 5}]})
	var c := fight(["t_sell", "t_grow"], [foe("f")])
	play(c, "t_sell")
	eq([c.player.hp, c.player.max_hp, c.run.max_hp], [67, 67, 67], "Integrity comes down with it")
	c.player.hp = 20
	play(c, "t_grow")
	eq([c.player.hp, c.player.max_hp, c.run.max_hp], [25, 72, 72], "a raise is filled up")


func test_a_card_can_install_another() -> void:
	card("t_fan", {"type": "process", "size": 2, "cost": 1})
	card("t_kit", {"type": "utility", "cost": 0, "ops": [{"op": "install", "card": "t_fan"}]})
	var c := fight(["t_kit", "t_kit"], [foe("f")])
	play(c, "t_kit")
	eq(c.tasks.map(func(i: CardInst) -> String: return i.def.id), ["t_fan"], "it runs without having been drawn or paid for")
	play(c, "t_kit")
	eq(c.tasks.size(), 1, "two of these do not fit into 3 RAM")
	ok(c.ram_used() <= c.ram_max(), "and nothing is squeezed in")


func test_every_counter_counts() -> void:
	card("t_proc", {"type": "process", "size": 1, "cost": 0})
	card("t_peri", {"type": "peripheral", "size": 1, "cost": 0, "charges": 3})
	var c := fight(["t_proc", "t_peri"], [foe("f")])
	play(c, "t_proc")
	play(c, "t_peri")
	var target := c.enemies[0]
	target.hp = 41
	target.firewall = 6
	target.statuses["infection"] = 4
	var expected := {"processes": 1, "peripherals": 1, "target:firewall": 6, "target:missing_hp": 9, "target:hp": 41, "target:infection": 4}
	for name: String in expected:
		eq(Amounts.counter(name, c, c.make_ctx(c.player, target, "card")), expected[name], name)
	eq(Amounts.counter("target:hp", c, c.make_ctx(c.player, null, "card")), 0, "without a target")


# --- Helpers ----------------------------------------------------------------------------------------

func _real_cards() -> Array:
	Content.ensure()
	return Content.cards.keys().filter(func(id: String) -> bool: return Content.cards[id].char != "test")


## Something in every pile, something on everybody, and enough of everything to pay for the card.
func _busy_fight(id: String, upgraded: bool, corrupted: bool) -> Combat:
	card("t_calm", {"type": "utility", "cost": 1, "ops": []})
	card("t_poke", {"type": "exploit", "cost": 0, "target": "enemy", "ops": [{"op": "damage", "n": 1}]})
	card("t_run", {"type": "process", "size": 1, "cost": 0, "triggers": [{"on": "turn_start", "ops": [{"op": "firewall", "n": 1}]}]})
	foe("t_wall", {"hp": [STURDY, STURDY]})
	var deck := []
	for i in 6:
		deck.append_array(["t_calm", "t_poke"])
	var c := fight(deck, ["t_wall", "t_wall"])
	c.run.scrap = 200
	c.hand.append(c.new_card("t_run"))
	c.play_card(c.hand.back().uid)
	var poke: CardInst = c.new_card("t_poke")
	c.hand.append(poke)
	c.play_card(poke.uid, 2)
	c.deleted_pile.append(c.new_card("t_calm"))
	c.discard_pile.append(c.new_card("t_poke", false, true))
	c.save_card(c.hand[-1].uid)
	c.hand.push_front(c.new_card(id, upgraded, corrupted))
	c.cpu = 9
	c.ram_bonus = 3
	c.heat = 4
	c.player.firewall = 8
	c.player.hp = 50
	c.player.statuses.merge({"voltage": 1, "infection": 2, "stealth": 1}, true)
	c.enemies[0].firewall = 5
	c.enemies[0].statuses.merge({"infection": 5, "exposed": 1, "backdoor": 1}, true)
	return c


## Takes the fewest cards that will do.
func _answer(c: Combat) -> void:
	for i in 20:
		if c.phase != "choice":
			return
		var fewest := maxi(int(c.choice.min), mini(1, int(c.choice.max)))
		c.resolve_choice((c.choice.uids as Array).slice(0, fewest))
	ok(false, "asks without end")


func _all_cards(c: Combat) -> Array:
	var out := []
	for pile: String in PILES:
		out.append_array(c.get(pile))
	return out


func _check(c: Combat, before: Array, name: String) -> void:
	if c.phase == "won" or c.phase == "lost":
		return
	var now := _all_cards(c)
	var once := {}
	for inst: CardInst in now:
		ok(not once.has(inst.uid), "%s: %s is in two places" % [name, inst.def.id])
		once[inst.uid] = true
	for inst: CardInst in before:
		ok(once.has(inst.uid), "%s: %s has gone missing" % [name, inst.def.id])
	eq(c.limbo.size(), 0, name + ": nothing left hanging")
	ok(c.hand.size() <= c.hand_max(), "%s: %d cards in hand" % [name, c.hand.size()])
	ok(c.ram_used() <= c.ram_max(), "%s: %d of %d RAM" % [name, c.ram_used(), c.ram_max()])
	ok(c.storage.size() <= c.storage_max(), "%s: %d stored" % [name, c.storage.size()])
	ok(c.cpu >= 0 and c.heat >= 0 and c.run.scrap >= 0, "%s: %d CPU, %d Heat, %d scrap" % [name, c.cpu, c.heat, c.run.scrap])
	for unit: Unit in [c.player] + c.enemies:
		ok(unit.hp >= 0 and unit.hp <= unit.max_hp and unit.firewall >= 0, "%s: %s has %d/%d and %d Firewall" % [name, unit.name, unit.hp, unit.max_hp, unit.firewall])
		ok(unit.statuses.values().all(func(n: Variant) -> bool: return int(n) >= 0), "%s: %s" % [name, unit.statuses])
