class_name EnemyDef
extends Def

@export var region := ""
@export var tier := "normal"
@export var hp: Array = [10, 10]
@export var moves: Dictionary = {}
@export var ai: Dictionary = {}
@export var triggers: Array = []
@export var start: Array = []
@export var phases: Array = []
@export_multiline var intro := ""
@export_multiline var desc := ""
