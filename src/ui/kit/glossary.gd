class_name Glossary
extends RefCounted
## Plain explanations for every game term. Tooltips and the help window read from here.

const TERMS := {
	"Integrity": "Your health. At 0 the run ends. It carries over between fights.",
	"CPU": "Spent to play cards. Refills to 3 each turn. Unspent CPU is lost.",
	"RAM": "Space for processes and peripherals. End any task on your turn to free its RAM.",
	"Heat": "Cools by 2 each turn. If it is at or above capacity when your turn ends, you Overheat.",
	"Overheat": "Take damage equal to your Heat, ignoring Firewall. Heat drops to 0 and you have 1 less CPU next turn.",
	"Overclock": "Once per turn: +2 CPU, draw 1, +4 Heat. Each use in a fight adds 2 more Heat.",
	"Firewall": "Blocks damage. Clears at the start of your turn.",
	"Storage": "Holds saved cards. They stay there between fights and can be loaded for free.",
	"Save": "Move a card from your hand to Storage.",
	"Load": "Take a stored card into your hand for free. It cannot be saved again this turn.",
	"Corrupt": "A corrupted card costs 1 less and its numbers are 50% higher. Every play rolls a glitch.",
	"Glitch": "Usually helpful, sometimes not. Good: runs again, draw 2, +1 CPU, 8 damage, 7 Firewall, -3 Heat. Bad: +3 Heat, lose 3 Integrity, a Bad Sector, a discard, less CPU.",
	"Mutate": "For this turn, the card's cost becomes 0 to 3 and its numbers change by half to double.",
	"Process": "Runs in RAM until you end it.",
	"Peripheral": "Runs in RAM with limited charges. Each trigger uses one.",
	"Fire": "The task does its work right now, without waiting for its usual moment. Peripherals use a charge.",
	"Delete": "Removed for the rest of this fight.",
	"Volatile": "Deleted if still in your hand at the end of your turn.",
	"Resident": "Stays in your hand at the end of your turn.",
	"Autorun": "Starts in your opening hand.",
	"Unplayable": "Cannot be played.",
	"Voltage": "Attacks deal this much more damage per hit.",
	"Shielding": "Cards give this much more Firewall.",
	"Exposed": "Takes 50% more attack damage. Falls by 1 each turn.",
	"Throttled": "Deals 25% less attack damage. Falls by 1 each turn.",
	"Leaky": "Gains 25% less Firewall. Falls by 1 each turn.",
	"Infection": "Loses this much Integrity at the start of its turn, ignoring Firewall. Then falls by 1.",
	"Lag": "On an enemy: at 5 (elites 8, bosses 12) it skips its next action. On you: draw this many fewer cards next turn.",
	"Backdoor": "Every attack hit against it deals this much more. Lasts the fight.",
	"Phase": "The next hit does nothing. One stack per hit.",
	"Stealth": "Attacks deal half damage to you. Your next exploit deals double and uses 1. Losing Integrity to an attack also removes 1.",
	"Retaliate": "Attackers take this much damage per hit.",
	"Insulated": "Firewall does not clear at the start of the turn. Uses 1 each time.",
	"Self-Repair": "Repairs this much Integrity at the end of the round, then falls by 1.",
	"Fork": "The next card you play runs twice. One stack per card.",
	"Spoofed": "Its next attack hits its own side. Uses 1.",
	"Overvolt": "Gains this much Voltage every turn.",
	"Encrypted": "The first cards you play each turn cost 1 more, one per stack. Falls by 1 each turn.",
	"Hardened": "No single hit can deal more than this.",
	"Patch": "Upgrade a card. Permanent when done outside a fight.",
	"Junk": "Clutter. Mostly useless, sometimes harmful, occasionally fuel.",
	"Stack Overflow": "If one action causes more than 1500 effects, the encounter crashes. That counts as a win.",
}


## Terms marked bold in a rules text, in order, without repeats.
static func terms_in(bbcode: String) -> Array:
	var out := []
	var matcher := RegEx.create_from_string("\\[b\\]([^\\[]+?)\\.?\\[/b\\]")
	for found in matcher.search_all(bbcode):
		var term := found.get_string(1)
		if TERMS.has(term) and not (term in out):
			out.append(term)
	return out


static func entry(term: String) -> Dictionary:
	return {"title": term, "body": TERMS.get(term, ""), "icon": icon_for(term)}


static func status_entry(id: String, amount: int) -> Dictionary:
	var name: String = CardText.STATUS_NAMES.get(id, id)
	return {"title": "%s %d" % [name, amount], "body": TERMS.get(name, ""), "icon": "status/" + id}


static func icon_for(term: String) -> String:
	for id: String in CardText.STATUS_NAMES:
		if CardText.STATUS_NAMES[id] == term:
			return "status/" + id
	return {"CPU": "ui/cpu", "RAM": "ui/ram", "Heat": "ui/heat", "Overheat": "ui/heat", "Overclock": "ui/overclock",
		"Firewall": "ui/firewall", "Integrity": "ui/integrity", "Storage": "ui/storage", "Save": "ui/storage", "Load": "ui/storage",
		"Corrupt": "ui/corruption", "Glitch": "ui/corruption", "Process": "ui/type_process", "Peripheral": "ui/type_peripheral",
		"Delete": "ui/deleted_pile", "Junk": "ui/type_junk"}.get(term, "")
