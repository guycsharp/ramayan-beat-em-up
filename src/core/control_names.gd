## The keys of config/controls.json in words.
class_name ControlNames
extends RefCounted


static func of_moving(controls: Dictionary[StringName, PackedStringArray]) -> String:
	var letters := PackedStringArray()
	for action: StringName in [&"move_away", &"move_left", &"move_closer", &"move_right"]:
		letters.append(controls[action][0] if not controls[action].is_empty() else "-")
	return " ".join(letters)


static func of_action(
	controls: Dictionary[StringName, PackedStringArray], action: StringName
) -> String:
	return Texts.any_of(controls[action])
