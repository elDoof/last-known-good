class_name MapLegend
extends VBoxContainer
## What the stops on the map are, with what they pay. Pointing at a line shows every stop of that kind.

signal pointed(type: String)

const NAMES := {"combat": "Fight", "elite": "Elite", "event": "Unknown host", "shop": "Vendor", "rest": "Maintenance bay",
	"cache": "Hardware cache", "boss": "Boss"}


static func make(run: RunState) -> MapLegend:
	var out := MapLegend.new()
	out.add_theme_constant_override("separation", 4)
	for type: String in NAMES:
		if type != "boss":
			out.add_child(out._line(run, type))
	return out


func _line(run: RunState, type: String) -> Control:
	var line := PanelContainer.new()
	line.add_theme_stylebox_override("panel", StyleBoxEmpty.new())
	line.mouse_filter = Control.MOUSE_FILTER_STOP
	var row := UI.row(12)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(UI.icon_rect("ui/node_" + type, 38))
	var name := UI.label(NAMES[type], 23, UI.INK, "bold")
	name.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(name)
	line.add_child(row)
	line.mouse_entered.connect(func() -> void: pointed.emit(type))
	line.mouse_exited.connect(func() -> void: pointed.emit(""))
	Tips.attach(line, func() -> Array: return tip(run, type))
	return line


## Tooltip entries for a kind of stop. All numbers come from the rules.
static func tip(run: RunState, type: String) -> Array:
	return Tips.simple(NAMES.get(type, "Stop"), describe(run, type), "ui/node_" + type)


static func describe(run: RunState, type: String) -> String:
	var choices := maxi(1, 3 + int(run.mod("card_choices")))
	match type:
		"combat":
			return "Something hostile. Pays %s scrap and one of %d cards. Sometimes a disk." % [_pay(run, "combat"), choices]
		"elite":
			var text := "Something hostile with a title. Pays %s scrap, one of %d better cards, and a piece of hardware." % [_pay(run, "elite"), choices]
			if run.act <= 3 and not (run.act in run.fragment_acts):
				text += "\nThe first one you beat in each act also has a Key Fragment. You take that or the hardware."
			return text
		"event":
			return "Nobody has documented this address. It could be a person, a problem or a fight."
		"shop":
			return "Sells cards, hardware and disks. Removes one card for %d scrap." % Rewards.removal_price(run)
		"rest":
			return "Repair %d Integrity, patch a card, or remove one. One of the three." % RunFlow.rest_amount(run)
		"cache":
			return "A sealed crate with one piece of hardware in it. Nobody has signed for it."
		"boss":
			return "Pays %s scrap, one of %d rare cards and one of three boss parts. Moving on afterwards repairs %d%% of what you have lost." % [_pay(run, "boss"), choices, roundi(RunFlow.BOSS_HEAL * 100.0)]
	return ""


static func _pay(run: RunState, tier: String) -> String:
	var span: Array = Rewards.SCRAP[tier]
	var more := 1.0 + run.mod("scrap_pct")
	return "%d to %d" % [roundi(span[0] * more), roundi(span[1] * more)]
