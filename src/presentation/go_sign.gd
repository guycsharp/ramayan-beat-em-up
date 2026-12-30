## A painted arrow with a silk banner that says the way is open, and flies a little to the right.
class_name GoSign
extends Control

const PICTURE := preload("res://assets/ui/signs/go.png")
const WIDTH := 460.0
## Where the plain middle of the banner is in the picture, as shares of its size.
const CLOTH := Rect2(0.235, 0.14, 0.43, 0.58)
const LARGEST_TEXT := 46
const SMALLEST_TEXT := 20
const TEXT_COLOR := Color("#6b1022")
const TEXT_EDGE := Color("#ffe9b0")
const NUDGE := 26.0
const NUDGE_SECONDS := 0.45
const NUDGES := 4
const FADE_SECONDS := 0.3

var _sign := Control.new()
var _text := Label.new()
var _flight: Tween


func _init() -> void:
	custom_minimum_size = Vector2(WIDTH, WIDTH * PICTURE.get_height() / PICTURE.get_width())
	size = custom_minimum_size
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var arrow := TextureRect.new()
	arrow.texture = PICTURE
	arrow.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	arrow.size = size
	arrow.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_sign.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_sign.add_child(arrow)
	_text.add_theme_font_override("font", MenuStyle.TITLE_FONT)
	_text.add_theme_color_override("font_color", TEXT_COLOR)
	_text.add_theme_color_override("font_outline_color", TEXT_EDGE)
	_text.add_theme_constant_override("outline_size", 6)
	_text.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_text.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_text.clip_text = true
	_text.position = CLOTH.position * size
	_text.size = CLOTH.size * size
	_sign.add_child(_text)
	add_child(_sign)
	hide()


func appear() -> void:
	disappear()
	_write(Texts.of(&"fight.go"))
	_sign.position.x = -NUDGE
	modulate.a = 0.0
	show()
	_flight = create_tween()
	_flight.tween_property(self, "modulate:a", 1.0, FADE_SECONDS)
	for nudge in NUDGES:
		_flight.tween_property(_sign, "position:x", 0.0, NUDGE_SECONDS).set_trans(Tween.TRANS_SINE)
		_flight.tween_property(_sign, "position:x", -NUDGE, NUDGE_SECONDS).set_trans(Tween.TRANS_SINE)
	_flight.tween_property(self, "modulate:a", 0.0, FADE_SECONDS)
	_flight.tween_callback(hide)


func disappear() -> void:
	if _flight != null:
		_flight.kill()
	hide()


## As large as the cloth allows, because the word is longer in some languages.
func _write(word: String) -> void:
	_text.text = word
	var text_size := LARGEST_TEXT
	while text_size > SMALLEST_TEXT and MenuStyle.TITLE_FONT.get_string_size(
			word, HORIZONTAL_ALIGNMENT_LEFT, -1, text_size).x > _text.size.x:
		text_size -= 2
	_text.add_theme_font_size_override("font_size", text_size)
