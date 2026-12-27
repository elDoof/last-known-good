class_name RegionCard
extends PanelContainer
## Where you are: the region's name, the rule that applies in its fights, and the first impression it makes.

const TITLE_MAX := 50
const TITLE_MIN := 26


static func make(run: RunState, width: float, with_story := true) -> RegionCard:
	var out := RegionCard.new()
	out.add_theme_stylebox_override("panel", LkgTheme.box("paper"))
	out.set_meta("ui_panel", "paper")
	var inner := width - 40.0
	var region := Content.region(run.region)
	var story: Dictionary = Content.story.get("regions", {}).get(run.region, {})
	var col := UI.column(6)
	col.custom_minimum_size.x = inner
	col.add_child(UI.label("ACT %d%s" % [mini(run.act, 3), ", LOOP %d" % (run.loop + 1) if run.loop > 0 else ""], 22, UI.INK_SOFT, "mono"))
	for line: String in _title_lines(str(region.get("name", ""))):
		col.add_child(_title(line, inner))
	if story.has("subtitle"):
		col.add_child(UI.rich("[i]%s.[/i]" % story.subtitle, 21, UI.INK_SOFT, inner))
	col.add_child(UI.spacer(4))
	col.add_child(_rule(region, inner))
	if with_story and story.has("arrive"):
		var arrive: Array = story.arrive
		col.add_child(UI.spacer(4))
		col.add_child(UI.rich(arrive[absi(run.seed_value + run.act) % arrive.size()], 21, UI.INK, inner))
	out.add_child(col)
	return out


## "THE COOLING CHAMBERS" reads better as three short lines than as one tiny one.
static func _title_lines(name: String) -> Array:
	var out: Array[String] = []
	for word in name.split(" "):
		if not out.is_empty() and out[-1] != "THE" and out[-1].length() + word.length() < 11:
			out[-1] += " " + word
		else:
			out.append(word)
	return out


static func _title(line: String, width: float) -> Label:
	var px := TITLE_MAX if line != "THE" else TITLE_MIN
	while px > TITLE_MIN and UI.font("display").get_string_size(line, HORIZONTAL_ALIGNMENT_LEFT, -1, UI.fs(px)).x > width:
		px -= 1
	var out := UI.label(line, px, UI.INK, "display")
	out.add_theme_constant_override("line_spacing", -8)
	return out


static func _rule(region: Dictionary, width: float) -> Control:
	var box := PanelContainer.new()
	box.add_theme_stylebox_override("panel", BevelBox.make(BevelBox.Look.FLAT, UI.INK, 0.0, Vector2(14, 10)))
	var col := UI.column(2)
	col.add_child(UI.label(str(region.get("rule", "")), 24, UI.AMBER, "bold"))
	col.add_child(UI.rich(str(region.get("rule_text", "")), 21, UI.PUTTY_LIGHT, width - 28.0))
	box.add_child(col)
	return box
