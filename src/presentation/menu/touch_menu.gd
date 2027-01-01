## Changes the size and the places of the touch buttons. Only on a phone.
class_name TouchMenu
extends MenuPage

const SIZE := &"size"
const LEFT_HANDED := &"left_handed"
const MOVE := &"move"
const RESET := &"reset"
const WIDTH := 640.0
const BUTTON_WIDTH := 460.0
const SIZE_NAMES: Dictionary[float, StringName] = {
	0.85: &"touch.small", 1.0: &"touch.medium", 1.2: &"touch.large",
}

## The player has changed something.
signal changed

var _sizes: ScreenSizesDefinition
var _layout: TouchLayoutDefinition
var _size: Button
var _left_handed: Button


func _init(sizes: ScreenSizesDefinition, layout: TouchLayoutDefinition) -> void:
	super(Texts.of(&"touch.title"), WIDTH)
	_sizes = sizes
	_layout = layout
	_size = _add_button(SIZE)
	_left_handed = _add_button(LEFT_HANDED)
	_add_button(MOVE).text = Texts.of(&"touch.move")
	_add_button(RESET).text = Texts.of(&"touch.reset")
	_show_choices()
	chosen.connect(_on_chosen)


func _show_choices() -> void:
	_size.text = Texts.of(
		&"touch.size", {"size": Texts.of(SIZE_NAMES[_layout.changes.size_share])})
	_left_handed.text = Texts.of(&"touch.left_handed", {"state": Texts.of(
		&"settings.on" if _layout.changes.is_left_handed else &"settings.off")})


func _on_chosen(choice: StringName) -> void:
	if choice == MOVE:
		_arrange()
		return
	if choice == SIZE:
		_layout.changes.next_size()
	elif choice == LEFT_HANDED:
		_layout.changes.is_left_handed = not _layout.changes.is_left_handed
	elif choice == RESET:
		_layout.changes.reset()
	_show_choices()
	changed.emit()


func _arrange() -> void:
	var arranger := TouchArranger.new(_layout)
	arranger.layer = layer + 1
	arranger.done.connect(func() -> void:
		arranger.queue_free()
		changed.emit())
	add_child(arranger)


func _add_button(id: StringName) -> Button:
	var button := MenuStyle.button("", Vector2(BUTTON_WIDTH, _sizes.low_button_height))
	button.pressed.connect(chosen.emit.bind(id))
	_make_choosable(button)
	body.add_child(button)
	return button
