## Changes which key or button does what: choose a line, then press the new one.
class_name KeysMenu
extends MenuPage

## The player has pressed a new key or button for an action.
signal pressed(action: StringName, event: InputEvent)

const RESET := &"reset"
const BACK := &"back"
const WIDTH := 760.0
const BUTTON_SIZE := Vector2(330, 54)
const TEXT_SIZE := 21
const ACTIONS: Dictionary[StringName, StringName] = {
	&"move_left": &"controls.left", &"attack": &"controls.attack",
	&"move_right": &"controls.right", &"jump": &"controls.jump",
	&"move_away": &"controls.away", &"dodge": &"controls.dodge",
	&"move_closer": &"controls.closer", &"magic": &"controls.magic",
}

var _catalog: DefinitionCatalog
var _lines: Dictionary[StringName, Button] = {}
## The action that waits for its new key. Empty for none.
var _waiting := &""


func _init(catalog: DefinitionCatalog) -> void:
	super(Texts.of(&"controls.change"), WIDTH)
	_catalog = catalog
	var grid := GridContainer.new()
	grid.columns = 2
	grid.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	grid.add_theme_constant_override("h_separation", 10)
	for action in ACTIONS:
		_lines[action] = _button(action, "")
		grid.add_child(_lines[action])
	for id: StringName in [RESET, BACK]:
		grid.add_child(_button(id, Texts.of(&"controls.reset" if id == RESET else &"menu.back")))
	body.add_child(grid)
	chosen.connect(_wait_for)
	show_keys()


func show_keys() -> void:
	for action in _lines:
		var names := ControlNames.first_of(_catalog.controls, action)
		if ControlNames.has_gamepad():
			names += " / " + ControlNames.first_of(_catalog.gamepad, action)
		_lines[action].text = "%s: %s" % [Texts.of(ACTIONS[action]), names]


func _input(event: InputEvent) -> void:
	if _waiting == &"" or not event.is_pressed() or InputBindings.name_of(event) == "":
		return
	get_viewport().set_input_as_handled()
	var action := _waiting
	_waiting = &""
	if not event.is_action(&"menu"):
		pressed.emit(action, event)
	show_keys()


func _wait_for(choice: StringName) -> void:
	show_keys()
	_waiting = choice if ACTIONS.has(choice) else &""
	if _waiting != &"":
		_lines[_waiting].text = Texts.of(&"controls.press")


func _button(id: StringName, text: String) -> Button:
	var button := MenuStyle.button(text, BUTTON_SIZE, TEXT_SIZE)
	button.pressed.connect(chosen.emit.bind(id))
	_make_choosable(button)
	return button
