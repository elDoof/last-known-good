class_name CardOffer
extends HBoxContainer
## A few cards laid out to take one of. Used for loot, and in a window when an event offers cards.

signal picked(index: int, view: CardView)

var views: Array[CardView] = []
var card_scale := 1.0


static func make(offers: Array, scale_factor := 0.78, gap := 34) -> CardOffer:
	var out := CardOffer.new()
	out.card_scale = scale_factor
	out.alignment = BoxContainer.ALIGNMENT_CENTER
	out.add_theme_constant_override("separation", gap)
	for i in offers.size():
		var offer: Dictionary = offers[i]
		Profile.see("cards", offer.id)
		var view := CardView.make_def(offer.id, offer.up, offer.cor, scale_factor)
		view.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		view.pressed.connect(func(v: CardView) -> void: out.picked.emit(i, v))
		view.hovered.connect(func(v: CardView) -> void: v.set_rim(Color(UI.ORANGE, 1.0)))
		view.unhovered.connect(func(v: CardView) -> void: v.set_rim(Color(UI.ORANGE, 0.0)))
		out.add_child(view)
		out.views.append(view)
	return out


## Deals the cards in one after another.
func deal() -> void:
	if Settings.val("reduce_motion"):
		return
	for i in views.size():
		var view := views[i]
		view.modulate.a = 0.0
		var tween := view.create_tween()
		tween.tween_interval(0.07 * i + 0.05)
		tween.tween_callback(func() -> void:
			Audio.play("card_draw")
			view.kick(Vector2(-0.5, 0.35)))
		tween.tween_property(view, "modulate:a", 1.0, 0.06)


func _unhandled_input(event: InputEvent) -> void:
	if not is_visible_in_tree() or OsWindow.covers(self):
		return
	for i in views.size():
		if event.is_action_pressed("card_%d" % (i + 1)):
			get_viewport().set_input_as_handled()
			picked.emit(i, views[i])
			return


## `on_done` receives the index, or -1 for none.
static func open_window(offers: Array, on_done: Callable) -> void:
	var win := OsWindow.make("CHOOSE A CARD", Vector2(1080, 0), "ui/deck", false)
	var offer := CardOffer.make(offers, 0.9)
	win.body.add_child(UI.margin(offer, 30, 24))
	var row := UI.row()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_child(UI.button("Take none", func() -> void:
		win.close_window()
		on_done.call(-1), "quiet"))
	win.body.add_child(row)
	offer.picked.connect(func(index: int, view: CardView) -> void:
		Audio.play("card_pick")
		RunScreen.fly_control(view, "deck")
		win.close_window()
		on_done.call(index))
	win.open_modal(false)
	RunScreen.focus_in_window(null)
	offer.deal()
