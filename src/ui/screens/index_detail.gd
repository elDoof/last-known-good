class_name IndexDetail
extends RefCounted
## One entry of the card index at full size, with arrows to the next and the previous one.

const SIZE := Vector2(1360, 840)
const CARD_SCALE := 1.0

var _kind := ""
var _ids: Array = []
var _win: OsWindow
var _holder: MarginContainer
var _pager: Pager


static func open(kind: String, ids: Array, id: String) -> OsWindow:
	var out := IndexDetail.new()
	out._kind = kind
	out._ids = ids
	return out._build(maxi(0, ids.find(id)))


func _build(at: int) -> OsWindow:
	_win = Apps.window("RECORD", SIZE, "ui/app_collection")
	_win.set_meta("owner", self)
	_holder = MarginContainer.new()
	_holder.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_win.body.add_child(_holder)
	_pager = Pager.new()
	_pager.set_pages(_ids.size(), at)
	_pager.turned.connect(_show)
	_win.body.add_child(_pager)
	_show(at)
	return _win.open_modal()


func _show(at: int) -> void:
	UI.clear(_holder)
	var id: String = _ids[at]
	_win.title_label.text = "RECORD: %s" % _name_of(id).to_upper()
	match _kind:
		"cards": _holder.add_child(_card(id))
		"hardware": _holder.add_child(_hardware(Content.hardware(id)))
		"disks": _holder.add_child(_disk(Content.disk(id)))
		"enemies": _holder.add_child(EnemyRecord.make(Content.enemy(id)))


func _name_of(id: String) -> String:
	match _kind:
		"cards": return Content.card(id).name
		"hardware": return Content.hardware(id).name
		"disks": return Content.disk(id).name
	return Content.enemy(id).name


## The card as printed, patched and corrupted, side by side, with the words on it explained underneath.
func _card(id: String) -> Control:
	var def := Content.card(id)
	var column := UI.column(12)
	column.alignment = BoxContainer.ALIGNMENT_CENTER
	var row := UI.row(44)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	var versions := [["As sold", false, false]]
	if not def.up.is_empty():
		versions.append(["Patched", true, false])
	if def.type != "junk":
		versions.append(["Corrupted", false, true])
	for version: Array in versions:
		var stack := UI.column(8)
		var view := CardView.make_def(id, version[1], version[2], CARD_SCALE)
		view.show_tips = false
		view.focus_mode = Control.FOCUS_NONE
		stack.add_child(view)
		var caption := UI.label(version[0], 23, UI.INK_SOFT, "bold")
		caption.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		stack.add_child(caption)
		row.add_child(stack)
	column.add_child(row)
	if def.flavor != "":
		column.add_child(_quote(def.flavor))
	column.add_child(_terms(CardInst.create(def, -1)))
	return column


## Up to three of the game's words that are printed on the card.
func _terms(inst: CardInst) -> Control:
	var terms := Glossary.terms_in(CardText.describe(inst))
	if inst.is_task():
		terms.append("Process" if inst.def.type == "process" else "Peripheral")
	var row := UI.row(14)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	for term: String in terms.slice(0, 3):
		var entry := Glossary.entry(term)
		var note := UI.panel("tip")
		note.custom_minimum_size.x = 400
		var line := UI.row(10)
		if entry.icon != "":
			var icon := UI.icon_rect(entry.icon, 30)
			icon.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
			line.add_child(icon)
		line.add_child(UI.rich("[b]%s.[/b] %s" % [entry.title, entry.body], 20, UI.INK, 320))
		note.add_child(line)
		row.add_child(note)
	return row


static func _quote(text: String) -> Label:
	var out := UI.label(text, 24, UI.INK_SOFT, "italic")
	out.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	out.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	return out


func _hardware(def: HardwareDef) -> Control:
	var column := UI.column(18)
	column.alignment = BoxContainer.ALIGNMENT_CENTER
	var place := HardwareInstall._bench()
	HardwareInstall.board(place, def.id, HardwareInstall.SEATED).get_node("power").visible = true
	var view := DioramaView.make(place)
	view.custom_minimum_size = Vector2(0, 420)
	var glass := UI.panel("glass")
	glass.add_child(view)
	column.add_child(glass)
	column.add_child(HardwareInstall.describe(def, 1100.0))
	return column


func _disk(def: DiskDef) -> Control:
	var row := UI.row(50)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_child(UI.icon_rect("disks/" + def.id, 300))
	var words := UI.column(12)
	words.custom_minimum_size.x = 620
	words.alignment = BoxContainer.ALIGNMENT_CENTER
	words.add_child(UI.label(def.name, 44, UI.INK, "heavy"))
	words.add_child(UI.label("%s disk. Single use." % def.rarity.capitalize(), 22, UI.INK_SOFT))
	words.add_child(UI.rich(CardText.describe_disk(def), 28, UI.INK, 600))
	var note := UI.label(def.flavor, 23, UI.INK_SOFT, "italic")
	note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	words.add_child(note)
	row.add_child(words)
	return row
