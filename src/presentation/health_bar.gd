## A name and a bar that follow one actor's health.
class_name HealthBar
extends VBoxContainer

const SIZE := Vector2(320, 24)
const FALL_SPEED := 8.0
const LOW_COLOR := Color("#ff7a2e")
const PULSES_PER_SECOND := 1.2

var _title := Label.new()
var _bar := ProgressBar.new()
var _actor: Actor
var _fill: StyleBoxFlat
var _color: Color
## The bar pulses for someone with this share of their health or less.
var _low_share: float


func _init(color: Color, alignment: HorizontalAlignment, low_share := 0.0) -> void:
	_color = color
	_low_share = low_share
	_fill = BarStyle.box(color)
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
	_bar.add_theme_stylebox_override("fill", _fill)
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


func is_low() -> bool:
	var health := _actor.health
	return health.is_alive() and health.current <= health.maximum * _low_share


func _notification(what: int) -> void:
	if what == NOTIFICATION_TRANSLATION_CHANGED and is_instance_valid(_actor):
		_name_it()


func _name_it() -> void:
	_title.text = _actor.definition.display_name


func _process(delta: float) -> void:
	if is_instance_valid(_actor):
		_bar.value = lerpf(_bar.value, _actor.health.current, 1.0 - exp(-FALL_SPEED * delta))
		_show_whether_low()
	else:
		hide()


func _show_whether_low() -> void:
	var is_low_now := is_low()
	_fill.bg_color = LOW_COLOR if is_low_now else _color
	var wave := 0.5 + 0.5 * cos(Time.get_ticks_msec() / 1000.0 * TAU * PULSES_PER_SECOND)
	_bar.modulate.a = lerpf(0.5, 1.0, wave) if is_low_now else 1.0
