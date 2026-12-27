extends TestCase
## Maps, saving, run effects.


func _run(seed_value := 42) -> RunState:
	Content.ensure()
	Content.characters["test"] = {"id": "test", "hp": 70, "mods": [], "triggers": [], "deck": {}}
	card("t_plain", {"type": "exploit", "ops": [], "up": {"cost": 0}})
	Content.characters.test.deck = {"t_plain": 5}
	return RunState.create("test", seed_value)


func test_map_is_connected_and_follows_the_rules() -> void:
	for s in 60:
		var rng := RandomNumberGenerator.new()
		rng.seed = s
		var map := MapGen.generate(rng)
		eq(map.rows.size(), MapGen.ROWS, "rows")
		var elites := 0
		for row: Array in map.rows:
			ok(not row.is_empty(), "row has nodes")
			for node: Dictionary in row:
				ok(not node.next.is_empty(), "leads somewhere")
				ok(node.type != "", "typed")
				elites += int(node.type == "elite")
				ok(node.type != "elite" or node.row >= MapGen.FIRST_ELITE_ROW, "elite row")
				for id: String in node.next:
					var next := MapGen.node_at(map, id)
					ok(not next.is_empty(), "edge target exists")
					ok(node.type != "elite" or next.type != "elite", "no back to back elites")
		ok(elites >= 2, "enough elites, seed %d has %d" % [s, elites])


func test_same_seed_same_map() -> void:
	eq(JSON.stringify(_run(9).map), JSON.stringify(_run(9).map), "same")
	ok(JSON.stringify(_run(9).map) != JSON.stringify(_run(10).map), "different")


func test_save_round_trip_is_exact() -> void:
	var run := _run(9007199254740993)
	run.deck[1].corrupted = true
	run.deck[2].upgraded = true
	run.scrap = 123
	run.flags["met_operator"] = true
	run.rng("loot")
	var text := JSON.stringify(run.to_dict())
	var parser := JSON.new()
	parser.parse(text)
	var back := RunState.from_dict(Content._tidy(parser.data))
	eq(JSON.stringify(back.to_dict()), text, "identical")
	eq(back.seed_value, 9007199254740993, "64-bit seed")
	eq(back.rng("loot").randi(), run.rng("loot").randi(), "streams continue")


func test_bad_save_is_rejected() -> void:
	eq(RunState.from_dict({"version": 99}), null, "wrong version")
	var data := _run().to_dict()
	data.hardware = ["does_not_exist"]
	eq(RunState.from_dict(data), null, "missing content")


func test_run_ops_choose_then_continue() -> void:
	var run := _run()
	var flow := RunOps.new(run)
	flow.begin([{"op": "remove_card", "mode": "choose", "n": 1}, {"op": "scrap", "n": 10}])
	eq(flow.pending.kind, "choose_card", "asks")
	eq(run.scrap, RunState.START_SCRAP, "waits")
	flow.resolve_cards([run.deck[0].uid])
	eq(run.deck.size(), 4, "removed")
	eq(run.scrap, RunState.START_SCRAP + 10, "continued")
	ok(flow.is_done(), "done")


func test_events_never_kill() -> void:
	var run := _run()
	RunOps.new(run).begin([{"op": "hp", "n": -999}])
	eq(run.hp, 1, "clamped")


func test_streams_are_independent() -> void:
	var a := _run(5)
	var b := _run(5)
	b.rng("shop")
	eq(a.rng("loot").randi(), b.rng("loot").randi(), "loot unaffected by shop")


func test_the_vendor_never_offers_a_disk_twice() -> void:
	for seed_value in 200:
		var run := RunState.create("redline", seed_value)
		var ids: Array = (Rewards.shop_stock(run).disks as Array).map(func(d: Dictionary) -> String: return d.id)
		eq(ids.size(), 3, "three disks")
		ok(ids[0] != ids[1] and ids[1] != ids[2] and ids[0] != ids[2], str(ids))


func test_a_bought_card_counts_as_added() -> void:
	var run := RunState.create("redline", 3)
	run.hardware.append("packing_peanuts")
	run.screen = {"type": "shop", "stock": Rewards.shop_stock(run), "discount": 0.0}
	run.scrap = 500
	var size := run.deck.size()
	ok(ShopDeals.buy_card(run, 0), "bought")
	eq(run.deck.size(), size + 1, "one card more")
	eq(run.scrap, 500 - int(run.screen.stock.cards[0].price) + 9, "and 9 scrap back")
