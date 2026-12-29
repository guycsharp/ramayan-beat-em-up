## Connects the keys named in config/controls.json to the game's input actions.
class_name InputBindings
extends RefCounted

## Godot's own menu actions, and the game actions whose keys also work for them.
const MENU_ACTIONS: Dictionary[StringName, StringName] = {
	&"ui_up": &"move_away",
	&"ui_down": &"move_closer",
	&"ui_left": &"move_left",
	&"ui_right": &"move_right",
	&"ui_accept": &"confirm",
}


static func apply(controls: Dictionary[StringName, PackedStringArray]) -> void:
	for action in controls:
		if InputMap.has_action(action):
			InputMap.action_erase_events(action)
		else:
			InputMap.add_action(action)
		for key_name in controls[action]:
			var event := InputEventKey.new()
			event.physical_keycode = OS.find_keycode_from_string(key_name)
			InputMap.action_add_event(action, event)
	for menu_action in MENU_ACTIONS:
		for event in InputMap.action_get_events(MENU_ACTIONS[menu_action]):
			if not InputMap.action_has_event(menu_action, event):
				InputMap.action_add_event(menu_action, event)
