extends TestCase
## The balance bot has to avoid plain blunders, otherwise its win rates say more about the bot than about the cards.


func _attack(id := "t_strike", extra := []) -> String:
	card(id, {"type": "exploit", "target": "enemy", "cost": 0 if not extra.is_empty() else 1, "ops": [{"op": "damage", "n": 6}] + extra})
	return id


func test_plays_its_attacks_before_a_card_that_ends_the_turn() -> void:
	_attack()
	card("t_sleep", {"type": "utility", "cost": 0, "ops": [{"op": "firewall", "n": 8}, {"op": "end_turn"}]})
	var c := fight(["t_strike", "t_strike", "t_strike", "t_sleep", "t_sleep"], [foe("f")])
	var bot := Bot.new(c)
	for i in 3:
		bot._best_action()
	eq(c.enemies[0].hp, 50 - 18, "all three attacks were played")


func test_does_not_pay_its_last_integrity() -> void:
	_attack("t_blood", [{"op": "lose_hp", "n": 3, "target": "self"}])
	var c := fight(["t_blood", "t_blood", "t_blood", "t_blood", "t_blood"], [foe("f", {"hp": [500, 500]})])
	c.player.hp = 3
	eq(Bot.new(c)._best_action(), false, "keeps its hand")
	eq(c.player.hp, 3, "integrity")


func test_junk_counts_against_the_card_that_brings_it() -> void:
	card("t_draw", {"type": "utility", "ops": [{"op": "draw", "n": 2}]})
	card("t_mail", {"type": "utility", "ops": [{"op": "draw", "n": 2}, {"op": "add_card", "card": "popup_ad", "n": 1, "to": "discard"}]})
	var c := fight(["t_draw", "t_mail", "t_draw", "t_mail", "t_draw"], [foe("f")])
	var bot := Bot.new(c)
	var clean: CardInst = c.hand.filter(func(i: CardInst) -> bool: return i.def.id == "t_draw")[0]
	var dirty: CardInst = c.hand.filter(func(i: CardInst) -> bool: return i.def.id == "t_mail")[0]
	ok(bot._card_value(dirty, null) < bot._card_value(clean, null), "junk makes a card worse")


func test_detonates_infection_only_for_a_kill_or_a_gain() -> void:
	card("t_bomb", {"type": "exploit", "target": "enemy", "ops": [{"op": "detonate", "id": "infection", "x": 2, "consume": true}]})
	var c := fight(["t_bomb", "t_bomb", "t_bomb", "t_bomb", "t_bomb"], [foe("f")])
	var bot := Bot.new(c)
	var bomb: CardInst = c.hand[0]
	CombatOps.add_status(c, c.enemies[0], "infection", 9, c.player)
	var early := bot._card_value(bomb, c.enemies[0])
	c.enemies[0].hp = 12
	ok(bot._card_value(bomb, c.enemies[0]) > early, "finishing is worth more than burning a large stack early")
