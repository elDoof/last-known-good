class_name ShotStops
extends RefCounted
## Puts a run into the state a shop, maintenance bay or cache screenshot needs. Used by tests/shot.gd.
## Options: act, scrap, hp, disks=a,b, removals, sold=cards:0,hardware:1, part=<hardware id>, odd=1 (sale and corrupted cards), opened=1 (a crate opened before).


static func prepare(run: RunState, name: String, options: Dictionary) -> void:
	var act := int(options.get("act", "1"))
	if act > 1:
		run.enter_act(act, options.get("region", "cooling"))
	run.scrap = int(options.get("scrap", str(run.scrap)))
	run.hp = int(options.get("hp", str(run.hp)))
	run.removals = int(options.get("removals", "0"))
	for id: String in str(options.get("disks", "")).split(",", false):
		run.disks.append(id)
	match name:
		"shop":
			run.screen = {"type": "shop", "stock": Rewards.shop_stock(run)}
			_shelve(run, options)
		"rest": run.screen = {"type": "rest", "used": false}
		"cache":
			run.screen = {"type": "cache", "hardware": options.get("part", Rewards.random_hardware(run, run.rng("shot")))}
			if options.has("opened"):
				run.screen["opened"] = true
				run.hardware.append(run.screen.hardware)


static func _shelve(run: RunState, options: Dictionary) -> void:
	var stock: Dictionary = run.screen.stock
	for mark: String in str(options.get("sold", "")).split(",", false):
		stock[mark.split(":")[0]][int(mark.split(":")[1])]["sold"] = true
	for i in str(options.get("parts", "")).split(",", false).size():
		stock.hardware[i]["id"] = str(options.parts).split(",")[i]
	if options.has("odd"):
		stock.cards[1]["cor"] = true
