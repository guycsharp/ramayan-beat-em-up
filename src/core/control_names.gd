## The keys of config/controls.json, or the buttons of config/gamepad.json, in words.
class_name ControlNames
extends RefCounted


static func has_gamepad() -> bool:
	return not Input.get_connected_joypads().is_empty()


static func of_moving(catalog: DefinitionCatalog, with_gamepad := has_gamepad()) -> String:
	if with_gamepad:
		return Texts.of(&"controls.stick")
	var letters := PackedStringArray()
	for action: StringName in [&"move_away", &"move_left", &"move_closer", &"move_right"]:
		letters.append(first_of(catalog.controls, action))
	return " ".join(letters)


static func of_action(
	catalog: DefinitionCatalog, action: StringName, with_gamepad := has_gamepad()
) -> String:
	return Texts.any_of((catalog.gamepad if with_gamepad else catalog.controls)[action])


static func first_of(
	controls: Dictionary[StringName, PackedStringArray], action: StringName
) -> String:
	return controls[action][0] if not controls[action].is_empty() else "-"
