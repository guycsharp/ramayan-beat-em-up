## A name and a bar that follow one actor's health.
class_name HealthBar
extends VBoxContainer

const SIZE := Vector2(320, 24)
const FALL_SPEED := 8.0

var _title := Label.new()
var _bar := ProgressBar.new()
var _actor: Actor


func _init(color: Color, alignment: HorizontalAlignment) -> void:
	custom_minimum_size.x = SIZE.x
	ScreenText.style(_title, 22)
	_title.horizontal_alignment = alignment
	add_child(_title)
	_bar.custom_minimum_size = SIZE
	_bar.show_percentage = false
	_bar.step = 0.0
	if alignment == HORIZONTAL_ALIGNMENT_RIGHT:
		_bar.fill_mode = ProgressBar.FILL_END_TO_BEGIN
	_bar.add_theme_stylebox_override("background", BarStyle.box(BarStyle.EMPTY))
	_bar.add_theme_stylebox_override("fill", BarStyle.box(color))
	add_child(_bar)
	hide()


func watch(actor: Actor) -> void:
	if actor == _actor:
		return
	_actor = actor
	_name_it()
	_bar.max_value = actor.health.maximum
	_bar.value = actor.health.current
	show()


func _notification(what: int) -> void:
	if what == NOTIFICATION_TRANSLATION_CHANGED and is_instance_valid(_actor):
		_name_it()


func _name_it() -> void:
	_title.text = _actor.definition.display_name


func _process(delta: float) -> void:
	if is_instance_valid(_actor):
		_bar.value = lerpf(_bar.value, _actor.health.current, 1.0 - exp(-FALL_SPEED * delta))
	else:
		hide()
