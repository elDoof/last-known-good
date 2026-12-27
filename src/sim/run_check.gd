class_name RunCheck
extends RefCounted
## Decides whether saved run data can be played by this version: right types, known ids, something to show.
## Files can be damaged, edited by hand, or written by a version with other content.

const SCREENS := ["map", "fight", "reward", "event", "shop", "rest", "cache", "route", "ending"]


## "" when the data is fine, otherwise what is wrong with it.
static func problem(data: Dictionary) -> String:
	for check: Callable in [_basics, _types, _ids, _deck, _place, _screen]:
		var found: String = check.call(data)
		if found != "":
			return found
	return ""


static func _basics(data: Dictionary) -> String:
	if int(data.get("version", 0)) != RunState.SAVE_VERSION:
		return "it is from another version"
	if not Content.characters.has(data.get("character", "")):
		return "unknown character"
	return "" if str(data.get("seed_value", "")).is_valid_int() else "no seed"


## Everything has to have the type a fresh run gives it.
static func _types(data: Dictionary) -> String:
	var fresh := RunState.new()
	for key: String in RunState.PLAIN_FIELDS:
		if key == "seed_value" or not data.has(key):
			continue
		var want := typeof(fresh.get(key))
		var got := typeof(data[key])
		if want != got and not (want in [TYPE_INT, TYPE_FLOAT] and got in [TYPE_INT, TYPE_FLOAT]):
			return "%s has the wrong type" % key
	return ""


static func _ids(data: Dictionary) -> String:
	if not Content.regions.has(data.get("region", "")):
		return "unknown region"
	if not _all_known(data.get("hardware", []), Content.hardware_defs):
		return "unknown hardware"
	return "" if _all_known(data.get("disks", []), Content.disks) else "unknown disk"


static func _all_known(ids: Variant, table: Dictionary) -> bool:
	return ids is Array and (ids as Array).all(func(id: Variant) -> bool: return id is String and table.has(id))


static func _deck(data: Dictionary) -> String:
	if not (data.get("deck") is Array):
		return "no deck"
	var uids := {}
	for entry: Variant in data.deck:
		if not (entry is Dictionary) or not Content.cards.has(entry.get("id", "")):
			return "unknown card"
		var uid := int(entry.get("uid", 0))
		if uid <= 0 or uids.has(uid):
			return "a card without a number of its own"
		uids[uid] = true
	for uid: Variant in data.get("storage", []):
		if not uids.has(int(uid)):
			return "a stored card that is not in the deck"
	return ""


static func _place(data: Dictionary) -> String:
	var map: Dictionary = data.get("map", {})
	var node := str(data.get("node", ""))
	if not (map.get("rows") is Array):
		return "no map"
	return "" if node == "" or not MapGen.node_at(map, node).is_empty() else "a stop that is not on the map"


static func _screen(data: Dictionary) -> String:
	var screen: Dictionary = data.get("screen", {})
	var type := str(screen.get("type", ""))
	if not (type in SCREENS):
		return "unknown screen"
	var is_fine := true
	match type:
		"fight": is_fine = screen.has_all(["tier", "seed"]) and not (screen.get("enemies", []) as Array).is_empty() and _all_known(screen.enemies, Content.enemies)
		"event": is_fine = Content.events.has(screen.get("id", ""))
		"shop": is_fine = screen.get("stock") is Dictionary
		"reward": is_fine = screen.get("loot") is Dictionary and _all_known(screen.loot.get("hardware", []), Content.hardware_defs)
		"cache": is_fine = screen.get("hardware", "") == "" or Content.hardware_defs.has(screen.hardware)
		"route": is_fine = _all_known(screen.get("options"), Content.regions)
		"ending": is_fine = screen.get("id", "") in RunFlow.ENDINGS.values()
	return "" if is_fine else "a %s screen that cannot be shown" % type
