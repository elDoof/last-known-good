class_name MapLayout
extends RefCounted
## Where things sit on a network map sheet, how its wires run, and how each region's sheet is made.

const WIDTH := 1160.0
const ROW_GAP := 158.0
const TOP := 456.0
const BOTTOM := 274.0
const COL_FIRST := 150.0
const COL_GAP := 172.0
const JITTER := Vector2(74, 60)
const NODE := 84.0
const ENTRANCE := 106.0  ## Height of the way in, from the bottom of the sheet.
const START := "start"

## route: how wires run. plate: what a stop looks like. wire/live: colours at rest and when open to you.
const STYLES := {
	"motherboard": {"sheet": "pcb", "paper": "#1B5140", "ink": "#D9E2C6", "wire": "#6E9A6C", "live": "#F0D79A", "edge": "#12382C", "width": 7.0, "route": "trace", "plate": "chip", "desk": "#FFF4E6", "top": "wood_bench"},
	"junkyard": {"sheet": "cardboard", "paper": "#B98F5F", "ink": "#3B2A1C", "wire": "#6A5140", "live": "#F2EAD6", "edge": "#2A2018", "width": 9.0, "route": "cable", "plate": "sticker", "desk": "#B9A79A", "top": "rust"},
	"cooling": {"sheet": "frost", "paper": "#D3DEDD", "ink": "#3E5C66", "wire": "#8FA9B0", "live": "#2F6D80", "edge": "#4B6670", "width": 13.0, "route": "pipe", "plate": "gauge", "desk": "#64757C", "top": "painted_metal_scratched"},
	"blackmarket": {"sheet": "paper_crumpled", "paper": "#5C4231", "ink": "#E3CDA2", "wire": "#A98556", "live": "#F6E8C8", "edge": "#1F150E", "width": 4.5, "route": "string", "plate": "tag", "desk": "#4A3A32", "top": "tarp"},
	"deadinternet": {"paper": "#D9D2DC", "ink": "#5A5173", "wire": "#A79FB9", "live": "#5B4FA0", "edge": "#EFEAF0", "width": 5.0, "route": "link", "plate": "page", "desk": "#7C7490", "top": "cloth"},
	"mainframe": {"sheet": "dark_steel", "paper": "#232422", "ink": "#C9C2AE", "wire": "#6B675C", "live": "#F5EFDC", "edge": "#0E0E0D", "width": 9.0, "route": "patch", "plate": "module", "desk": "#A8A294", "top": "concrete"},
}


static func style(region: String) -> Dictionary:
	return STYLES.get(region, STYLES.motherboard)


static func height() -> float:
	return TOP + ROW_GAP * (MapGen.ROWS - 1) + BOTTOM


static func point(map: Dictionary, id: String) -> Vector2:
	if id == START or id == "":
		return Vector2(WIDTH * 0.5, height() - ENTRANCE)
	if id == MapGen.BOSS_ID:
		return Vector2(WIDTH * 0.5, 170)
	var node := MapGen.node_at(map, id)
	return Vector2(COL_FIRST + COL_GAP * int(node.col) + float(node.jx) * JITTER.x,
		TOP + ROW_GAP * (MapGen.ROWS - 1 - int(node.row)) + float(node.jy) * JITTER.y)


## Every wire on the sheet: [{from, to, path}]. "start" is where you came in.
static func wires(map: Dictionary, region: String) -> Array:
	var out := []
	for id: String in MapGen.next_ids(map, ""):
		out.append({"from": START, "to": id, "path": path(map, region, START, id)})
	for row: Array in map.rows:
		for node: Dictionary in row:
			for to: String in node.next:
				out.append({"from": node.id, "to": to, "path": path(map, region, node.id, to)})
	return out


static func path(map: Dictionary, region: String, from: String, to: String) -> PackedVector2Array:
	var a := point(map, from)
	var b := point(map, to)
	# Wires leaving or meeting at one stop spread out a little, so each can be followed.
	var lean := clampf((b.x - a.x) / COL_GAP, -2.5, 2.5)
	a += Vector2(lean * (12.0 if from != START else 26.0), -NODE * 0.5 + 6.0 if from != START else -22.0)
	b += Vector2(-lean * 12.0, NODE * 0.5 - 6.0) if to != MapGen.BOSS_ID else Vector2(-lean * 58.0, 142.0)
	match str(style(region).route):
		"trace", "pipe", "link":
			var stub := minf(20.0, (a.y - b.y) * 0.24)
			return PackedVector2Array([a, a - Vector2(0, stub), b + Vector2(0, stub), b])
		"string": return PackedVector2Array([a, b])
	return _hang(a, b, 0.62 if style(region).route == "patch" else 0.46, hash(from + to) % 3 - 1)


static func _hang(a: Vector2, b: Vector2, slack: float, side: int) -> PackedVector2Array:
	var out := PackedVector2Array()
	var reach := (a.y - b.y) * slack
	var sway := Vector2(side * 16.0, 0)
	for i in 19:
		out.append(a.bezier_interpolate(a - Vector2(0, reach) + sway, b + Vector2(0, reach) + sway, b, i / 18.0))
	return out


static func along(points: PackedVector2Array, t: float) -> Vector2:
	var total := 0.0
	for i in points.size() - 1:
		total += points[i].distance_to(points[i + 1])
	var left := total * clampf(t, 0.0, 1.0)
	for i in points.size() - 1:
		var step := points[i].distance_to(points[i + 1])
		if left <= step:
			return points[i].lerp(points[i + 1], left / maxf(step, 0.001))
		left -= step
	return points[points.size() - 1]


## Ids of everything that can still be visited from `id`, itself included.
static func ahead(map: Dictionary, id: String) -> Dictionary:
	var seen := {id if id != "" else START: true}
	var queue := [id]
	while not queue.is_empty():
		for next: String in MapGen.next_ids(map, queue.pop_front()):
			if not seen.has(next):
				seen[next] = true
				queue.append(next)
	return seen
