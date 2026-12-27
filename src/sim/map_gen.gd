class_name MapGen
extends RefCounted
## Builds one act's network map: 11 rows of up to 6 hosts, then the boss.
## Shape: {"rows": [[{"id","row","col","type","next":[ids],"jx","jy"}]]}. Ids are "row:col".

const ROWS := 11
const COLS := 6
const PATHS := 6
const CACHE_ROW := 6
const REST_ROW := 10
const FIRST_ELITE_ROW := 4
const MIN_ELITES := 3
const BOSS_ID := "boss"
const WEIGHTS := {"combat": 44, "event": 25, "elite": 13, "shop": 8, "rest": 10}
const NO_REPEAT := ["elite", "shop", "rest"]


static func generate(rng: RandomNumberGenerator, extra_elites := 0) -> Dictionary:
	var edges := _walk_paths(rng)
	var nodes := _collect_nodes(edges, rng)
	_assign_types(nodes, rng, MIN_ELITES + extra_elites)
	var rows := []
	for row in ROWS:
		var list := []
		for col in COLS:
			var id := "%d:%d" % [row, col]
			if nodes.has(id):
				list.append(nodes[id])
		rows.append(list)
	return {"rows": rows}


static func _walk_paths(rng: RandomNumberGenerator) -> Dictionary:
	var edges := {}
	var first_start := -1
	for p in PATHS:
		var col := rng.randi_range(0, COLS - 1)
		if p == 1 and col == first_start:
			col = (col + 1 + rng.randi_range(0, COLS - 2)) % COLS
		if p == 0:
			first_start = col
		for row in ROWS - 1:
			var step := col + rng.randi_range(-1, 1)
			step = clampi(step, 0, COLS - 1)
			if _crosses(edges, row, col, step):
				step = col
			var from := "%d:%d" % [row, col]
			var to := "%d:%d" % [row + 1, step]
			if not edges.has(from):
				edges[from] = []
			if not (to in edges[from]):
				edges[from].append(to)
			col = step
	return edges


static func _crosses(edges: Dictionary, row: int, col: int, to: int) -> bool:
	if to == col:
		return false
	var neighbour := "%d:%d" % [row, to]
	return edges.has(neighbour) and ("%d:%d" % [row + 1, col]) in edges[neighbour]


static func _collect_nodes(edges: Dictionary, rng: RandomNumberGenerator) -> Dictionary:
	var ids := {}
	for from: String in edges:
		ids[from] = true
		for to: String in edges[from]:
			ids[to] = true
	var keys := ids.keys()
	keys.sort()
	var nodes := {}
	for id: String in keys:
		var parts := id.split(":")
		var next: Array = edges.get(id, []).duplicate()
		next.sort()
		if int(parts[0]) == ROWS - 1:
			next = [BOSS_ID]
		nodes[id] = {"id": id, "row": int(parts[0]), "col": int(parts[1]), "type": "", "next": next,
			"jx": rng.randf_range(-0.22, 0.22), "jy": rng.randf_range(-0.18, 0.18)}
	return nodes


static func _assign_types(nodes: Dictionary, rng: RandomNumberGenerator, min_elites: int) -> void:
	var parents := {}
	for id: String in nodes:
		for to: String in nodes[id].next:
			if not parents.has(to):
				parents[to] = []
			parents[to].append(id)
	var by_row := nodes.values()
	by_row.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.row * 10 + a.col < b.row * 10 + b.col)
	for entry: Dictionary in by_row:
		entry.type = _fixed_type(entry.row)
	for entry: Dictionary in by_row:
		if entry.type == "":
			entry.type = _roll_type(entry, nodes, parents, rng)
	_ensure(by_row, nodes, parents, "shop", 2, rng)
	_ensure(by_row, nodes, parents, "elite", min_elites, rng)


static func _fixed_type(row: int) -> String:
	match row:
		0: return "combat"
		CACHE_ROW: return "cache"
		REST_ROW: return "rest"
	return ""


static func _allowed(type: String, entry: Dictionary, nodes: Dictionary, parents: Dictionary) -> bool:
	if type in ["elite", "rest"] and entry.row < FIRST_ELITE_ROW:
		return false
	if type == "rest" and entry.row == REST_ROW - 1:
		return false
	if type in NO_REPEAT:
		for id: String in parents.get(entry.id, []) + entry.next:
			if nodes.has(id) and nodes[id].type == type:
				return false
	return true


static func _roll_type(entry: Dictionary, nodes: Dictionary, parents: Dictionary, rng: RandomNumberGenerator) -> String:
	var options := {}
	var total := 0
	for type: String in WEIGHTS:
		if _allowed(type, entry, nodes, parents):
			options[type] = WEIGHTS[type]
			total += int(WEIGHTS[type])
	var r := rng.randi_range(1, total)
	for type: String in options:
		r -= int(options[type])
		if r <= 0:
			return type
	return "combat"


static func _ensure(list: Array, nodes: Dictionary, parents: Dictionary, type: String, wanted: int, rng: RandomNumberGenerator) -> void:
	var have := list.filter(func(e: Dictionary) -> bool: return e.type == type).size()
	var swaps := list.filter(func(e: Dictionary) -> bool: return e.type in ["combat", "event"] and e.row > 0)
	while have < wanted and not swaps.is_empty():
		var entry: Dictionary = swaps.pop_at(rng.randi() % swaps.size())
		if _allowed(type, entry, nodes, parents):
			entry.type = type
			have += 1


static func node_at(map: Dictionary, id: String) -> Dictionary:
	if id == BOSS_ID:
		return {"id": BOSS_ID, "type": "boss", "row": ROWS, "col": 0, "next": []}
	for row: Array in map.get("rows", []):
		for entry: Dictionary in row:
			if entry.id == id:
				return entry
	return {}


static func next_ids(map: Dictionary, id: String) -> Array:
	if id == "":
		return map.rows[0].map(func(e: Dictionary) -> String: return e.id)
	return node_at(map, id).get("next", [])
