class_name FocusRing
extends RefCounted
## Lets arrow keys and the controller select a control that is only there to be read, so that its tooltip opens.


static func attach(control: Control) -> void:
	var frame := BevelBox.make(BevelBox.Look.FOCUS, UI.PUTTY)
	control.focus_mode = Control.FOCUS_ALL
	control.draw.connect(func() -> void:
		if control.has_focus(true):  # Not after a click: a mouse needs no frame.
			control.draw_style_box(frame, Rect2(Vector2.ZERO, control.size)))
	control.focus_entered.connect(control.queue_redraw)
	control.focus_exited.connect(control.queue_redraw)
