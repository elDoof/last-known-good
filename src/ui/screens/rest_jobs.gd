class_name RestJobs
extends RefCounted
## The three things a maintenance bay offers, and what they change. One of them per visit: run.screen.used is set
## together with the effect, so a reload never gives a second go. No interface in here.

const REPAIR := "repair"
const PATCH := "patch"
const REMOVE := "remove"
const ALL := [REPAIR, PATCH, REMOVE]
const WORN := 0.6           ## Below this share of Integrity a repair is the sensible choice.
const SMALLEST_DECK := 1


static func is_used(run: RunState) -> bool:
	return bool(run.screen.get("used", false))


## Integrity after a repair, with everything that changes healing already counted.
static func repaired_hp(run: RunState) -> int:
	return clampi(run.hp + floori(RunFlow.rest_amount(run) * (1.0 + run.mod("heal_pct"))), run.hp, run.max_hp)


## Why a job cannot be done, in words for the ticket, or "".
static func refusal(run: RunState, job: String) -> String:
	if is_used(run):
		return "Done." if run.screen.did.job == job else "Another night."
	match job:
		REPAIR:
			if run.hp >= run.max_hp:
				return "Nothing to repair."
			return "" if repaired_hp(run) > run.hp else "The bed is broken."
		PATCH: return "Every card is patched." if RunOps.candidates(run, "upgrade_card").is_empty() else ""
	return "That is your last card." if run.deck.size() <= SMALLEST_DECK else ""


## What most players would want here.
static func suggestion(run: RunState) -> String:
	if refusal(run, REPAIR) == "" and float(run.hp) / run.max_hp < WORN:
		return REPAIR
	return PATCH if refusal(run, PATCH) == "" else (REPAIR if refusal(run, REPAIR) == "" else REMOVE)


static func repair(run: RunState) -> bool:
	if refusal(run, REPAIR) != "":
		return false
	var before := run.hp
	run.change_hp(RunFlow.rest_amount(run))
	_done(run, REPAIR, "%d Integrity repaired. You were out for fourteen minutes." % (run.hp - before), {"from": before, "to": run.hp})
	return true


static func patch(run: RunState, uid: int) -> bool:
	var card := run.card_by_uid(uid)
	if refusal(run, PATCH) != "" or not (card in RunOps.candidates(run, "upgrade_card")):
		return false
	var name := card.display_name()
	_change(run, "upgrade_card", uid)
	_done(run, PATCH, "%s is patched. It says it feels no different." % name, {"card": name})
	return true


static func remove(run: RunState, uid: int) -> bool:
	var card := run.card_by_uid(uid)
	if refusal(run, REMOVE) != "" or card == null:
		return false
	var name := card.display_name()
	_change(run, "remove_card", uid)
	_done(run, REMOVE, "%s is in the bin. You close the lid quietly." % name, {"card": name})
	return true


## RunOps picks by itself when only one card is possible, and asks otherwise.
static func _change(run: RunState, action: String, uid: int) -> void:
	var flow := RunOps.new(run)
	flow.begin([{"op": action, "n": 1}])
	if not flow.is_done():
		flow.resolve_cards([uid])


## What was done is kept as well, so the ticket can still say it after a reload.
static func _done(run: RunState, job: String, text: String, details: Dictionary) -> void:
	run.screen["used"] = true
	run.screen["did"] = details.merged({"job": job, "text": text})
