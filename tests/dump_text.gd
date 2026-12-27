extends Node
## Prints the rules text of all content, for proofreading. Run tests/dump_text.tscn.


func _ready() -> void:
	Content.ensure()
	for def: CardDef in Content.cards.values():
		for up: bool in [false, true]:
			var text := CardText.describe(CardInst.create(def, 1, up)).replace("\n", " / ")
			print("%s|%s%s|%s|%s|%s" % [def.char, def.name, "+" if up else "", def.type, CardInst.create(def, 1, up).base_cost(), text])
	for def: HardwareDef in Content.hardware_defs.values():
		print("HW|%s|%s|%s" % [def.name, def.rarity, CardText.describe_hardware(def).replace("\n", " / ")])
	for def: DiskDef in Content.disks.values():
		print("DISK|%s|%s|%s" % [def.name, def.rarity, CardText.describe_disk(def)])
	get_tree().quit()
