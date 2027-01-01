## Gives an action another key or button than the one in the config files.
class_name KeyChanges
extends RefCounted

## The menus must stay usable, whatever the player changes.
const KEPT: Array[StringName] = [&"confirm", &"menu"]
const RELOAD_KEY := "F5"


## Puts it in the first place. An action that used it gets the old one instead. Returns false for a
## key that cannot be taken.
static func change(
	controls: Dictionary[StringName, PackedStringArray], action: StringName, key: String
) -> bool:
	if key in ["", RELOAD_KEY] or KEPT.any(
			func(kept: StringName) -> bool: return key in controls[kept]):
		return false
	var old := controls[action][0] if not controls[action].is_empty() else ""
	for other in controls:
		var place := controls[other].find(key)
		if place >= 0:
			var names := controls[other].duplicate()
			names.remove_at(place)
			if other != action and old != "":
				names.insert(place, old)
			controls[other] = names
			if other == action:
				names.insert(0, key)
				controls[other] = names
				return true
	var own := controls[action].duplicate()
	if not own.is_empty():
		own.remove_at(0)
	own.insert(0, key)
	controls[action] = own
	return true


## Leaves out what does not exist, because the changes come from a file that may be damaged.
static func restore(
	controls: Dictionary[StringName, PackedStringArray],
	changes: Dictionary[StringName, PackedStringArray]
) -> void:
	for action in changes:
		if controls.has(action) and Array(changes[action]).all(InputBindings.is_known):
			controls[action] = changes[action]
