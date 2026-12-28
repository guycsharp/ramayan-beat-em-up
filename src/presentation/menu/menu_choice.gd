## One line of a menu.
class_name MenuChoice
extends RefCounted

var id: StringName
var label: String
var description: String


func _init(choice_id: StringName, text: String, explanation := "") -> void:
	id = choice_id
	label = text
	description = explanation
