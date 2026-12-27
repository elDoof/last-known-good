class_name Rewards
extends RefCounted
## Encounter picks, loot, vendor stock and event picks. Everything draws from named run streams.

const CARD_ODDS := {"combat": [62, 32, 6], "elite": [45, 40, 15], "boss": [0, 0, 100], "shop": [50, 38, 12]}
const HARDWARE_ODDS := [54, 32, 14]
const SCRAP := {"combat": [14, 22], "elite": [30, 40], "boss": [70, 85]}
const DISK_CHANCE := 0.38
const ANOMALY_CHANCE := 0.05
const CORRUPT_CHANCE := 0.06
const CORRUPT_CHANCE_DEAD := 0.16
const UPGRADE_CHANCE := {1: 0.0, 2: 0.2, 3: 0.35}
const EASY_FIGHTS := 3
const PRICE := {"common": 50, "uncommon": 75, "rare": 145, "special": 90}
const HARDWARE_PRICE := {"common": 145, "uncommon": 200, "rare": 270, "shop": 160}
const DISK_PRICE := {"common": 45, "uncommon": 65, "rare": 90}
const REMOVE_PRICE := 75
const REMOVE_STEP := 25


# --- Encounters -------------------------------------------------------------------------------------

static func encounter(run: RunState, node_type: String) -> Array:
	var pool := node_type
	if node_type == "combat":
		pool = "easy" if run.fights_this_act < EASY_FIGHTS else "hard"
	var recent: Array = run.flags.get("_recent_fights", [])
	var options := Content.encounters.filter(func(e: Dictionary) -> bool:
		return e.region == run.region and e.pool == pool and not (e.id in recent))
	if options.is_empty():
		options = Content.encounters.filter(func(e: Dictionary) -> bool: return e.region == run.region and e.pool == pool)
	if options.is_empty():
		push_error("No %s encounters in %s" % [pool, run.region])
		return []
	var picked: Dictionary = weighted(options, run.rng("encounter"))
	run.flags["_recent_fights"] = (recent + [picked.id]).slice(-4)
	return picked.enemies


## The act's boss is settled when the map is drawn, so the map can name it.
static func boss_encounter(run: RunState) -> Array:
	var options := Content.encounters.filter(func(e: Dictionary) -> bool: return e.region == run.region and e.pool == "boss")
	return [] if options.is_empty() else weighted(options, run.rng("boss")).enemies


static func weighted(options: Array, rng: RandomNumberGenerator) -> Dictionary:
	var total := 0.0
	for entry: Dictionary in options:
		total += float(entry.get("weight", entry.get("w", 1.0)))
	var r := rng.randf() * total
	for entry: Dictionary in options:
		r -= float(entry.get("weight", entry.get("w", 1.0)))
		if r <= 0.0:
			return entry
	return options.back()


# --- Loot -------------------------------------------------------------------------------------------

static func for_fight(run: RunState, tier: String) -> Dictionary:
	var rng := run.rng("loot")
	var span: Array = SCRAP[tier]
	var scrap := roundi(rng.randi_range(span[0], span[1]) * (1.0 + run.mod("scrap_pct")))
	var out := {"scrap": scrap, "cards": card_offer(run, tier), "disk": "", "hardware": [], "fragment": false, "tier": tier}
	if rng.randf() < DISK_CHANCE:
		out.disk = random_disk(run, rng)
	if tier == "elite":
		out.hardware = [random_hardware(run, rng)]
		out.fragment = not (run.act in run.fragment_acts) and run.act <= 3
	elif tier == "boss":
		out.hardware = boss_hardware(run, rng)
	return out


static func card_offer(run: RunState, tier: String, count := -1) -> Array:
	var rng := run.rng("cards")
	var n := count if count > 0 else maxi(1, 3 + int(run.mod("card_choices")))
	var out := []
	var taken := []
	for i in n:
		var rarity := _roll_rarity(run, tier, rng)
		var def := _pick_card(run, rarity, taken, rng)
		if tier != "boss" and rng.randf() < ANOMALY_CHANCE:
			def = _pick_anomaly(taken, rng)
		if def == null:
			continue
		taken.append(def.id)
		var corrupt_odds := CORRUPT_CHANCE_DEAD if run.region == "deadinternet" else CORRUPT_CHANCE
		var upgraded: bool = rng.randf() < float(UPGRADE_CHANCE.get(mini(run.act, 3), 0.0)) and def.rarity != "rare"
		out.append({"id": def.id, "up": upgraded, "cor": rng.randf() < corrupt_odds})
	return out


## Rare odds creep up with every offer that has none, so droughts end.
static func _roll_rarity(run: RunState, tier: String, rng: RandomNumberGenerator) -> String:
	var odds: Array = CARD_ODDS[tier]
	var r := rng.randf() * 100.0
	var rare: float = odds[2] + run.rare_pity * 0.7
	if r < rare:
		run.rare_pity = 0
		return "rare"
	run.rare_pity += 1
	return "uncommon" if r < rare + odds[1] else "common"


static func _pick_card(run: RunState, rarity: String, taken: Array, rng: RandomNumberGenerator, type := "") -> CardDef:
	var pool := Content.card_pool(run.character, rarity, type).filter(func(d: CardDef) -> bool:
		return not (d.id in taken) and not (d.id in run.locked))
	if pool.is_empty():
		pool = Content.card_pool(run.character).filter(func(d: CardDef) -> bool: return not (d.id in taken))
	# Own cards are twice as likely as shared ones, so a character always feels like itself.
	var doubled := pool + pool.filter(func(d: CardDef) -> bool: return d.char == run.character)
	return null if doubled.is_empty() else doubled[rng.randi() % doubled.size()]


static func _pick_anomaly(taken: Array, rng: RandomNumberGenerator) -> CardDef:
	var pool := Content.cards.values().filter(func(d: CardDef) -> bool: return d.char == "anomaly" and not (d.id in taken))
	return null if pool.is_empty() else pool[rng.randi() % pool.size()]


static func random_hardware(run: RunState, rng: RandomNumberGenerator, rarity := "", taken := []) -> String:
	if rarity == "":
		var r := rng.randf() * 100.0
		rarity = "common" if r < HARDWARE_ODDS[0] else ("uncommon" if r < HARDWARE_ODDS[0] + HARDWARE_ODDS[1] else "rare")
	for tier: String in [rarity, "uncommon", "common", "rare"]:
		var pool := _hardware_pool(run, tier, taken)
		if not pool.is_empty():
			return pool[rng.randi() % pool.size()]
	return ""


static func _hardware_pool(run: RunState, rarity: String, taken: Array) -> Array:
	return Content.hardware_defs.values().filter(func(d: HardwareDef) -> bool:
		return d.rarity == rarity and not (d.id in run.hardware) and not (d.id in taken) and not (d.id in run.locked) \
			and (d.char == "" or d.char == run.character)).map(func(d: HardwareDef) -> String: return d.id)


static func boss_hardware(run: RunState, rng: RandomNumberGenerator) -> Array:
	var out := []
	for i in 3:
		var pool := _hardware_pool(run, "boss", out)
		out.append(pool[rng.randi() % pool.size()] if not pool.is_empty() else random_hardware(run, rng, "rare", out))
	return out.filter(func(id: String) -> bool: return id != "")


static func random_disk(_run: RunState, rng: RandomNumberGenerator, rarity := "", taken := []) -> String:
	if rarity == "":
		var r := rng.randf()
		rarity = "common" if r < 0.6 else ("uncommon" if r < 0.9 else "rare")
	var pool := Content.disks.values().filter(func(d: DiskDef) -> bool: return d.rarity == rarity and not d.id in taken)
	return "" if pool.is_empty() else (pool[rng.randi() % pool.size()] as DiskDef).id


# --- Vendor -----------------------------------------------------------------------------------------

static func shop_stock(run: RunState) -> Dictionary:
	var rng := run.rng("shop")
	var taken := []
	var cards := []
	for type: String in ["exploit", "exploit", "utility", "utility", "process" if rng.randf() < 0.5 else "peripheral"]:
		var def := _pick_card(run, _roll_rarity(run, "shop", rng), taken, rng, type)
		if def != null:
			taken.append(def.id)
			cards.append(_shop_card(run, def, rng, rng.randf() < 0.1))
	for i in 3 if run.region == "blackmarket" else 1:
		var odd := _pick_anomaly(taken, rng)
		if odd != null:
			taken.append(odd.id)
			cards.append(_shop_card(run, odd, rng, false))
	if not cards.is_empty():
		var bargain: Dictionary = cards[rng.randi() % mini(5, cards.size())]
		bargain.price = ceili(int(bargain.price) * 0.5)
		bargain.sale = true
	return {"cards": cards, "hardware": _shop_hardware(run, rng), "disks": _shop_disks(run, rng), "removed": false}


static func _shop_card(run: RunState, def: CardDef, rng: RandomNumberGenerator, corrupted: bool) -> Dictionary:
	var price := price_of(run, int(PRICE.get(def.rarity, 60)), rng)
	return {"id": def.id, "up": false, "cor": corrupted, "price": ceili(price * (0.7 if corrupted else 1.0)), "sold": false}


static func _shop_hardware(run: RunState, rng: RandomNumberGenerator) -> Array:
	var out := []
	var ids := []
	for rarity: String in ["", "", "shop"]:
		var id := random_hardware(run, rng, rarity, ids)
		if id != "":
			ids.append(id)
			out.append({"id": id, "price": price_of(run, int(HARDWARE_PRICE.get(Content.hardware(id).rarity, 160)), rng), "sold": false})
	return out


static func _shop_disks(run: RunState, rng: RandomNumberGenerator) -> Array:
	var out := []
	for i in 3:
		var id := random_disk(run, rng, "", out.map(func(d: Dictionary) -> String: return d.id))
		if id != "":
			out.append({"id": id, "price": price_of(run, int(DISK_PRICE[Content.disk(id).rarity]), rng), "sold": false})
	return out


static func price_of(run: RunState, base: int, rng: RandomNumberGenerator) -> int:
	return maxi(1, roundi(base * rng.randf_range(0.92, 1.08) * (1.0 - clampf(run.mod("shop_discount"), -1.0, 0.8))))


static func removal_price(run: RunState) -> int:
	return maxi(0, roundi((REMOVE_PRICE + REMOVE_STEP * run.removals) * (1.0 - clampf(run.mod("shop_discount"), -1.0, 0.8))))


# --- Events -----------------------------------------------------------------------------------------

static func pick_event(run: RunState) -> String:
	var options := Content.events.values().filter(func(e: EventDef) -> bool:
		return (run.region in e.regions or "any" in e.regions) and not (e.once and e.id in run.seen_events) and run.meets(e.req))
	if options.is_empty():
		return ""
	# Events with requirements (chains, secrets) are rarer to qualify for, so favour them once you do.
	var table := options.map(func(e: EventDef) -> Dictionary:
		var gated := not e.req.is_empty()
		var local := not ("any" in e.regions)
		return {"id": e.id, "w": e.weight * (3.0 if gated else 1.0) * (1.6 if local else 1.0)})
	var picked: String = weighted(table, run.rng("event")).id
	run.seen_events.append(picked)
	return picked
