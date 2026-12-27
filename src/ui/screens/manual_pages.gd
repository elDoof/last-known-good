class_name ManualPages
extends RefCounted
## What the manual says. Explanations of single words come from the glossary, so they match the tooltips.

const PAGES := [["The job", "Three acts and a way up"], ["Your turn", "Cards and what they cost"], ["Their turn", "They tell you first"], ["Heat", "What fast costs"],
	["RAM and Storage", "Things that stay"], ["Corruption", "Broken, but better"], ["Getting stronger", "What to pick up"], ["Words", "All of them"]]
const WIDE := 880.0
const CARD := 0.86
const SAMPLE := "redline_strike"
const STOPS := [["combat", "A few cards' worth of trouble. Pays scrap and a card."], ["elite", "Trouble with a title. Pays in hardware."],
	["event", "Nobody has documented this address."], ["shop", "Sells things. Also removes a card."],
	["rest", "Repair, patch a card or remove one. Pick one."], ["cache", "One piece of hardware, unguarded."], ["boss", "The end of the act."]]
const INTENTS := [["attack", "Attack. 6x3 is three hits of 6."], ["firewall", "It puts up Firewall."], ["buff", "It gets stronger."], ["debuff", "You get weaker."],
	["junk", "Useless cards for your deck."], ["summon", "It calls for company."], ["heal", "It repairs itself."], ["charge", "Something large, next turn."]]
const TAKINGS := [["ui/deck", "Cards", "After every fight you may add one to your deck. You may also say no. A small deck shows you its best cards more often."],
	["ui/ram", "Hardware", "Works by itself for the rest of the run. Elites, caches and vendors have it."],
	["ui/disk", "Disks", "One use each, on your turn. They do nothing for you after the run."],
	["ui/overclock", "Patches", "A patched card is better for good. Maintenance bays do it, among others."],
	["ui/scrap", "Scrap", "Money. Vendors want it. It is worth a little at the end, but not much."],
	["ui/key_fragment", "Key Fragments", "The first elite in each act has one, in place of its hardware. There are three. Nobody says what they open."]]
## Covered by their own pages, so not repeated under "Words".
const EXPLAINED := ["Integrity", "CPU", "RAM", "Heat", "Overheat", "Overclock", "Firewall", "Storage", "Save", "Load", "Corrupt", "Glitch"]


static func fill(page: int, into: VBoxContainer) -> void:
	match page:
		0: _job(into)
		1: _turn(into)
		2: _their_turn(into)
		3: _heat(into)
		4: _memory(into)
		5: _corruption(into)
		6: _stronger(into)
		7: _words(into)


# --- Pieces ------------------------------------------------------------------------------------------------

static func _text(words: String, wide := WIDE) -> RichTextLabel:
	return UI.rich(words, 24, UI.INK, wide)


static func _entry(icon: String, name: String, words: String, wide: float, size := 44) -> Control:
	var row := UI.row(14)
	var picture := UI.icon_rect(icon, size)
	picture.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	row.add_child(picture)
	var column := UI.column(0)
	if name != "":
		column.add_child(UI.label(name, 23, UI.INK, "bold"))
	column.add_child(UI.rich(words, 21, UI.INK, wide - size - 14))
	column.size_flags_vertical = Control.SIZE_SHRINK_CENTER if name == "" else Control.SIZE_SHRINK_BEGIN
	row.add_child(column)
	return row


static func _grid(columns: int, items: Array, gap := 30) -> GridContainer:
	var grid := GridContainer.new()
	grid.columns = columns
	grid.add_theme_constant_override("h_separation", gap)
	grid.add_theme_constant_override("v_separation", 14)
	for item: Control in items:
		grid.add_child(item)
	return grid


## A key cap or controller button with its name on it.
static func _key(name: String) -> Control:
	var cap := PanelContainer.new()
	cap.add_theme_stylebox_override("panel", BevelBox.make(BevelBox.Look.RAISED, UI.PUTTY_LIGHT, 3.0, Vector2(12, 3)))
	cap.custom_minimum_size.x = 46
	var label := UI.label(name, 22, UI.INK, "mono")
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	cap.add_child(label)
	return cap


static func _card(id: String, is_corrupted := false) -> CardView:
	var view := CardView.make_def(id, false, is_corrupted, CARD)
	view.focus_mode = Control.FOCUS_NONE
	view.show_tips = false
	return view


# --- Pages -------------------------------------------------------------------------------------------------

static func _job(into: VBoxContainer) -> void:
	into.add_child(_text("Something in this building keeps breaking. Go in, find the fault, and put back the last configuration that worked."))
	into.add_child(_text("A run has three acts. Each act is a [b]map[/b] with a boss at the top. You choose the way up, one stop at a time:"))
	into.add_child(_grid(2, STOPS.map(func(stop: Array) -> Control: return _entry("ui/node_" + stop[0], MapLegend.NAMES[stop[0]], stop[1], WIDE * 0.5 - 20))))
	into.add_child(_text("[b]Integrity[/b] is your health. It carries over from fight to fight. At 0 the run ends, and you go back to the last configuration that worked. New cards, hardware and machines turn up as you play, whether you win or not."))


static func _turn(into: VBoxContainer) -> void:
	var row := UI.row(34)
	into.add_child(row)
	row.add_child(_card(SAMPLE))
	var words := UI.column(12)
	words.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(words)
	var wide := WIDE - 320.0 * CARD - 34.0
	for line: String in ["You draw [b]%d cards[/b] and get [b]3 CPU[/b] each turn." % Combat.BASE_DRAW,
			"The number in the corner of a card is what it costs. Unspent CPU is gone at the end of the turn, so spend it.",
			"Drag a card onto its target. Or click it, and then the target. On a controller, pick a card and then the target with %s." % Controls.pad_name(JOY_BUTTON_A),
			"[color=#8E3A2C][b]Exploits[/b][/color] attack. [color=#2F5A66][b]Utilities[/b][/color] do everything else. [color=#2B624C][b]Processes[/b][/color] and [color=#7A5A14][b]peripherals[/b][/color] stay and keep working."]:
		words.add_child(_text(line, wide))
	into.add_child(UI.label("What to press", 26, UI.INK, "bold"))
	var keys: Array = Controls.ACTIONS.keys().map(func(action: String) -> Control:
		var pair := UI.row(12)
		var cap := _key(Controls.key_name(action))
		cap.custom_minimum_size.x = 84
		pair.add_child(cap)
		var name := UI.label(Controls.ACTIONS[action][0], 21)
		name.custom_minimum_size.x = 176
		pair.add_child(name)
		return pair)
	into.add_child(_grid(3, keys, 14))
	into.add_child(_text("All of these can be changed in the control panel."))


static func _their_turn(into: VBoxContainer) -> void:
	into.add_child(_text("Every machine shows what it is going to do next, above its head. The number is what will arrive if you do nothing about it."))
	into.add_child(_grid(2, INTENTS.map(func(pair: Array) -> Control: return _entry("ui/intent_" + pair[0], "", pair[1], WIDE * 0.5 - 20))))
	into.add_child(_entry("ui/firewall", "Firewall", "%s A wall of 8 stops 8 damage. Most of this work is deciding between hitting them and not being hit." % Glossary.TERMS.Firewall, WIDE, 64))
	into.add_child(_text("Point at anything to read what it does. A machine that is about to do nothing is worth pointing at twice."))


static func _heat(into: VBoxContainer) -> void:
	into.add_child(_text("Some of the best cards make [b]Heat[/b]. So does the overclock button."))
	into.add_child(HeatStrip.new())
	into.add_child(_grid(1, [_entry("ui/heat", "Heat", "You cool by 2 at the start of each turn. Cards that vent cool you faster.", WIDE),
		_entry("ui/overclock", "Overclock", Glossary.TERMS.Overclock, WIDE), _entry("ui/integrity", "Overheat", Glossary.TERMS.Overheat, WIDE)]))
	into.add_child(_text("Only the end of the turn counts. You can go over in the middle of it and vent before anybody looks."))


static func _memory(into: VBoxContainer) -> void:
	var racks := UI.row(26)
	racks.alignment = BoxContainer.ALIGNMENT_CENTER
	into.add_child(racks)
	for spec: Array in [["ram", "box_fan", Combat.BASE_RAM], ["storage", SAMPLE, 2]]:
		var rack := SlotRack.make(spec[0])
		var sample := CardInst.create(Content.card(spec[1]), 1)
		sample.charges = int(sample.field("charges"))
		rack.show_cards([sample], spec[2])
		rack.focus_behavior_recursive = Control.FOCUS_BEHAVIOR_DISABLED
		rack.mouse_behavior_recursive = Control.MOUSE_BEHAVIOR_DISABLED
		racks.add_child(rack)
	into.add_child(_grid(1, [
		_entry("ui/type_process", "Processes", "Take up RAM and run every turn until you end them. The earlier one starts, the more it is worth.", WIDE),
		_entry("ui/type_peripheral", "Peripherals", "Take up RAM too, but run on charges. At 0 they eject into your discard pile, so you will see them again.", WIDE),
		_entry("ui/ram", "RAM", "Room for %d, unless something adds to it. Select a task on your turn to end it. That is free." % Combat.BASE_RAM, WIDE),
		_entry("ui/storage", "Storage", "Once per turn, put a card from your hand here. It is still there in the next fight. Taking it out again is free.", WIDE)]))


static func _corruption(into: VBoxContainer) -> void:
	var row := UI.row(26)
	into.add_child(row)
	row.add_child(_card(SAMPLE))
	row.add_child(_card(SAMPLE, true))
	var words := UI.column(12)
	words.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(words)
	var wide := WIDE - 640.0 * CARD - 52.0
	words.add_child(_text("A [b]corrupted[/b] card costs 1 less. Its numbers are 50% higher.", wide))
	words.add_child(_text("Every time you play one, it rolls a [b]Glitch[/b].", wide))
	words.add_child(_text("Six in ten are good news. It says so in the patch notes.", wide))
	var parts: PackedStringArray = Glossary.TERMS.Glitch.split(" Bad: ")
	var columns := []
	for spec: Array in [["ui/check", "Good news", parts[0].get_slice("Good: ", 1)], ["ui/cross", "The other kind", parts[1] if parts.size() > 1 else ""]]:
		columns.append(_entry(spec[0], spec[1], str(spec[2]).left(1).to_upper() + str(spec[2]).substr(1), WIDE * 0.5 - 20))
	into.add_child(_grid(2, columns))


static func _stronger(into: VBoxContainer) -> void:
	into.add_child(_text("You begin every run with ten cards and one part. Everything else is found on the way, and stays behind when it is over."))
	into.add_child(_grid(1, TAKINGS.map(func(item: Array) -> Control: return _entry(item[0], item[1], item[2], WIDE))))


static func _words(into: VBoxContainer) -> void:
	into.add_child(_text("Bold words on cards mean exactly this. Point at a card, and the same notes come up beside it."))
	var words := Glossary.TERMS.keys().filter(func(term: String) -> bool: return not (term in EXPLAINED))
	into.add_child(_grid(2, words.map(func(term: String) -> Control: return _entry(Glossary.icon_for(term) if Glossary.icon_for(term) != "" else "ui/info", term, Glossary.TERMS[term], WIDE * 0.5 - 20, 38))))


## The gauge from the fight, lying on its side.
class HeatStrip extends Control:
	const CELLS := 14
	const SHOWN := 7

	func _init() -> void:
		custom_minimum_size = Vector2(WIDE, 112)
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		var cap := Combat.BASE_HEAT_CAP
		var plate := Rect2(0, 26, minf(size.x, WIDE), 54)
		draw_style_box(BevelBox.make(BevelBox.Look.SUNKEN, UI.GLASS, 4.0), plate)
		var inner := plate.grow(-9)
		var step := inner.size.x / CELLS
		for i in CELLS:
			var hue := UI.AMBER.lerp(UI.ORANGE, clampf(float(i) / cap, 0.0, 1.0)) if i < cap else UI.OXBLOOD.lightened(0.15)
			draw_rect(Rect2(inner.position + Vector2(i * step + 2, 0), Vector2(step - 4, inner.size.y)), hue if i < SHOWN else Color(hue, 0.22))
		var limit := inner.position.x + cap * step
		draw_line(Vector2(limit, 18), Vector2(limit, plate.end.y + 6), UI.INK, 4.0)
		var font := UI.font("bold")
		draw_string(font, Vector2(0, 19), "%d Heat. Warm, and allowed." % SHOWN, HORIZONTAL_ALIGNMENT_LEFT, -1, UI.fs(20), UI.INK)
		draw_string(font, Vector2(0, 19), "Capacity", HORIZONTAL_ALIGNMENT_RIGHT, limit - 8.0, UI.fs(20), UI.INK)
		draw_string(font, Vector2(0, plate.end.y + 24), "End your turn at %d or more, and you Overheat." % cap, HORIZONTAL_ALIGNMENT_RIGHT, plate.end.x, UI.fs(20), UI.OXBLOOD)
