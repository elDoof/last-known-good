class_name ShopDeals
extends RefCounted
## What can be bought at a stall and what buying it changes. No interface in here, so tests can drive it.
## A purchase marks the stock in run.screen before it hands anything over, so nothing is ever sold twice.

const SHELVES := ["cards", "hardware", "disks"]
const SMALLEST_DECK := 1  ## Nobody can shred their last card.
const SMALL_CHANGE := 10  ## Below this the Vendor considers a customer cleaned out.
const SOLD := "sold"
const POOR := "poor"
const FULL := "full"
const CLOSED := "closed"
const BARE := "bare"


## Call when the screen opens. Remembers which discount the prices were worked out with.
static func open(run: RunState) -> void:
	if not run.screen.has("discount"):
		run.screen["discount"] = discount(run)
	reprice(run)


static func good(run: RunState, shelf: String, index: int) -> Dictionary:
	return run.screen.stock[shelf][index]


## Why something cannot be bought: "sold", "poor", "full" (no drive free for a disk), or "" when it can.
static func refusal(run: RunState, shelf: String, index: int) -> String:
	var item := good(run, shelf, index)
	if item.get("sold", false) or (shelf == "hardware" and item.id in run.hardware):
		return SOLD
	if run.scrap < int(item.price):
		return POOR
	return FULL if shelf == "disks" and run.disks.size() >= run.disk_slots() else ""


## Takes the money and clears the space on the shelf. False when it was gone already or costs too much.
static func pay(run: RunState, shelf: String, index: int) -> bool:
	if refusal(run, shelf, index) in [SOLD, POOR]:
		return false
	var item := good(run, shelf, index)
	item["sold"] = true
	run.change_scrap(-int(item.price))
	return true


## Buys a card. It counts as adding one, so hardware that reacts to that does.
static func buy_card(run: RunState, index: int) -> bool:
	if not pay(run, "cards", index):
		return false
	var item := good(run, "cards", index)
	var flow := RunOps.new(run)
	flow.gain_card(item.id, item.up, item.cor)
	flow.begin([])
	return true


static func is_sold_out(run: RunState) -> bool:
	return SHELVES.all(func(shelf: String) -> bool:
		return range(run.screen.stock[shelf].size()).all(func(i: int) -> bool: return refusal(run, shelf, i) == SOLD))


# --- Discounts --------------------------------------------------------------------------------------

static func discount(run: RunState) -> float:
	return clampf(run.mod("shop_discount"), -1.0, 0.8)


## Hardware bought here can change what the rest costs. True when it did.
static func reprice(run: RunState) -> bool:
	var before := float(run.screen.discount)
	var now := discount(run)
	if is_equal_approx(before, now):
		return false
	for shelf: String in SHELVES:
		for item: Dictionary in run.screen.stock[shelf]:
			if not item.get("sold", false):
				item["price"] = maxi(1, roundi(int(item.price) * (1.0 - now) / (1.0 - before)))
	run.screen["discount"] = now
	return true


# --- The shredder -----------------------------------------------------------------------------------

## "closed" once it has been used on this visit, "bare" for a last card, "poor", or "".
static func shred_refusal(run: RunState) -> String:
	if run.screen.stock.get("removed", false):
		return CLOSED
	if run.deck.size() <= SMALLEST_DECK:
		return BARE
	return POOR if run.scrap < Rewards.removal_price(run) else ""


## Pays for the shredder and removes a card. False when that is not possible.
static func shred(run: RunState, uid: int) -> bool:
	if shred_refusal(run) != "" or run.card_by_uid(uid) == null:
		return false
	run.screen.stock["removed"] = true
	run.change_scrap(-Rewards.removal_price(run))
	run.removals += 1
	var flow := RunOps.new(run)
	flow.begin([{"op": "remove_card", "n": 1}])
	if not flow.is_done():
		flow.resolve_cards([uid])
	return true
