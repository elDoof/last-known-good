class_name RunFlow
extends RefCounted
## The order things happen in a run: entering nodes, winning fights, changing acts, endings.
## The game screens and the balance bot both drive runs through here.

const ACT1_REGIONS := ["motherboard", "junkyard"]
const ACT2_REGIONS := ["cooling", "blackmarket", "deadinternet"]
const Y2K_CORRUPTED := 8
const REST_HEAL := 0.3
const BOSS_HEAL := 0.7
const FRAGMENTS_NEEDED := 3
const SECRET_REGION := "secret"
const SECRET_HP := 0.6  ## Nobody meets Session 0 with less than this share of their Integrity.
const ENDINGS := {"mainframe_core": "end_shutdown", "the_scheduler": "end_scheduler", "session_zero": "end_restore", "y2k": "end_corrupt"}


## Moves to a node and prepares its screen.
static func enter(run: RunState, id: String) -> void:
	var node := run.travel(id)
	run.history.append({"act": run.act, "region": run.region, "type": node.type, "hp": run.hp})
	match str(node.type):
		"combat", "elite", "boss": start_fight(run, node.type)
		"event":
			var event_id := Rewards.pick_event(run)
			if event_id == "":
				start_fight(run, "combat")
			else:
				run.screen = {"type": "event", "id": event_id, "page": "start"}
				run.count("events_seen")
		"shop": run.screen = {"type": "shop", "stock": Rewards.shop_stock(run)}
		"rest": run.screen = {"type": "rest", "used": false}
		"cache": run.screen = {"type": "cache", "hardware": Rewards.random_hardware(run, run.rng("cache"))}


static func start_fight(run: RunState, tier: String, enemies := [], extra := {}) -> void:
	if enemies.is_empty():
		enemies = _boss_override(run) if tier == "boss" else []
		if enemies.is_empty() and tier == "boss":
			enemies = run.map.get("boss", [])
		if enemies.is_empty():
			enemies = Rewards.encounter(run, tier)
	run.screen = {"type": "fight", "tier": tier, "enemies": enemies, "seed": run.rng("fight").randi()}
	run.screen.merge(extra)


## A heavily corrupted deck wakes something else up in act 3.
static func _boss_override(run: RunState) -> Array:
	if run.act == 3 and run.corrupted_count() >= Y2K_CORRUPTED and Content.enemies.has("y2k"):
		return ["y2k"]
	return []


static func make_combat(run: RunState) -> Combat:
	return Combat.new(run, run.screen.enemies, int(run.screen.seed))


static func fight_won(run: RunState, combat: Combat) -> void:
	var fight: Dictionary = run.screen
	var tier := str(fight.tier)
	run.finish_fight(combat)
	run.count("fights")
	run.note_scrap()
	if run.hp == 1:
		run.flags["one_hp_win"] = true
	if int(combat.stats.get("damage_taken", 0)) == 0:
		run.count("perfect_fights")
		if tier == "boss":
			run.flags["no_damage_boss"] = true
	if tier == "combat":
		run.fights_this_act += 1
	elif tier == "elite":
		run.count("elites")
	elif tier == "boss":
		run.count("bosses")
		run.count("beat_" + str(fight.enemies[0]))
		run.stats["best_act"] = maxi(int(run.stats.get("best_act", 1)), run.act + 1)
	if fight.has("event_reward"):
		run.screen = {"type": "reward", "loot": event_loot(run, fight.event_reward), "resume": fight.get("resume", {})}
	elif ENDINGS.has(fight.enemies[0]) and not (run.endless and fight.enemies[0] != "session_zero"):
		_finish_story(run, str(fight.enemies[0]))
	else:
		run.screen = {"type": "reward", "loot": Rewards.for_fight(run, tier)}


static func event_loot(run: RunState, reward: Dictionary) -> Dictionary:
	var loot := {"scrap": int(reward.get("scrap", 0)), "cards": Rewards.card_offer(run, "elite") if reward.get("card", false) else [],
		"disk": "", "hardware": [], "fragment": false, "tier": "event"}
	if reward.has("hardware"):
		var want: Variant = reward.hardware
		var id := str(want) if want is String and Content.hardware_defs.has(want) else ""
		if id == "":
			id = Rewards.random_hardware(run, run.rng("event_hw"), str(want) if want in ["common", "uncommon", "rare"] else "")
		loot.hardware = [id] if id != "" else []
	return loot


## Remembers an act that was finished without picking up hardware, then starts counting afresh.
static func _close_act(run: RunState) -> void:
	if not run.flags.has("_act_hardware"):
		run.flags["no_hardware_act"] = true
	run.flags.erase("_act_hardware")


static func _finish_story(run: RunState, boss: String) -> void:
	_close_act(run)
	if boss in ["mainframe_core", "the_scheduler"] and run.fragments >= FRAGMENTS_NEEDED:
		run.screen = {"type": "route", "options": [SECRET_REGION]}
		return
	run.screen = {"type": "ending", "id": ENDINGS[boss]}


## Leaves the current node's screen. After a boss this opens the next act.
static func leave(run: RunState) -> void:
	if not run.at_boss():
		run.screen = {"type": "map"}
		return
	if run.act == 1:
		var options := ACT2_REGIONS.duplicate()
		options.remove_at(run.rng("route").randi() % options.size())
		run.screen = {"type": "route", "options": options}
	elif run.act == 2:
		run.screen = {"type": "route", "options": ["mainframe"]}
	else:
		run.loop += 1
		run.stats["endless_loops"] = run.loop
		run.screen = {"type": "route", "options": ACT1_REGIONS.duplicate()}


static func take_route(run: RunState, region: String) -> void:
	if region == SECRET_REGION:
		_enter_secret(run)
		return
	_close_act(run)
	var next_act := run.act % 3 + 1
	run.change_hp(route_repair(run, region))
	run.enter_act(next_act, region)
	run.stats["best_act"] = maxi(int(run.stats.get("best_act", 1)), next_act)


## Act 4 has no map: behind the door there is only Session 0.
static func _enter_secret(run: RunState) -> void:
	run.hp += route_repair(run, SECRET_REGION)
	run.act = 4
	run.region = SECRET_REGION
	start_fight(run, "boss", ["session_zero"], {"secret": true})


## Integrity repaired on the way to `region`, before parts that change repairs.
static func route_repair(run: RunState, region: String) -> int:
	if region == SECRET_REGION:
		return maxi(0, ceili(run.max_hp * SECRET_HP) - run.hp)
	return ceili((run.max_hp - run.hp) * BOSS_HEAL)


static func rest_amount(run: RunState) -> int:
	return maxi(0, floori(run.max_hp * (REST_HEAL + run.mod("rest_heal"))))


static func score(run: RunState, won: bool) -> int:
	var total := run.history.size() * 5 + int(run.stats.get("elites", 0)) * 25 + int(run.stats.get("bosses", 0)) * 60
	total += int(run.stats.get("perfect_fights", 0)) * 10 + run.scrap / 10 + run.corrupted_count() * 3
	total += (150 if won else 0) + run.fragments * 20 + run.loop * 200
	return int(total * (1.0 + 0.1 * run.level))
