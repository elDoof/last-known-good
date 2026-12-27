class_name CardDef
extends Def

@export var char := "shared"
@export var type := "exploit"
@export var rarity := "common"
@export var cost := 1
@export var target := "none"
@export var ops: Array = []
@export var keywords: Array = []
@export var up: Dictionary = {}
@export var text := ""

# Tasks (processes and peripherals).
@export var size := 1
@export var charges := 0
@export var triggers: Array = []
@export var mods: Array = []
@export var on_end: Array = []

# Zone effects.
@export var stored: Array = []
@export var drawn: Array = []
@export var held: Array = []
