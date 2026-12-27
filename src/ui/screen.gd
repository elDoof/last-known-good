class_name Screen
extends Control
## Base for full-screen views. Main creates one, calls enter(), and frees it when another is shown.


func enter(_data: Dictionary) -> void:
	pass


func leave() -> void:
	pass


func shows_run_bar() -> bool:
	return true


## Where notes from the system appear, as a share of the width. 1 is the top right corner.
func notes_across() -> float:
	return 1.0


## Override when the first focusable control is not the right one for keyboard and controller.
func first_focus() -> Control:
	return find_next_valid_focus()


func grab_first_focus() -> void:
	var control := first_focus()
	if control != null and is_inside_tree():
		control.grab_focus()
