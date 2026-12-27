class_name RunBot
extends RefCounted
## Plays whole runs headlessly through RunFlow, for balance data and as an end-to-end test of the rules.

const MAX_STEPS := 400
const DECK_LIMIT := 24

var run: RunState
var won := false
var log_fights: Array = []
var _rng := RandomNumberGenerator.new()


func _init(run_state: RunState) -> void:
	run = run_state
	_rng.seed = run_state.seed_value + 1


func play() -> Dictionary:
	var steps := 0
	while steps < MAX_STEPS and not _step():
		steps += 1
	return {"char": run.character, "seed": run.seed_value, "won": won, "act": run.act, "region": run.region, "floor": run.history.size(),
		"killer": run.killer, "deck": run.deck.size(), "hw": run.hardware.size(), "scrap": run.scrap, "steps": steps, "fights": log_fights,
		"stats": run.stats, "ending": run.screen.get("id", "")}


## Handles the current screen. Returns true when the run is over.
func _step() -> bool:
	match str(run.screen.type):
		"map": RunFlow.enter(run, _pick_node())
		"fight": return not _fight()
		"reward": _reward()
		"event": _event()
		"shop": _shop()
		"rest": _rest()
		"cache":
			_flow(func(f: RunOps) -> void: f.gain_hardware(run.screen.hardware))
			RunFlow.leave(run)
		"route":
			var options: Array = run.screen.options
			RunFlow.take_route(run, options[_rng.randi() % options.size()])
		"ending":
			won = true
			return true
	return false


func _pick_node() -> String:
	var health := float(run.hp) / run.max_hp
	var best := ""
	var best_worth := -INF
	for id: String in run.reachable():
		if id == MapGen.BOSS_ID:
			return id
		var worth: float = {"combat": 3.0, "elite": 5.0 if health > 0.65 else -4.0, "event": 3.2, "rest": 4.0 if health < 0.6 else 2.5,
			"shop": 4.5 if run.scrap > 150 else 1.0, "cache": 6.0}[MapGen.node_at(run.map, id).type]
		worth += _rng.randf()
		if worth > best_worth:
			best_worth = worth
			best = id
	return best


func _fight() -> bool:
	var fight: Dictionary = run.screen
	var before := run.hp
	var c := RunFlow.make_combat(run)
	var victory := Bot.new(c).play()
	log_fights.append({"act": run.act, "region": run.region, "tier": fight.tier, "foes": fight.enemies, "won": victory, "turns": c.turn,
		"lost": before - maxi(0, c.player.hp), "overflow": int(c.stats.get("stack_overflow", 0))})
	if not victory:
		run.killer = "timeout:" + str(fight.enemies[0]) if c.phase != "lost" else str(fight.enemies[0])
		return false
	RunFlow.fight_won(run, c)
	return true


func _flow(start: Callable) -> void:
	var flow := RunOps.new(run)
	start.call(flow)
	flow.begin([])  # Runs what a pickup queued.
	for guard in 50:
		if flow.is_done():
			return
		match str(flow.pending.get("kind", "")):
			"choose_card": flow.resolve_cards(_worst(flow.pending.uids, flow.pending.op.op).slice(0, int(flow.pending.n)))
			"card_reward": flow.resolve_reward(_best_offer(flow.pending.cards))
			"fight":
				RunFlow.start_fight(run, "event", flow.pending.enemies, {"event_reward": flow.pending.reward})
				return


func _worst(uids: Array, action: String) -> Array:
	var out := uids.duplicate()
	var want_best := action in ["upgrade_card", "duplicate_card", "cleanse_card"]
	out.sort_custom(func(a: int, b: int) -> bool:
		var va := Bot.rate(run.card_by_uid(a).def)
		var vb := Bot.rate(run.card_by_uid(b).def)
		return va > vb if want_best else va < vb)
	return out


func _best_offer(offers: Array) -> int:
	if offers.is_empty() or run.deck.size() > DECK_LIMIT:
		return -1
	var best := 0
	for i in offers.size():
		if Bot.rate(Content.card(offers[i].id)) > Bot.rate(Content.card(offers[best].id)):
			best = i
	return best


func _reward() -> void:
	var loot: Dictionary = run.screen.loot
	run.change_scrap(int(loot.scrap))
	if loot.disk != "":
		run.gain_disk(loot.disk)
	_flow(func(f: RunOps) -> void:
		if not (loot.hardware as Array).is_empty():
			f.gain_hardware(loot.hardware[0])
		var pick := _best_offer(loot.cards)
		if pick >= 0:
			f.gain_card(loot.cards[pick].id, loot.cards[pick].up, loot.cards[pick].cor)
		f.fire("fight_won"))
	RunFlow.leave(run)


func _event() -> void:
	var def := Content.event(run.screen.id)
	var page := "start"
	for guard in 12:
		var options: Array = def.pages[page].choices.filter(func(o: Dictionary) -> bool: return run.meets(o.get("req", {})))
		if options.is_empty():
			break
		var choice: Dictionary = options[_rng.randi() % options.size()]
		var branch := choice
		if choice.has("random"):
			branch = Rewards.weighted(choice.random, run.rng("event_roll"))
			_flow(func(f: RunOps) -> void: f.begin(choice.get("ops", [])))
		_flow(func(f: RunOps) -> void: f.begin(branch.get("ops", [])))
		if run.screen.type == "fight":
			return
		page = str(branch.get("goto", "end"))
		if page == "end":
			break
	RunFlow.leave(run)


func _shop() -> void:
	_flow(func(f: RunOps) -> void: f.fire("shop"))
	var stock: Dictionary = run.screen.stock
	var price := Rewards.removal_price(run)
	if run.scrap >= price and run.deck.size() > 6:
		run.change_scrap(-price)
		run.removals += 1
		_flow(func(f: RunOps) -> void: f.begin([{"op": "remove_card", "n": 1}]))
	for item: Dictionary in stock.hardware:
		if run.scrap >= int(item.price):
			run.change_scrap(-int(item.price))
			_flow(func(f: RunOps) -> void: f.gain_hardware(item.id))
	for item: Dictionary in stock.cards:
		if run.scrap >= int(item.price) and Bot.rate(Content.card(item.id)) > 4.0 and run.deck.size() <= DECK_LIMIT:
			run.change_scrap(-int(item.price))
			_flow(func(f: RunOps) -> void: f.gain_card(item.id, item.up, item.cor))
	RunFlow.leave(run)


func _rest() -> void:
	_flow(func(f: RunOps) -> void: f.fire("rest"))
	if float(run.hp) / run.max_hp < 0.6:
		run.change_hp(RunFlow.rest_amount(run))
	else:
		_flow(func(f: RunOps) -> void: f.begin([{"op": "upgrade_card", "n": 1}]))
	RunFlow.leave(run)
