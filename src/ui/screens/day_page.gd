class_name DayPage
extends Control
## The top page of a tear-off calendar, with the pages of the days to come underneath and two rings through the lot.

const MONTHS := ["JANUARY", "FEBRUARY", "MARCH", "APRIL", "MAY", "JUNE", "JULY", "AUGUST", "SEPTEMBER", "OCTOBER", "NOVEMBER", "DECEMBER"]
const DAYS := ["SUNDAY", "MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY"]
const HEAD := 76.0
const BELOW := 4       ## Pages that show underneath.
const FOOT := 54.0
const CURL := 34.0

var _date := {}


static func make(date: String) -> DayPage:
	var out := DayPage.new()
	out._date = Time.get_datetime_dict_from_datetime_string(date + "T00:00:00", true)
	out.custom_minimum_size = Vector2(330, 372)
	out.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return out


func _draw() -> void:
	var page := Rect2(4, 16, size.x - 20, size.y - 34)
	draw_rect(Rect2(page.position + Vector2(16, 18), page.size), Color(0.05, 0.04, 0.03, 0.35))
	for i in range(BELOW, 0, -1):
		var under := Rect2(page.position + Vector2(i * 3.0, i * 3.0), page.size)
		draw_rect(under, UI.PAPER.darkened(0.05 * i))
		draw_rect(under, Color(UI.INK, 0.5), false, 1.0)
	_sheet(page)
	draw_rect(Rect2(page.position, Vector2(page.size.x, HEAD)), UI.OXBLOOD)
	_centred("%s %d" % [MONTHS[int(_date.month) - 1], int(_date.year)], "mono", 33, page, HEAD * 0.5 + 12.0, UI.PAPER)
	_centred(str(int(_date.day)), "display", 168, page, HEAD + 168.0, UI.INK)
	_centred(DAYS[int(_date.weekday)], "bold", 30, page, page.size.y - FOOT + 8.0, UI.OXBLOOD if int(_date.weekday) == 0 else UI.INK)
	for x: float in [page.size.x * 0.25, page.size.x * 0.75]:
		_ring(page.position + Vector2(x, 0))


## The page itself; the bottom right corner is already lifting.
func _sheet(page: Rect2) -> void:
	var corner := page.end
	draw_colored_polygon(PackedVector2Array([page.position, Vector2(corner.x, page.position.y), corner - Vector2(0, CURL), corner - Vector2(CURL, 0), Vector2(page.position.x, corner.y)]), UI.PAPER)
	draw_polyline(PackedVector2Array([page.position, Vector2(corner.x, page.position.y), corner - Vector2(0, CURL), corner - Vector2(CURL, 0), Vector2(page.position.x, corner.y), page.position]), UI.INK, 2.0)
	draw_colored_polygon(PackedVector2Array([corner - Vector2(0, CURL), corner - Vector2(CURL, 0), corner - Vector2(CURL * 0.86, CURL * 0.86)]), UI.PUTTY)
	draw_polyline(PackedVector2Array([corner - Vector2(0, CURL), corner - Vector2(CURL * 0.86, CURL * 0.86), corner - Vector2(CURL, 0)]), UI.INK, 1.5)


func _centred(text: String, weight: String, font_size: int, page: Rect2, baseline: float, color: Color) -> void:
	draw_string(UI.font(weight), page.position + Vector2(0, baseline), text, HORIZONTAL_ALIGNMENT_CENTER, page.size.x, font_size, color)


func _ring(at: Vector2) -> void:
	draw_circle(at + Vector2(0, 17), 8.0, UI.INK)
	draw_rect(Rect2(at + Vector2(-5, -15), Vector2(10, 33)), UI.INK)
	draw_rect(Rect2(at + Vector2(-3, -13), Vector2(6, 29)), UI.FROST)
	draw_rect(Rect2(at + Vector2(-3, -13), Vector2(2, 29)), UI.PAPER)
