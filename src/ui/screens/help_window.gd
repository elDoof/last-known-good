class_name HelpWindow
extends RefCounted
## The manual: a list of contents on the left, one printed page on the right.

const SIDE := 330.0

var _contents: VBoxContainer
var _sheet: VBoxContainer
var _pager: Pager


static func open() -> OsWindow:
	return Apps.present(HelpWindow.new()._build(), "help")


func _build() -> OsWindow:
	Content.ensure()
	var win := Apps.window("MANUAL", Vector2(Apps.roomy(1340), 900), "ui/app_help")
	win.set_meta("owner", self)
	var row := UI.row(18)
	row.size_flags_vertical = Control.SIZE_EXPAND_FILL
	win.body.add_child(row)
	var side := UI.column(12)
	side.custom_minimum_size.x = SIDE
	row.add_child(side)
	_contents = UI.column(6)
	side.add_child(_contents)
	side.add_child(UI.spacer())
	side.add_child(UI.rich("The previous manual was removed by Internal Audit. This one is shorter.", 20, UI.INK_SOFT, SIDE - 10))
	var right := UI.column(10)
	right.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(right)
	var paper := UI.panel("paper")
	paper.size_flags_vertical = Control.SIZE_EXPAND_FILL
	right.add_child(paper)
	_sheet = Apps.scroll_column(paper, 14, true)
	_pager = Pager.new()
	_pager.turned.connect(_show)
	right.add_child(_pager)
	_turn_to(0)
	return win


func _show(page: int) -> void:
	Apps.refill(_contents, _fill_contents.bind(page))
	if _contents.get_children().any(func(row: Control) -> bool: return row.has_focus()):
		(_contents.get_child(page) as Control).grab_focus()  # The shoulder buttons take the list along.
	UI.clear(_sheet)
	(_sheet.get_parent().get_parent() as ScrollContainer).scroll_vertical = 0
	var head := UI.row(16)
	head.add_child(UI.label("%d" % (page + 1), 44, UI.ORANGE, "display"))
	var title := UI.label(ManualPages.PAGES[page][0], 40, UI.INK, "display")
	title.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	head.add_child(title)
	_sheet.add_child(head)
	ManualPages.fill(page, _sheet)


func _fill_contents(page: int) -> void:
	for i in ManualPages.PAGES.size():
		var row := UI.row(12)
		var number := UI.label(str(i + 1), 22, UI.INK_SOFT, "mono")
		number.custom_minimum_size.x = 22
		row.add_child(number)
		var words := UI.column(-2)
		words.add_child(UI.label(ManualPages.PAGES[i][0], 23, UI.INK, "bold"))
		words.add_child(UI.label(ManualPages.PAGES[i][1], 19, UI.INK_SOFT))
		row.add_child(words)
		_contents.add_child(Apps.list_button(row, _turn_to.bind(i), i == page))


func _turn_to(page: int) -> void:
	_pager.set_pages(ManualPages.PAGES.size(), page)
	_show(page)
