class_name FocusRows
extends RefCounted
## Tells arrow keys and the controller how to move along rows and between them. Controls that cannot take
## focus are skipped, so call it again whenever something is sold or used.


static func link(rows: Array) -> void:
	var live := []
	for row: Array in rows:
		var ready := row.filter(func(c: Control) -> bool: return c.focus_mode != Control.FOCUS_NONE and c.is_visible_in_tree())
		if not ready.is_empty():
			live.append(ready)
	for r in live.size():
		for i in live[r].size():
			var at: Control = live[r][i]
			at.focus_neighbor_left = at.get_path_to(live[r][maxi(0, i - 1)])
			at.focus_neighbor_right = at.get_path_to(live[r][mini(live[r].size() - 1, i + 1)])
			at.focus_neighbor_top = at.get_path_to(nearest(live[r - 1], at) if r > 0 else at)
			at.focus_neighbor_bottom = at.get_path_to(nearest(live[r + 1], at) if r < live.size() - 1 else at)


static func nearest(row: Array, to: Control) -> Control:
	var x := to.get_global_rect().get_center().x
	var best: Control = row[0]
	for other: Control in row:
		if absf(other.get_global_rect().get_center().x - x) < absf(best.get_global_rect().get_center().x - x):
			best = other
	return best


## After a choice, keys and controllers move on to the button that confirms it. Up or left leads back to the choice.
static func lead_on(choice: Control, button: Button) -> void:
	button.focus_neighbor_top = button.get_path_to(choice)
	button.focus_neighbor_left = button.focus_neighbor_top
	if Controls.uses_keys:
		button.grab_focus()
