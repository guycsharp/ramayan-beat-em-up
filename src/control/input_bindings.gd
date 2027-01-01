## Connects the keys of config/controls.json and the buttons of config/gamepad.json to the game's input actions.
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


## What the buttons are called in config/gamepad.json.
const BUTTONS: Dictionary[String, JoyButton] = {
	"A": JOY_BUTTON_A,
	"B": JOY_BUTTON_B,
	"X": JOY_BUTTON_X,
	"Y": JOY_BUTTON_Y,
	"LB": JOY_BUTTON_LEFT_SHOULDER,
	"RB": JOY_BUTTON_RIGHT_SHOULDER,
	"Back": JOY_BUTTON_BACK,
	"Start": JOY_BUTTON_START,
	"D-pad left": JOY_BUTTON_DPAD_LEFT,
	"D-pad right": JOY_BUTTON_DPAD_RIGHT,
	"D-pad up": JOY_BUTTON_DPAD_UP,
	"D-pad down": JOY_BUTTON_DPAD_DOWN,
}

## Chooses in the menus, whatever it does in a fight.
const CHOOSE := JOY_BUTTON_A

## The left stick always moves.
const STICK: Dictionary[StringName, Vector2] = {
	&"move_left": Vector2.LEFT,
	&"move_right": Vector2.RIGHT,
	&"move_away": Vector2.UP,
	&"move_closer": Vector2.DOWN,
}


static func apply(
	controls: Dictionary[StringName, PackedStringArray],
	gamepad: Dictionary[StringName, PackedStringArray]
) -> void:
	for action in controls:
		if InputMap.has_action(action):
			InputMap.action_erase_events(action)
		else:
			InputMap.add_action(action)
		for key_name in controls[action]:
			var event := InputEventKey.new()
			event.physical_keycode = OS.find_keycode_from_string(key_name)
			InputMap.action_add_event(action, event)
		for button_name in gamepad[action]:
			var event := InputEventJoypadButton.new()
			event.button_index = BUTTONS[button_name]
			InputMap.action_add_event(action, event)
	for action in STICK:
		var event := InputEventJoypadMotion.new()
		event.axis = JOY_AXIS_LEFT_X if STICK[action].x != 0.0 else JOY_AXIS_LEFT_Y
		event.axis_value = STICK[action].x + STICK[action].y
		InputMap.action_add_event(action, event)
	var choose := InputEventJoypadButton.new()
	choose.button_index = CHOOSE
	if not InputMap.action_has_event(&"ui_accept", choose):
		InputMap.action_add_event(&"ui_accept", choose)
	for menu_action in MENU_ACTIONS:
		for event in InputMap.action_get_events(MENU_ACTIONS[menu_action]):
			if not InputMap.action_has_event(menu_action, event):
				InputMap.action_add_event(menu_action, event)


static func is_known(name: String) -> bool:
	return BUTTONS.has(name) or OS.find_keycode_from_string(name) != KEY_NONE


## What a key or button is called in the config files. Empty for anything else.
static func name_of(event: InputEvent) -> String:
	if event is InputEventKey:
		return OS.get_keycode_string((event as InputEventKey).physical_keycode)
	if event is InputEventJoypadButton:
		var name: Variant = BUTTONS.find_key((event as InputEventJoypadButton).button_index)
		return name if name != null else ""
	return ""
