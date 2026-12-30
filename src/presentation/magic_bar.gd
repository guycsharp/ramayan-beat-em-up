## Shows how much magic the hero has gathered, and says when it can be used.
class_name MagicBar
extends HBoxContainer

const SIZE := Vector2(210, 16)
const FILL_SPEED := 8.0
const GATHERING := Color("#4aa8f0")
const READY := Color("#ffc933")

var _bar := ProgressBar.new()
var _ready_text := Label.new()
var _fill := BarStyle.box(GATHERING)
var _hero: Actor


func _init() -> void:
	add_theme_constant_override("separation", 10)
	_bar.custom_minimum_size = SIZE
	_bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_bar.show_percentage = false
	_bar.step = 0.0
	_bar.max_value = 1.0
	_bar.add_theme_stylebox_override("background", BarStyle.box(BarStyle.EMPTY))
	_bar.add_theme_stylebox_override("fill", _fill)
	add_child(_bar)
	ScreenText.style(_ready_text, 20)
	_ready_text.text = Texts.of(&"fight.magic_ready")
	# Fades instead of hiding, so that the bar never moves.
	_ready_text.modulate.a = 0.0
	add_child(_ready_text)
	hide()


func watch(hero: Actor) -> void:
	_hero = hero
	visible = hero.magic.has_magic()
	_bar.value = hero.magic.share()


func _notification(what: int) -> void:
	if what == NOTIFICATION_TRANSLATION_CHANGED:
		_ready_text.text = Texts.of(&"fight.magic_ready")


func _process(delta: float) -> void:
	if not is_instance_valid(_hero):
		hide()
		return
	_bar.value = lerpf(_bar.value, _hero.magic.share(), 1.0 - exp(-FILL_SPEED * delta))
	var is_ready := _hero.magic.is_ready()
	_fill.bg_color = READY if is_ready else GATHERING
	var pulse := 0.75 + 0.25 * sin(Time.get_ticks_msec() / 1000.0 * 6.0)
	_ready_text.modulate.a = pulse if is_ready else 0.0
