## Large text in the middle of the screen: the level's name, winning and losing.
class_name Banner
extends CanvasLayer

const FADE_SECONDS := 0.4
const TOP := 170
const TITLE_SIZE := 72
const STAR_SIZE := 64.0
## Longer texts go on in a second line.
const SUBTITLE_WIDTH := 1060.0
## Below the feet of the fighters, for text that is shown while the fight goes on.
const ABOVE_BOTTOM := 150
const TITLE_SIZE_IN_FIGHT := 46
## How much higher the word GO stands when there are buttons below it.
const GO_LIFT := 120.0

var _title := Label.new()
var _subtitle := Label.new()
var _go := GoSign.new()
var _center := VBoxContainer.new()
var _center_fade: Tween


func _init() -> void:
	_center.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_center.grow_horizontal = Control.GROW_DIRECTION_BOTH
	for label: Label in [_title, _subtitle]:
		label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		_center.add_child(label)
	ScreenText.style(_subtitle, 28)
	_subtitle.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_subtitle.custom_minimum_size.x = SUBTITLE_WIDTH
	_center.hide()
	add_child(_center)
	_go.set_anchors_and_offsets_preset(
		Control.PRESET_CENTER_RIGHT, Control.PRESET_MODE_MINSIZE, 40)
	_go.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	var area := SafeArea.new()
	area.add_child(_go)
	add_child(area)


## Shows the text for a while, or until something else is shown when seconds is 0.
func announce(title: String, subtitle: String, seconds := 0.0) -> void:
	_place(0.0, TOP, TITLE_SIZE)
	_show(title, subtitle, seconds)


## Under the last words of a won level.
func show_stars(earned: int) -> void:
	_center.add_child(StarRow.new(earned, STAR_SIZE))


func announce_in_fight(title: String, subtitle: String, seconds: float) -> void:
	_place(1.0, -ABOVE_BOTTOM, TITLE_SIZE_IN_FIGHT)
	_show(title, subtitle, seconds)


## anchor is 0 for the top of the screen and 1 for the bottom.
func _place(anchor: float, offset: float, title_size: int) -> void:
	ScreenText.style(_title, title_size)
	_center.anchor_top = anchor
	_center.anchor_bottom = anchor
	_center.offset_top = offset
	_center.offset_bottom = offset


func _show(title: String, subtitle: String, seconds: float) -> void:
	if _center_fade != null:
		_center_fade.kill()
	_title.text = title
	_subtitle.text = subtitle
	_center.modulate.a = 0.0
	_center.show()
	_center_fade = create_tween()
	_center_fade.tween_property(_center, "modulate:a", 1.0, FADE_SECONDS)
	if seconds > 0.0:
		_center_fade.tween_interval(seconds)
		_center_fade.tween_property(_center, "modulate:a", 0.0, FADE_SECONDS)


## For a screen with controls on it. Call it once.
func keep_clear_of_thumbs() -> void:
	_go.offset_top -= GO_LIFT
	_go.offset_bottom -= GO_LIFT


func show_go() -> void:
	_go.appear()


func hide_go() -> void:
	_go.disappear()
