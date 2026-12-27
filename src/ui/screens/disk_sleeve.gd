class_name DiskSleeve
extends ShelfGoods
## A single-use disk, label side up, with its shutter at the bottom.

const SIZE := Vector2(122, 118)
const CUT := 12.0
const COLORS := [UI.TEAL, UI.OXBLOOD, UI.SOLDER, UI.GRAPHITE, UI.COPPER, UI.LAVENDER]

var def: DiskDef
var run: RunState


static func make(id: String, for_run: RunState) -> DiskSleeve:
	var out := DiskSleeve.new()
	out.def = Content.disk(id)
	out.run = for_run
	out.custom_minimum_size = SIZE
	out.size = SIZE
	var text := UI.label(out.def.name, PartBox.fit(out.def.name, Vector2(98, 48), 22, 15, "bold"), UI.INK, "bold")
	text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	text.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	text.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	text.add_theme_constant_override("line_spacing", -5)
	text.position = Vector2(12, 32)
	text.size = Vector2(98, 48)
	out.add_child(text)
	var icon := UI.icon_rect("disks/" + id, 24)
	icon.position = Vector2(49, 11)
	icon.size = Vector2(24, 24)
	out.add_child(icon)
	return out


func tip_entries() -> Array:
	var free := run.disk_slots() - run.disks.size()
	var room := "%d of %d drives free." % [free, run.disk_slots()] if free > 0 else "Both drives are full." if run.disk_slots() == 2 else "All %d drives are full." % run.disk_slots()
	var all := explain(def.name, CardText.describe_disk(def), "", "disks/" + def.id)
	all[0]["flavor"] = "One use, in a fight. " + room
	return all


func _draw() -> void:
	var color: Color = UI.tone(COLORS[absi(hash(def.id)) % COLORS.size()])
	var shape := PackedVector2Array([Vector2.ZERO, Vector2(SIZE.x - CUT, 0), Vector2(SIZE.x, CUT), SIZE, Vector2(0, SIZE.y)])
	var shadow := PackedVector2Array()
	for point in shape:
		shadow.append(point + Vector2(5, 6))
	draw_colored_polygon(shadow, Color(0, 0, 0, 0.35))
	draw_colored_polygon(shape, color)
	draw_line(Vector2(2, 2), Vector2(SIZE.x - CUT, 2), color.lightened(0.4), 2.0)
	draw_line(Vector2(2, 2), Vector2(2, SIZE.y), color.lightened(0.25), 2.0)
	var label := Rect2(9, 8, SIZE.x - 18, 74)
	draw_rect(label, UI.tone(UI.PAPER))
	draw_rect(Rect2(label.position, Vector2(label.size.x, 3)), color.lightened(0.1))
	draw_rect(label, Color(UI.INK, 0.6), false, 1.0)
	var shutter := Rect2(28, SIZE.y - 29, 66, 29)
	draw_rect(shutter, UI.tone(UI.FROST))
	draw_rect(Rect2(shutter.position + Vector2(40, 5), Vector2(13, 19)), color.darkened(0.55))
	draw_line(shutter.position, Vector2(shutter.end.x, shutter.position.y), Color.WHITE, 1.0)
	draw_rect(shutter, Color(UI.INK, 0.7), false, 1.0)
	var outline := shape.duplicate()
	outline.append(Vector2.ZERO)
	draw_polyline(outline, UI.INK, 2.0)
	draw_ring(Rect2(Vector2.ZERO, SIZE))
