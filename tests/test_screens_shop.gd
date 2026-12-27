extends TestCase
## Drives the stall, the maintenance bay and the hardware cache without a window: buys, shreds, repairs, patches,
## installs and leaves the way a player would, with a reload from disk in the middle of each.

const RunDiff := preload("res://tests/run_diff.gd")
const SEEDS := [3, 11, 29]
const PLACES := {3: ["motherboard", 1], 11: ["blackmarket", 2], 29: ["mainframe", 3]}  ## Seed: region and act.
const PATIENCE := 240
const SPEED := 12.0
const PLENTY := 5000
const LARGEST_TEXT := 1.25
const FEWEST_LINES := 25

var run: RunState:
	get: return Game.run


# --- Helpers ----------------------------------------------------------------------------------------

func _start(seed_value: int, options := {}) -> void:
	Content.ensure()
	if Game.main == null:
		OS.set_environment("LKG_SHOT", "1")  # Keeps Main from opening the boot screen.
		(Engine.get_main_loop() as SceneTree).current_scene.add_child((load("res://src/main.tscn") as PackedScene).instantiate())
	Engine.time_scale = SPEED
	_close_windows()
	var place: Array = PLACES.get(seed_value, ["junkyard", 1])
	Game.new_run(str(options.get("char", "redline")), {"seed": seed_value, "region": place[0]})
	if place[1] > 1:
		run.enter_act(place[1], place[0])
	for id: String in options.get("hardware", []):
		run.hardware.append(id)
	await _frames(1)


func _frames(n: int) -> void:
	for i in n:
		await (Engine.get_main_loop() as SceneTree).process_frame


func _until(check: Callable) -> bool:
	for i in PATIENCE:
		if check.call():
			return true
		await _frames(1)
	return check.call()


func _show(screen: Dictionary) -> void:
	run.screen = screen
	Game.commit()
	await _frames(2)


func _reload() -> void:
	_close_windows()
	ok(Game.continue_run(), "the save loads")
	await _frames(2)


func _windows() -> Array:
	return Game.main.overlay.get_children().filter(func(n: Node) -> bool: return n.has_meta("modal") and not n.is_queued_for_deletion())


func _close_windows() -> void:
	for shade: Node in _windows():
		shade.remove_meta("modal")
		shade.queue_free()


## Presses a button of the top window, or of the screen, by its text.
func _press(text: String) -> void:
	var windows := _windows()
	var top: Node = Game.main.current if windows.is_empty() else windows.back()
	for button: Button in top.find_children("*", "Button", true, false):
		if button.is_visible_in_tree() and not button.disabled and text.to_lower() in _said_by(button):
			button.pressed.emit()
			await _frames(2)
			return
	ok(false, "there is a button '%s'" % text)


## Everything written on a button, whether as its own text or as labels inside it.
func _said_by(button: Button) -> String:
	var labels := button.find_children("*", "Label", true, false).map(func(l: Label) -> String: return l.text)
	return " ".join([button.text] + labels).to_lower()


func _pick_card(uid: int) -> void:
	for view: CardView in _windows().back().find_children("*", "CardView", true, false):
		if view.inst.uid == uid:
			view.pressed.emit(view)
			await _frames(2)
			return
	ok(false, "card %d is on offer" % uid)


## Takes a made-up part out of the game's content again, so that no later crate or stall can hold it.
func _forget(id: String) -> void:
	Content.hardware_defs.erase(id)


func _shop() -> ShopScreen:
	return Game.main.current as ShopScreen


func _bay() -> RestScreen:
	return Game.main.current as RestScreen


func _cache() -> CacheScreen:
	return Game.main.current as CacheScreen


func _open_shop(seed_value: int, options := {}) -> void:
	await _start(seed_value, options)
	run.scrap = int(options.get("scrap", PLENTY))
	await _show({"type": "shop", "stock": Rewards.shop_stock(run)})


func _item(shelf: String, index: int) -> ShopItem:
	return _shop().items.filter(func(i: ShopItem) -> bool: return i.shelf == shelf and i.index == index)[0]


## Walks the arrow keys from the first control in focus and lists what they never get to.
func _unreachable() -> Array:
	var start: Control = Game.main.current.first_focus()
	var found := {start: true}
	var queue: Array = [start]
	while not queue.is_empty():
		var at: Control = queue.pop_back()
		for side: Side in [SIDE_LEFT, SIDE_TOP, SIDE_RIGHT, SIDE_BOTTOM]:
			var next := at.find_valid_focus_neighbor(side)
			if next != null and not found.has(next):
				found[next] = true
				queue.append(next)
	return Game.main.current.find_children("*", "Control", true, false).filter(func(c: Control) -> bool:
		return c.focus_mode == Control.FOCUS_ALL and c.is_visible_in_tree() and not found.has(c) and not c.is_queued_for_deletion())


func _on_screen(control: Control, what: String) -> void:
	var view: Rect2 = control.get_viewport_rect()
	var box := control.get_global_rect()
	ok(box.position.y >= RunScreen.TOP - 20.0 and box.position.x >= -0.5 and box.end.y <= view.end.y + 0.5 and box.end.x <= view.end.x + 0.5,
		"%s is on the screen: %s in %s" % [what, box, view.size])


# --- The stall ----------------------------------------------------------------------------------------

func test_stall_sells_each_thing_once_and_remembers() -> void:
	for s: int in SEEDS:
		await _open_shop(s)
		eq(_shop().items.size(), run.screen.stock.cards.size() + run.screen.stock.hardware.size() + run.screen.stock.disks.size(), "everything in stock is on a shelf")
		var cards := run.deck.size()
		var part := str(run.screen.stock.hardware[0].id)
		var disk := str(run.screen.stock.disks[0].id)
		for pick: Array in [["cards", 0], ["disks", 0], ["cards", run.screen.stock.cards.size() - 1]]:
			var before := run.scrap
			var item := _item(pick[0], pick[1])
			item.wanted.emit(item)
			eq(run.scrap, before - int(item.data.price), "seed %d: %s costs what it says" % [s, item.title()])
		eq(run.deck.size(), cards + 2, "two cards joined the deck")
		ok(disk in run.disks, "the disk is in a drive")
		await _reload()
		for pick: Array in [["cards", 0], ["disks", 0]]:
			var item := _item(pick[0], pick[1])
			ok(item.goods == null and item.ticket.is_sold, "%s is still sold after a reload" % item.title())
			var before := run.to_dict()
			_shop().buy(item)
			eq(RunDiff.changed(before, run.to_dict()), [] as Array[String], "nothing is sold twice")
		var fitted := run.hardware.size()
		_shop().buy(_item("hardware", 0))
		ok(part in run.hardware and run.hardware.size() > fitted, "%s is fitted" % part)
		await _until(func() -> bool: return _windows().is_empty())
		await _reload()
		eq(run.hardware.count(part), 1, "%s is there once after a reload" % part)
		_shop().go_on()
		await _frames(2)
		eq(run.screen.type, "map", "the stall leads back to the map")


func test_stall_can_be_left_while_the_goods_are_still_flying() -> void:
	await _open_shop(SEEDS[0])
	_shop().buy(_item("cards", 0))
	_shop().buy(_item("disks", 0))
	_shop().go_on()
	await _frames(1)
	ok(await _until(func() -> bool: return Game.main.overlay.find_children("*", "CardView", false, false).is_empty()), "nothing is left hanging over the map")
	eq(run.screen.type, "map", "the map is open")


func test_stall_refuses_what_cannot_be_paid() -> void:
	await _open_shop(SEEDS[0], {"scrap": 0})
	var before := run.to_dict()
	for item in _shop().items:
		ok(item.ticket.is_poor, "%s is marked as too dear" % item.title())
		_shop().buy(item)
	_shop().ask_shred()
	eq(RunDiff.changed(before, run.to_dict()), [] as Array[String], "without scrap nothing changes hands")
	ok(_windows().is_empty(), "and no window opens")
	eq(_shop().first_focus(), _shop().way_out(), "the first thing in focus is the way out")


func test_stall_asks_what_to_throw_away_when_the_drives_are_full() -> void:
	await _start(SEEDS[0])
	run.scrap = PLENTY
	while run.disks.size() < run.disk_slots():
		run.disks.append("disk_rescue")
	await _show({"type": "shop", "stock": Rewards.shop_stock(run)})
	var item := _item("disks", 1)
	var before := run.to_dict()
	_shop().buy(item)
	await _press("leave it")
	eq(RunDiff.changed(before, run.to_dict()), [] as Array[String], "leaving the disk costs nothing")
	_shop().buy(item)
	await _press("throw away")
	eq(run.scrap, PLENTY - int(item.data.price), "the disk is paid for once")
	ok(str(item.data.id) in run.disks and run.disks.size() == run.disk_slots(), "and took the place of another")
	ok(item.data.sold, "and is gone from the stall")


func test_shredder_takes_one_card_a_visit_and_gets_dearer() -> void:
	for s: int in SEEDS:
		await _open_shop(s)
		var price := Rewards.removal_price(run)
		var victim := run.deck[2]
		_shop().ask_shred()
		await _frames(2)
		await _pick_card(victim.uid)
		await _press("confirm")
		eq(run.card_by_uid(victim.uid), null, "the card is out of the deck")
		eq(run.scrap, PLENTY - price, "at the price on the machine")
		ok(Rewards.removal_price(run) > price, "the next one costs more")
		await _reload()
		var before := run.to_dict()
		_shop().ask_shred()
		_shop().shred(run.deck[0].uid)
		eq(RunDiff.changed(before, run.to_dict()), [] as Array[String], "one a visit, also after a reload")
		ok(_shop().shredder.is_closed(), "the machine says so")


func test_shredder_leaves_the_last_card() -> void:
	await _start(SEEDS[0])
	run.scrap = PLENTY
	run.deck.resize(1)
	await _show({"type": "shop", "stock": Rewards.shop_stock(run)})
	ok(not ShopDeals.shred(run, run.deck[0].uid), "a last card is refused")
	eq(run.deck.size(), 1, "and stays")


func test_hardware_has_its_say_once_per_visit() -> void:
	await _open_shop(SEEDS[0], {"hardware": ["price_gun"], "scrap": 10})
	eq(run.scrap, 50, "the Price Gun pays on arrival")
	await _reload()
	eq(run.scrap, 50, "and not again after a reload")
	await _start(SEEDS[0], {"hardware": ["gel_wrist_rest"]})
	run.hp = 20
	await _show({"type": "rest", "used": false})
	eq(run.hp, 30, "the Gel Wrist Rest heals on arrival")
	await _reload()
	eq(run.hp, 30, "once")


func test_loyalty_card_counts_at_once() -> void:
	await _start(SEEDS[0])
	run.scrap = PLENTY
	var stock := Rewards.shop_stock(run)
	stock.hardware[0]["id"] = "loyalty_card"
	await _show({"type": "shop", "stock": stock})
	var card_price := int(run.screen.stock.cards[0].price)
	var shred_price := Rewards.removal_price(run)
	_shop().buy(_item("hardware", 0))
	eq(int(run.screen.stock.cards[0].price), roundi(card_price * 0.75), "the rest of the shelf is 25% off")
	eq(_item("cards", 0).ticket.price, roundi(card_price * 0.75), "and the ticket says so")
	ok(Rewards.removal_price(run) < shred_price, "the shredder too")
	await _reload()
	eq(int(run.screen.stock.cards[0].price), roundi(card_price * 0.75), "the discount is not taken twice")


## A part whose pickup asks a question, closed in the middle of the question.
func test_question_of_a_bought_part_survives_a_reload() -> void:
	gear("t_asks", {"rarity": "shop", "pickup": [{"op": "upgrade_card", "n": 1}]})
	await _start(SEEDS[0])
	run.scrap = PLENTY
	var stock := Rewards.shop_stock(run)
	stock.hardware[0]["id"] = "t_asks"
	await _show({"type": "shop", "stock": stock})
	var patched := func() -> int: return run.deck.filter(func(c: CardInst) -> bool: return c.upgraded).size()
	var before: int = patched.call()
	_shop().buy(_item("hardware", 0))
	eq(_windows().size(), 1, "the part asks which card")
	await _reload()
	eq(_windows().size(), 1, "and asks again after a reload")
	await _pick_card(RunOps.candidates(run, "upgrade_card")[0].uid)
	await _press("patch it")
	eq(patched.call(), before + 1, "one card is patched")
	eq(run.hardware.count("t_asks"), 1, "the part is there once")
	eq(run.scrap, PLENTY - int(run.screen.stock.hardware[0].price), "and was paid for once")
	_forget("t_asks")


# --- The maintenance bay ------------------------------------------------------------------------------

func test_bay_repairs_exactly_what_the_ticket_says_once() -> void:
	for s: int in SEEDS:
		await _start(s)
		run.hp = 21
		await _show({"type": "rest", "used": false})
		var promised := RestJobs.repaired_hp(run)
		ok(promised > 21, "there is something to repair")
		eq(RestJobs.suggestion(run), RestJobs.REPAIR, "the ticket for a worn machine is the bed")
		await _press("lie down")
		eq(run.hp, promised, "seed %d: the repair is what was promised" % s)
		await _reload()
		for job: String in RestJobs.ALL:
			ok((_bay().tickets[job] as JobTicket).disabled, "%s is over after a reload" % job)
			_bay().choose(job)
		eq(run.hp, promised, "nobody repairs twice")
		ok(_windows().is_empty(), "nobody patches after a repair")
		await _press("back to work")
		eq(run.screen.type, "map", "the bay leads back to the map")


func test_bay_patches_or_removes_one_card() -> void:
	for s: int in SEEDS:
		await _start(s)
		await _show({"type": "rest", "used": false})
		ok((_bay().tickets[RestJobs.REPAIR] as JobTicket).disabled, "nothing to repair at full Integrity")
		var card: CardInst = RunOps.candidates(run, "upgrade_card")[1]
		await _press("take a seat")
		await _pick_card(card.uid)
		await _press("patch it")
		ok(run.card_by_uid(card.uid).upgraded, "seed %d: the chosen card is patched" % s)
		await _reload()
		ok(run.card_by_uid(card.uid).upgraded and RestJobs.is_used(run), "and stays patched")
		var before := run.to_dict()
		_bay().patch(run.deck[0].uid)
		_bay().remove(run.deck[0].uid)
		eq(RunDiff.changed(before, run.to_dict()), [] as Array[String], "one job a visit")
		await _show({"type": "rest", "used": false})
		await _press("lift the lid")
		await _pick_card(card.uid)
		await _press("confirm")
		eq(run.card_by_uid(card.uid), null, "the chosen card is gone")


func test_bay_counts_everything_that_changes_healing() -> void:
	gear("t_heals", {"mods": [{"mod": "heal_pct", "n": 0.5}, {"mod": "rest_heal", "n": 0.1}]})
	await _start(SEEDS[0], {"hardware": ["t_heals"]})
	run.hp = 5
	await _show({"type": "rest", "used": false})
	var promised := RestJobs.repaired_hp(run)
	ok(promised > 5 + floori(run.max_hp * 0.3), "mods raise the promise")
	_bay().repair()
	eq(run.hp, promised, "and the repair keeps it")
	_forget("t_heals")


func test_bay_can_be_left_without_stopping() -> void:
	await _start(SEEDS[0])
	run.hp = 40
	await _show({"type": "rest", "used": false})
	await _press("leave without stopping")
	eq([run.screen.type, run.hp], ["map", 40], "nothing happened")


# --- The hardware cache -------------------------------------------------------------------------------

func test_cache_gives_its_part_once() -> void:
	for s: int in SEEDS:
		await _start(s)
		var id := Rewards.random_hardware(run, run.rng("test"))
		await _show({"type": "cache", "hardware": id})
		await _press("open it")
		eq(run.hardware.count(id), 1, "seed %d: %s is fitted at once" % [s, id])
		_cache().open_crate()
		eq(run.hardware.count(id), 1, "a second go changes nothing")
		await _reload()
		eq(run.hardware.count(id), 1, "nor does a reload")
		ok(_cache().is_opened(), "the crate stays open")
		_cache().open_crate()
		eq(run.hardware.count(id), 1, "and empty")
		await _press("carry on")
		eq(run.screen.type, "map", "the cache leads back to the map")


func test_cache_seats_the_part_and_moves_on() -> void:
	await _start(SEEDS[0])
	await _show({"type": "cache", "hardware": "spare_fuse"})
	await _press("open it")
	ok(await _until(func() -> bool: return not _windows().is_empty()), "the part is shown going in")
	await _press("carry on")
	eq(run.screen.type, "map", "and then it is back to the map")


func test_cache_cannot_be_left_shut_while_it_opens() -> void:
	await _start(SEEDS[0])
	await _show({"type": "cache", "hardware": "spare_fuse"})
	await _press("open it")
	for button: Button in _cache().find_children("*", "Button", true, false):
		if button.text == "Leave it shut":
			ok(button.disabled or button.is_queued_for_deletion(), "it is too late for that")


## Losing a rack can leave more disks than drives. Swapping then has to be one for one as well.
func test_swapping_a_disk_never_loses_the_new_one() -> void:
	await _start(SEEDS[0])
	var ids: Array = Content.disks.keys()
	run.disks.assign(ids.slice(0, run.disk_slots() + 1))
	var answers := []
	DiskSwap.open(run, ids[-1], func(is_in: bool) -> void: answers.append(is_in))
	await _press("throw away " + Content.disk(ids[1]).name)
	eq(answers, [true], "the new disk is in")
	eq([run.disks.size(), run.disks[1]], [run.disk_slots() + 1, ids[-1]], "in the place of the old one")


func test_cache_can_be_left_shut_or_be_empty() -> void:
	await _start(SEEDS[0])
	var before := run.hardware.size()
	await _show({"type": "cache", "hardware": "spare_fuse"})
	await _press("leave it shut")
	await _press("leave it")
	eq([run.screen.type, run.hardware.size()], ["map", before], "nothing was taken")
	await _show({"type": "cache", "hardware": ""})
	await _press("carry on")
	eq([run.screen.type, run.hardware.size()], ["map", before], "an empty crate gives nothing")


func test_cache_question_survives_a_reload() -> void:
	gear("t_asks", {"rarity": "rare", "pickup": [{"op": "remove_card", "n": 1}]})
	await _start(SEEDS[0])
	var cards := run.deck.size()
	await _show({"type": "cache", "hardware": "t_asks"})
	await _press("open it")
	eq(_windows().size(), 1, "the part asks which card")
	await _reload()
	eq(_windows().size(), 1, "and asks again after a reload")
	await _pick_card(run.deck[0].uid)
	await _press("confirm")
	eq([run.deck.size(), run.hardware.count("t_asks")], [cards - 1, 1], "one card less, one part more")
	ok(await _until(func() -> bool: return not _windows().is_empty()), "then it is seated")
	await _press("carry on")
	eq(run.screen.type, "map", "and the run goes on")
	_forget("t_asks")


# --- All three ----------------------------------------------------------------------------------------

func test_continuing_leaves_these_screens_as_they_were() -> void:
	for s: int in SEEDS:
		await _start(s, {"hardware": ["price_gun", "maintenance_contract"]})
		for screen: Dictionary in [{"type": "shop", "stock": Rewards.shop_stock(run)}, {"type": "rest", "used": false}, {"type": "cache", "hardware": "spare_fuse"}]:
			await _show(screen)
			var before := run.to_dict()
			Game.quit_to_desktop()
			await _frames(2)
			await _reload()
			eq(RunDiff.changed(before, run.to_dict()), [] as Array[String], "%s, seed %d" % [screen.type, s])


func test_keys_reach_everything_at_every_text_size() -> void:
	for text_scale: float in [1.0, LARGEST_TEXT]:
		Settings.put("text_scale", text_scale)
		await _open_shop(SEEDS[1], {"scrap": 200})
		await _frames(4)
		eq(_unreachable(), [], "stall at %s" % text_scale)
		_on_screen(_shop().way_out(), "way out of the stall at %s" % text_scale)
		_shop().buy(_item("cards", 0))
		await _frames(2)
		eq(_unreachable(), [], "stall after a sale at %s" % text_scale)
		run.hp = 30
		await _show({"type": "rest", "used": false})
		await _frames(4)
		eq(_unreachable(), [], "bay at %s" % text_scale)
		_on_screen(_bay().way_out(), "way out of the bay at %s" % text_scale)
		for ticket: JobTicket in _bay().tickets.values():
			_on_screen(ticket, "a ticket at %s" % text_scale)
			ok((ticket.get_child(0) as Control).get_combined_minimum_size().y <= ticket.size.y, "a ticket holds its text at %s" % text_scale)
		await _show({"type": "cache", "hardware": "spare_fuse"})
		await _frames(4)
		eq(_unreachable(), [], "cache at %s" % text_scale)
		_on_screen(_cache().way_out(), "way into the crate at %s" % text_scale)
	Settings.put("text_scale", 1.0)


func test_choosing_a_card_with_keys_leads_on_to_the_button() -> void:
	var was := Controls.uses_keys
	for job: Array in [[RestJobs.REMOVE, "Confirm"], [RestJobs.PATCH, "Patch it"]]:
		await _start(3)
		await _show({"type": "rest", "used": false})
		for uses_keys: bool in [false, true]:
			Controls.uses_keys = uses_keys
			_bay().choose(job[0])
			await _frames(3)
			var first: CardView = _windows().back().find_children("*", "CardView", true, false)[0]
			first.grab_focus()
			first.pressed.emit(first)
			await _frames(2)
			var at := (Engine.get_main_loop() as SceneTree).root.gui_get_focus_owner()
			eq(at is Button and (at as Button).text == job[1], uses_keys, "%s selected after choosing, keys %s" % [job[1], uses_keys])
			if uses_keys and at is Button:
				eq(at.find_valid_focus_neighbor(SIDE_TOP), first, "up leads back to the card")
				eq(at.find_valid_focus_neighbor(SIDE_LEFT), first, "and so does left")
			_close_windows()
			await _frames(2)
	Controls.uses_keys = was


func test_vendor_has_enough_to_say() -> void:
	Content.ensure()
	var items := VendorTalk.items()
	ok(items.size() >= FEWEST_LINES, "%d lines" % items.size())
	var texts := {}
	for item: Dictionary in items:
		ok(not texts.has(item.text), "no line twice: " + str(item.text))
		texts[item.text] = true
		ok(not ("!" in str(item.text)), "the Vendor never shouts: " + str(item.text))
		ok(not item.has("region") or Content.regions.has(item.region), "region of: " + str(item.text))
	for when: String in ["greet", "again", "hurt", "rich", "loyal", "browse", "eye_hardware", "eye_disk", "eye_corrupt", "eye_anomaly", "eye_sale",
			"eye_poor", "eye_shred", "poor", "closed", "bare", "buy_card", "buy_hardware", "buy_disk", "shred", "reprice", "broke", "sold_out"]:
		ok(VendorTalk.line(when, "junkyard") != "", "something to say for " + when)
	for region: String in Content.regions:
		ok(region == "secret" or items.any(func(i: Dictionary) -> bool: return i.when == "greet" and i.get("region", "") == region), "a greeting for " + region)
