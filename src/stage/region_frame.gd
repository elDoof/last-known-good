class_name RegionFrame
extends Node3D
## The out-of-focus foreground: pieces that hang on the left, right and top edge of the picture, whatever its shape.
## Anything tall enough to cover a machine is pushed outwards until the whole line of units is clear of it, so a narrow
## picture such as 16:10 loses the tall pieces and keeps the low ones.

const DISTANCE := 5.0  ## From the lens.
const TOP_BAR := 0.88  ## Share of the half height left free under the top bar.
const UNITS_LEFT := BattleStage.PLAYER_X - 0.95
const UNITS_RIGHT := BattleStage.ENEMY_RIGHT + 0.45
const LOW_LINE := -0.42  ## Pieces that stay below this (metres at DISTANCE from the middle of the picture) cover no unit.
const SLICE := 0.1  ## Depth of the slices in which only the point that reaches in furthest is kept.

var _pieces: Array[Dictionary] = []  ## node, side (-1 left, 1 right, 0 top) and reach: [depth, metres inwards] points.


func adopt(piece: MeshInstance3D, material: Material) -> void:
	piece.material_override = material
	piece.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	piece.owner = null
	piece.reparent(self, false)
	var side: int = {"near_L": -1, "near_R": 1}.get(str(piece.name).left(6), 0)
	_pieces.append({"node": piece, "side": side, "reach": _reach_of(piece.mesh, side) if side != 0 else []})


## The outline of a piece as far as it matters: per slice of depth, how far it reaches into the picture above LOW_LINE.
static func _reach_of(mesh: Mesh, side: int) -> Array:
	var slices := {}
	for surface in mesh.get_surface_count():
		for v: Vector3 in mesh.surface_get_arrays(surface)[Mesh.ARRAY_VERTEX]:
			if v.y * DISTANCE / (DISTANCE - v.z) > LOW_LINE:
				var key := roundi(v.z / SLICE)
				slices[key] = maxf(slices.get(key, -INF), -v.x * side)
	return slices.keys().map(func(key: int) -> Array: return [DISTANCE - key * SLICE, slices[key]])


## Metres a piece has to move outwards so that nothing of it comes closer to the middle than clear.
static func _push(reach: Array, half: float, clear: float) -> float:
	var out := 0.0
	for point: Array in reach:
		out = maxf(out, clear * float(point[0]) / DISTANCE + float(point[1]) - half)
	return out


## home and aim are the camera's position and target, aspect the width of the picture over its height.
func hang(home: Vector3, aim: Vector3, fov: float, aspect: float) -> void:
	look_at_from_position(home, aim)
	var tall := DISTANCE * tan(deg_to_rad(fov) * 0.5)
	var half := tall * aspect
	for piece in _pieces:
		var side: int = piece.side
		if side == 0:
			(piece.node as Node3D).position = Vector3(0, tall * TOP_BAR, -DISTANCE)
			continue
		var edge_of_units := (UNITS_RIGHT - home.x) if side > 0 else (home.x - UNITS_LEFT)
		var clear := minf(half, edge_of_units * DISTANCE / home.z)
		(piece.node as Node3D).position = Vector3(side * (half + _push(piece.reach, half, clear)), 0, -DISTANCE)
