class_name CertificateFrame
extends RefCounted
## One certificate, full size, in the frame Personnel ordered.

const SHEET := Vector2(860, 590)


static func open(entry: Dictionary) -> OsWindow:
	var win := Apps.window("CERTIFICATE", Vector2(940, 0), "ui/app_certificates")
	var frame := PanelContainer.new()
	frame.add_theme_stylebox_override("panel", BevelBox.make(BevelBox.Look.RAISED, UI.COPPER.darkened(0.35), 6.0, Vector2(18, 18)))
	win.body.add_child(frame)
	var sheet := Control.new()
	sheet.custom_minimum_size = SHEET
	frame.add_child(sheet)
	sheet.add_child(CertificatePaper.make(true, 58.0, Vector2(-128, -150), 16.0))
	var column := UI.column(9)
	column.set_anchors_preset(Control.PRESET_FULL_RECT)
	column.offset_left = 60
	column.offset_right = -60
	column.offset_top = 66
	column.offset_bottom = -44
	sheet.add_child(column)
	for spec: Array in [["LKG/OS", 22, UI.INK_SOFT, "mono"], ["Certificate", 44, UI.INK, "display"], ["Personnel is pleased to confirm that the operator of the night desk was seen to", 22, UI.INK_SOFT, "regular"],
			[_deed(entry.desc), 28, UI.INK, "medium"], ["and is therefore awarded", 22, UI.INK_SOFT, "regular"], [entry.name, 38, UI.SOLDER, "bold"]]:
		column.add_child(_line(spec))
	column.add_child(UI.spacer())
	column.add_child(_signature(entry))
	var row := UI.row()
	row.alignment = BoxContainer.ALIGNMENT_END
	row.add_child(UI.button("Hang it back up", win.close_window, "primary"))
	win.body.add_child(row)
	return win.open_modal()


## "Win 10 runs." reads as "win 10 runs" in the middle of the sentence.
static func _deed(text: String) -> String:
	var first := text.get_slice(". ", 0).trim_suffix(".")
	return first.left(1).to_lower() + first.substr(1)


static func _line(spec: Array) -> Label:
	var out := UI.label(spec[0], spec[1], spec[2], spec[3])
	out.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	out.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	return out


static func _signature(entry: Dictionary) -> Control:
	var row := UI.row(40)
	for pair: Array in [[RunRecord.date_text(Profile.achievements.get(entry.id, "")), "Date"], ["p.p. Personnel", "Signed, in the absence of anybody"]]:
		var block := UI.column(2)
		var written := UI.label(pair[0], 24, UI.INK, "italic")
		block.add_child(written)
		var rule := ColorRect.new()
		rule.color = UI.INK_SOFT
		rule.custom_minimum_size = Vector2(170 if pair[1] == "Date" else 290, 1)
		block.add_child(rule)
		block.add_child(UI.label(pair[1], 19, UI.INK_SOFT))
		row.add_child(block)
	return row
