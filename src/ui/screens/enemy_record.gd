class_name EnemyRecord
extends RefCounted
## What is known about a machine: the model on a stand, its description and its habits.


static func make(def: EnemyDef) -> Control:
	var row := UI.row(26)
	var glass := UI.panel("glass")
	glass.custom_minimum_size.x = 580
	glass.add_child(_stand(def))
	row.add_child(glass)
	var side := UI.column(8)
	side.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	side.add_child(UI.label(def.name, 42, UI.INK, "heavy"))
	var facts := UI.row(16)
	facts.add_child(UI.icon_rect("ui/integrity", 28))
	facts.add_child(UI.label(_range(def.hp), 24, UI.INK, "bold"))
	facts.add_child(UI.label("%s, %s" % [str(Content.regions.get(def.region, {}).get("name", "")).capitalize(), def.tier], 22, UI.INK_SOFT))
	side.add_child(facts)
	side.add_child(UI.rich("[i]%s[/i]" % def.desc, 23, UI.INK_SOFT))
	side.add_child(UI.label("Habits", 26, UI.INK, "bold"))
	var paper := UI.panel("paper")
	paper.size_flags_vertical = Control.SIZE_EXPAND_FILL
	side.add_child(paper)
	var list := Apps.scroll_column(paper, 12, true)
	for id: String in def.moves:
		list.add_child(_move(def.moves[id]))
	row.add_child(side)
	return row


static func _range(hp: Array) -> String:
	return str(hp[0]) if hp.size() < 2 or hp[0] == hp[1] else "%d to %d" % [hp[0], hp[1]]


static func _move(move: Dictionary) -> Control:
	var row := UI.row(14)
	var icon := UI.icon_rect(EnemyHabits.icon(move.get("ops", [])), 34)
	icon.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	row.add_child(icon)
	var words := UI.column(0)
	words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	words.add_child(UI.label(str(move.get("name", "Something")), 23, UI.INK, "bold"))
	var facts := EnemyHabits.facts(move.get("ops", []))
	if facts != "":
		words.add_child(UI.rich(facts, 21, UI.INK_SOFT))
	if move.get("say", "") != "":
		words.add_child(UI.rich("[i]\"%s\"[/i]" % move.say, 21, UI.TEAL.darkened(0.35)))
	row.add_child(words)
	return row


## A plinth under a lamp. The model turns slowly.
static func _stand(def: EnemyDef) -> DioramaView:
	var d := Diorama.new()
	d.parallax = false
	d.light({"sky": "#15130F", "ambient": ["#A79C86", 0.5], "key": ["#FFE3B8", 2.4, Vector3(-42, 36, 0)],
		"rim": ["#7FA8B5", 2.6, Vector3(-18, 205, 0)], "fog": ["#1C1914", 0.01], "env": def.region if def.region != "secret" else "mainframe"})
	var rig := ModelRig.create("enemies", def.id, false)
	var wide := maxf(rig.width * 0.62, 0.8)
	d.cyl(wide + 0.25, 0.16, Vector3(0, -0.08, 0), "graphite")
	d.ring(wide + 0.27, 0.05, Vector3(0, -0.01, 0), "orange")
	d.cyl(wide + 3.2, 0.1, Vector3(0, -0.21, 0), "putty_dark")
	d.add_child(rig)
	d.animate(func(t: float) -> void: rig.rotation.y = sin(t * 0.45) * 0.55)
	var reach := maxf(rig.height, rig.width * 0.95)
	d.look_from(Vector3(0, rig.height * 0.62 + 0.5, reach * 2.3 + 1.6), Vector3(0, rig.height * 0.47, 0), 30.0)
	return DioramaView.make(d)
