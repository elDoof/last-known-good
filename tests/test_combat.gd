extends TestCase
## Rules of a fight. Every test builds its own cards and enemies.


func _strikes(n := 10) -> Array:
	card("t_strike", {"type": "exploit", "target": "enemy", "ops": [{"op": "damage", "n": 6}]})
	var deck := []
	deck.resize(n)
	deck.fill("t_strike")
	return deck


func test_opening_turn_draws_five_with_three_cpu() -> void:
	var c := fight(_strikes(), [foe("f")])
	eq(c.hand.size(), 5, "hand")
	eq(c.cpu, 3, "cpu")
	eq(c.phase, "player", "phase")


func test_playing_a_card_spends_cpu_and_deals_damage() -> void:
	var c := fight(_strikes(), [foe("f")])
	ok(play(c, "t_strike"), "played")
	eq(c.enemies[0].hp, 44, "hp")
	eq(c.cpu, 2, "cpu")
	eq(c.discard_pile.size(), 1, "discard")


func test_cannot_play_without_cpu() -> void:
	var c := fight(_strikes(), [foe("f")])
	for i in 3:
		play(c, "t_strike")
	eq(c.can_play(c.hand[0].uid), "Not enough CPU.", "reason")


func test_firewall_absorbs_then_clears() -> void:
	card("t_block", {"type": "utility", "ops": [{"op": "firewall", "n": 8}]})
	var c := fight(["t_block", "t_block", "t_block", "t_block", "t_block"], [foe("f")])
	play(c, "t_block")
	c.end_turn()
	eq(c.player.hp, 70, "no damage through 8 firewall")
	eq(c.player.firewall, 0, "cleared next turn")


func test_voltage_exposed_throttled_backdoor_math() -> void:
	var c := fight(_strikes(), [foe("f")])
	CombatOps.add_status(c, c.player, "voltage", 2, c.player)
	CombatOps.add_status(c, c.enemies[0], "exposed", 1, c.player)
	CombatOps.add_status(c, c.enemies[0], "backdoor", 3, c.player)
	play(c, "t_strike")
	eq(c.enemies[0].hp, 50 - 15, "(6+2)*1.5+3")
	CombatOps.add_status(c, c.player, "throttled", 1, c.player)
	play(c, "t_strike")
	eq(c.enemies[0].hp, 35 - 12, "(6+2)*0.75*1.5+3")


func test_overheat_hits_for_heat_and_costs_cpu() -> void:
	card("t_hot", {"type": "utility", "cost": 0, "ops": [{"op": "heat", "n": 12}]})
	var c := fight(["t_hot", "t_hot", "t_hot", "t_hot", "t_hot"], [foe("f", {"moves": {"nap": {"name": "Nap", "ops": []}}, "ai": {"type": "cycle", "order": ["nap"]}})])
	play(c, "t_hot")
	c.end_turn()
	eq(c.player.hp, 58, "took 12")
	eq(c.heat, 0, "reset")
	eq(c.cpu, 2, "one less cpu")


func test_overclock_escalates_and_is_once_per_turn() -> void:
	var c := fight(_strikes(20), [foe("f")])
	ok(c.overclock(), "first")
	eq(c.cpu, 5, "cpu")
	eq(c.heat, 4, "heat")
	eq(c.hand.size(), 6, "drew one")
	ok(not c.overclock(), "second refused")
	eq(c.overclock_heat(), 6, "next costs more")


func test_infection_ticks_and_ignores_firewall() -> void:
	var c := fight(_strikes(), [foe("f")])
	CombatOps.add_status(c, c.enemies[0], "infection", 5, c.player)
	c.enemies[0].firewall = 99
	c.end_turn()
	eq(c.enemies[0].hp, 45, "hp")
	eq(c.enemies[0].status("infection"), 4, "stacks")


func test_lag_skips_the_action() -> void:
	var c := fight(_strikes(), [foe("f")])
	CombatOps.add_status(c, c.enemies[0], "lag", 5, c.player)
	c.end_turn()
	eq(c.player.hp, 70, "no attack")
	eq(c.enemies[0].status("lag"), 0, "reset")


func test_phase_negates_one_hit() -> void:
	var c := fight(_strikes(), [foe("f")])
	CombatOps.add_status(c, c.player, "phase", 1, c.player)
	c.end_turn()
	eq(c.player.hp, 70, "dodged")
	c.end_turn()
	eq(c.player.hp, 65, "then hit")


func test_stealth_doubles_one_exploit() -> void:
	var c := fight(_strikes(), [foe("f")])
	CombatOps.add_status(c, c.player, "stealth", 1, c.player)
	play(c, "t_strike")
	eq(c.enemies[0].hp, 38, "double")
	play(c, "t_strike")
	eq(c.enemies[0].hp, 32, "single")


func test_spoofed_attack_hits_own_side() -> void:
	var c := fight(_strikes(), [foe("f"), foe("g", {"hp": [40, 40]})])
	CombatOps.add_status(c, c.enemies[0], "spoofed", 1, c.player)
	c.end_turn()
	eq(c.enemies[1].hp, 35, "ally hit")
	eq(c.player.hp, 65, "only one attack landed on player")


func test_process_occupies_ram_and_can_be_ended() -> void:
	card("t_proc", {"type": "process", "size": 2, "cost": 0, "triggers": [{"on": "turn_start", "ops": [{"op": "firewall", "n": 4}]}],
		"on_end": [{"op": "draw", "n": 1}]})
	var c := fight(["t_proc", "t_proc", "t_proc", "t_proc", "t_proc", "t_proc"], [foe("f")])
	play(c, "t_proc")
	eq(c.ram_used(), 2, "ram")
	eq(c.can_play(c.hand[0].uid), "Not enough RAM. End a task to free some.", "blocked")
	c.end_turn()
	eq(c.player.firewall, 4, "fired")
	var hand := c.hand.size()
	ok(c.end_task(c.tasks[0].uid), "ended")
	eq(c.ram_used(), 0, "freed")
	eq(c.hand.size(), hand + 1, "on_end drew")


func test_peripheral_runs_out_of_charges() -> void:
	card("t_gun", {"type": "peripheral", "size": 1, "cost": 0, "charges": 2, "triggers": [{"on": "turn_end", "ops": [{"op": "damage", "n": 3, "target": "random"}]}]})
	var c := fight(["t_gun"], [foe("f")])
	play(c, "t_gun")
	c.end_turn()
	eq(c.tasks.size(), 1, "still running")
	c.end_turn()
	eq(c.tasks.size(), 0, "ejected")
	eq(c.enemies[0].hp, 44, "fired twice")


func test_storage_persists_and_loads_free() -> void:
	var c := fight(_strikes(), [foe("f")])
	var uid := c.hand[0].uid
	ok(c.save_card(uid), "saved")
	ok(not c.save_card(c.hand[0].uid), "slot full")
	c.end_turn()
	eq(c.storage.size(), 1, "still there")
	ok(c.load_card(uid), "loaded")
	eq(c.cpu, 3, "free")
	ok(not c.save_card(uid), "a loaded card cannot be saved again this turn")
	var other := c.hand[0].uid
	c.save_card(other)
	c.run.finish_fight(c)
	eq(c.run.storage, [other], "kept for the next fight")


func test_fork_plays_twice() -> void:
	var c := fight(_strikes(), [foe("f")])
	CombatOps.add_status(c, c.player, "fork", 1, c.player)
	play(c, "t_strike")
	eq(c.enemies[0].hp, 38, "twice")


func test_corrupted_card_is_cheaper_and_stronger() -> void:
	var c := fight(_strikes(), [foe("f", {"hp": [500, 500]})])
	c.hand[0].corrupted = true
	eq(c.cost_of(c.hand[0]), 0, "cost")
	eq(c.preview(c.hand[0].uid, 1).damage, 9, "6 * 1.5")
	c.play_card(c.hand[0].uid, 1)
	eq(int(c.stats.get("glitches", 0)), 1, "glitched")


func test_choice_pauses_and_resumes() -> void:
	card("t_pick", {"type": "utility", "cost": 0, "ops": [{"op": "discard", "n": 1, "mode": "choose"}, {"op": "draw", "n": 1}]})
	var c := fight(["t_pick", "t_pick", "t_pick", "t_pick", "t_pick", "t_pick"], [foe("f")])
	play(c, "t_pick")
	eq(c.phase, "choice", "waiting")
	eq(c.hand.size(), 4, "not drawn yet")
	ok(c.resolve_choice([c.choice.uids[0]]), "resolved")
	eq(c.phase, "player", "resumed")
	eq(c.hand.size(), 4, "3 left + 1 drawn")


func test_reactions_resolve_after_card_before_discard() -> void:
	gear("g_echo", {"triggers": [{"on": "card_played", "type": "exploit", "every": 2, "ops": [{"op": "firewall", "n": 5}]}]})
	var c := fight(_strikes(), [foe("f")], ["g_echo"])
	play(c, "t_strike")
	eq(c.player.firewall, 0, "not yet")
	play(c, "t_strike")
	eq(c.player.firewall, 5, "every second")


func test_infinite_loop_overflows_into_a_win() -> void:
	gear("g_loop", {"triggers": [{"on": "firewall_gained", "ops": [{"op": "firewall", "n": 1}]}]})
	card("t_spark", {"type": "utility", "cost": 0, "ops": [{"op": "firewall", "n": 1}]})
	var c := fight(["t_spark"], [foe("f")], ["g_loop"])
	play(c, "t_spark")
	eq(c.phase, "won", "crashed the encounter")
	eq(int(c.stats.stack_overflow), 1, "recorded")


func test_boss_phase_changes_ai() -> void:
	var c := fight(_strikes(), [foe("b", {"tier": "boss", "hp": [20, 20],
		"moves": {"hit": {"name": "Hit", "ops": [{"op": "damage", "n": 5}]}, "big": {"name": "Big", "ops": [{"op": "damage", "n": 30}]}},
		"phases": [{"below": 0.75, "ops": [{"op": "firewall", "n": 10}], "ai": {"type": "cycle", "order": ["big"]}}]})])
	play(c, "t_strike")
	eq(c.enemies[0].move_id, "big", "new move")
	eq(c.enemies[0].firewall, 10, "phase op ran")
	eq(c.intent_of(c.enemies[0])[0].n, 30, "telegraphed")


func test_wind_up_forces_next_move() -> void:
	var c := fight(_strikes(), [foe("w", {"moves": {"charge": {"name": "Charge", "ops": [], "wind_up": true, "next": "blast"},
		"blast": {"name": "Blast", "ops": [{"op": "damage", "n": 20}]}}, "ai": {"type": "cycle", "order": ["charge"]}})])
	eq(c.intent_of(c.enemies[0])[0].kind, "charge", "intent")
	c.end_turn()
	eq(c.enemies[0].move_id, "blast", "forced")


func test_summon_does_not_act_on_arrival() -> void:
	foe("kid", {"tier": "minion", "hp": [5, 5]})
	var c := fight(_strikes(), [foe("mum", {"moves": {"call": {"name": "Call", "ops": [{"op": "summon", "enemy": "kid", "n": 1}]}}, "ai": {"type": "cycle", "order": ["call"]}})])
	c.end_turn()
	eq(c.living().size(), 2, "arrived")
	eq(c.player.hp, 70, "waited")


func test_win_and_lose() -> void:
	var c := fight(_strikes(), [foe("tiny", {"hp": [6, 6]})])
	play(c, "t_strike")
	eq(c.phase, "won", "won")
	var d := fight(_strikes(), [foe("huge", {"moves": {"hit": {"name": "Hit", "ops": [{"op": "damage", "n": 200}]}}})])
	d.end_turn()
	eq(d.phase, "lost", "lost")


func test_same_seed_same_fight() -> void:
	var logs := []
	for i in 2:
		var c := fight(_strikes(12), [foe("f"), foe("g")])
		for t in 3:
			play(c, "t_strike", 1)
			c.end_turn()
		logs.append(JSON.stringify(c.take_events()))
	eq(logs[0], logs[1], "event logs")


func test_reading_intents_does_not_change_the_future() -> void:
	var foe_id := foe("dice", {"moves": {"maybe": {"name": "Maybe", "ops": [{"op": "if", "cond": {"chance": 0.5}, "then": [{"op": "damage", "n": 9}]}]}}, "ai": {"type": "cycle", "order": ["maybe"]}})
	var c := fight(_strikes(), [foe_id])
	var before := c.rng.state
	c.intent_of(c.enemies[0])
	eq(c.rng.state, before, "rng untouched")


func test_extra_turn_skips_enemies() -> void:
	card("t_again", {"type": "utility", "cost": 0, "ops": [{"op": "extra_turn"}]})
	var c := fight(["t_again"], [foe("f")])
	play(c, "t_again")
	c.end_turn()
	eq(c.player.hp, 70, "no enemy turn")
	eq(c.turn, 2, "new turn")


func test_debuff_from_enemy_survives_its_first_round() -> void:
	var c := fight(_strikes(), [foe("hex", {"moves": {"hex": {"name": "Hex", "ops": [{"op": "status", "id": "exposed", "n": 1}]}}, "ai": {"type": "cycle", "order": ["hex"]}})])
	c.end_turn()
	eq(c.player.status("exposed"), 1, "active on your turn")


func test_mutation_ends_with_the_turn() -> void:
	var c := fight(_strikes(), [foe("f")])
	var inst := c.hand[0]
	CardOps.mutate(c, inst)
	ok(inst.mutated_cost >= 0, "mutated")
	c.end_turn()
	eq(inst.mutated_cost, -1, "restored")


func test_free_copies_cannot_copy_their_own_kind() -> void:
	card("t_copier", {"type": "utility", "cost": 0, "ops": [{"op": "copy", "what": "choose", "n": 3, "to": "hand", "free": true}]})
	card("t_mirror", {"type": "utility", "cost": 0, "ops": [{"op": "copy", "what": "last_played", "n": 1, "to": "hand", "free": true}]})
	var c := fight(["t_copier", "t_copier", "t_copier", "t_mirror", "t_mirror"], [foe("f")])
	play(c, "t_copier")
	ok(c.phase != "choice" or not c.choice.uids.any(func(uid: int) -> bool: return c.find(c.hand, uid).def.id == "t_copier"), "not offered")
	c = fight(["t_mirror", "t_mirror", "t_mirror", "t_mirror", "t_mirror"], [foe("f")])
	play(c, "t_mirror")
	play(c, "t_mirror")
	eq(c.hand.size(), 3, "a mirror does not reflect a mirror")


func test_scaling_text_shows_the_live_total_and_the_limit() -> void:
	card("t_curve", {"type": "utility", "ops": [{"op": "firewall", "n": {"base": 2, "x": 1, "per": "heat", "max": 12}}]})
	var c := fight(["t_curve", "t_curve", "t_curve", "t_curve", "t_curve"], [foe("f")])
	c.heat = 3
	ok("(now 5, up to 12)" in CardText.describe(c.hand[0], c), "in a fight: " + CardText.describe(c.hand[0], c))
	ok("(up to 12)" in CardText.describe(c.hand[0]), "elsewhere: " + CardText.describe(c.hand[0]))


func test_text_shows_what_depends_on_a_condition() -> void:
	var both := [{"op": "cpu", "n": 1}, {"op": "draw", "n": 1}]
	card("t_if", {"type": "utility", "ops": [{"op": "if", "cond": {"per": "last_count", "gte": 1}, "then": both}]})
	eq(CardText.describe(CardInst.create(Content.card("t_if"), 1)), "If you do, gain 1 CPU and draw 1.", "condition")
	card("t_when", {"type": "process", "triggers": [{"on": "turn_start", "ops": both}]})
	eq(CardText.describe(CardInst.create(Content.card("t_when"), 1)), "At the start of your turn, gain 1 CPU and draw 1.", "trigger")


func test_every_blow_is_announced_before_it_lands() -> void:
	card("t_triple", {"type": "exploit", "target": "enemy", "ops": [{"op": "damage", "n": 2, "times": 3}]})
	var c := fight(["t_triple", "t_triple", "t_triple", "t_triple", "t_triple"], [foe("f")])
	c.take_events()
	play(c, "t_triple")
	var blows := c.take_events().filter(func(e: Dictionary) -> bool: return e.t in ["attack", "damage"])
	eq(blows.map(func(e: Dictionary) -> String: return e.t), ["attack", "damage", "attack", "damage", "attack", "damage"], "order")
	eq(blows.filter(func(e: Dictionary) -> bool: return e.t == "attack").map(func(e: Dictionary) -> bool: return e.again), [false, true, true], "follow-ups")
	c.end_turn()
	ok(c.take_events().any(func(e: Dictionary) -> bool: return e.t == "attack" and int(e.src) != 0), "enemies announce theirs too")


func test_text_speaks_of_repairs_everywhere() -> void:
	eq(CardText.run_ops_text([{"op": "hp", "n": 5}]), "Repair 5 Integrity.", "between fights")
	for def: HardwareDef in Content.hardware_defs.values():
		ok(not CardText.describe_hardware(def).to_lower().contains("heal"), "%s says repair" % def.name)
	for def: DiskDef in Content.disks.values():
		ok(not CardText.describe_disk(def).to_lower().contains("heal"), "%s says repair" % def.name)


func test_whoever_breaks_down_does_not_finish_the_move() -> void:
	foe("f_flurry", {"hp": [10, 10], "moves": {"hit": {"name": "Flurry", "ops": [
		{"op": "damage", "n": 3, "times": 5}, {"op": "status", "id": "exposed", "n": 2, "target": "enemy"}, {"op": "steal_scrap", "n": 5}]}}})
	var c := fight(["t_strike"], ["f_flurry", foe("f")])
	c.run.scrap = 50
	c.player.statuses["retaliate"] = 6
	c.end_turn()
	ok(not c.enemies[0].alive, "breaks on the second blow")
	eq(c.player.max_hp - c.player.hp, 3 + 3 + 5, "two blows, and one from the other enemy")
	eq(c.player.status("exposed"), 0, "the rest of the move is gone")
	eq(c.run.scrap, 50, "and nothing is stolen")


func test_a_boss_that_is_gone_does_not_call_for_help() -> void:
	card("t_triple", {"type": "exploit", "cost": 0, "target": "enemy", "ops": [{"op": "damage", "n": 20, "times": 3}]})
	foe("f_help")
	foe("f_boss", {"hp": [40, 40], "phases": [{"below": 0.6, "ops": [{"op": "summon", "enemy": "f_help", "n": 2}]}]})
	var c := fight(["t_triple"], ["f_boss"])
	play(c, "t_triple")
	eq(c.phase, "won", "the fight is over")
	eq(c.enemies.size(), 1, "nobody came")


func test_what_a_death_sets_off_still_happens() -> void:
	foe("f_bomb", {"hp": [5, 5], "triggers": [{"on": "death", "ops": [{"op": "hurt", "n": 4, "target": "enemy"}, {"op": "damage", "n": 2, "times": 2}]}]})
	card("t_nine", {"type": "exploit", "cost": 0, "target": "enemy", "ops": [{"op": "damage", "n": 9}]})
	var c := fight(["t_nine"], ["f_bomb", foe("f")])
	play(c, "t_nine")
	eq(c.player.max_hp - c.player.hp, 8, "4 and twice 2")


func test_copies_share_one_extra_turn() -> void:
	card("t_again", {"type": "utility", "cost": 0, "target": "none", "keywords": ["delete"], "ops": [{"op": "extra_turn"}]})
	var c := fight(["t_again", "t_again"], [foe("f")])
	for expected: int in [2, 3]:
		play(c, "t_again")
		c.end_turn()
		eq(c.player.hp, c.player.max_hp, "each card from the deck gives its turn")
		eq(c.turn, expected, "turn")
	for i in 2:
		c.hand.append(c.copy_card(c.deleted_pile[0]))
		c.play_card(c.hand.back().uid)
		c.end_turn()
	eq(c.player.max_hp - c.player.hp, 5, "of two copies only one gives a turn")


func test_two_disks_give_two_turns() -> void:
	var c := fight(["t_strike"], [foe("f")])
	c.run.disks.assign(["disk_daylight_patch", "disk_daylight_patch"])
	for i in 2:
		c.use_disk(0)
		c.end_turn()
	eq(c.player.hp, c.player.max_hp, "the enemy never got to act")


func test_text_names_whole_piles() -> void:
	var words := func(op: Dictionary) -> String:
		card("t_pile", {"type": "utility", "ops": [op]})
		return CardText.describe(CardInst.create(Content.card("t_pile"), 1))
	eq(words.call({"op": "delete", "n": 99, "mode": "all", "from": "hand"}), "[b]Delete[/b] your hand.", "hand")
	eq(words.call({"op": "delete", "n": 99, "mode": "all", "from": "draw"}), "[b]Delete[/b] your draw pile.", "draw pile")
	eq(words.call({"op": "discard", "n": 99, "mode": "all"}), "Discard your hand.", "discard")
	eq(words.call({"op": "delete", "n": 99, "mode": "all", "from": "discard", "filter": {"char": "junk"}}),
		"[b]Delete[/b] all Junk cards from your discard pile.", "a part of a pile")


func test_text_counts_repeated_gains() -> void:
	eq(CardText.run_ops_text([{"op": "disk"}, {"op": "disk"}]), "Gain 2 random disks.", "two disks")
	eq(CardText.run_ops_text([{"op": "disk"}, {"op": "scrap", "n": 5}]), "Gain a random disk. Gain 5 scrap.", "one of each")
	eq(CardText.run_ops_text([{"op": "hardware"}, {"op": "hardware"}, {"op": "hardware"}]), "Gain 3 random pieces of hardware.", "hardware")
