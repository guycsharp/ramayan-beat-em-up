## Shows the controls while playing, or the mistakes found in the config files.
class_name MessageOverlay
extends CanvasLayer

var _hint := Label.new()
var _problems := Label.new()
var _panel := PanelContainer.new()


func _init() -> void:
	ScreenText.style(_hint, 20)
	_hint.set_anchors_and_offsets_preset(
		Control.PRESET_BOTTOM_LEFT, Control.PRESET_MODE_MINSIZE, 20)
	_hint.grow_vertical = Control.GROW_DIRECTION_BEGIN
	var area := SafeArea.new()
	area.add_child(_hint)
	add_child(area)
	_panel.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 60)
	ScreenText.style(_problems, 18)
	_problems.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_problems.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_panel.add_child(_problems)
	_panel.hide()
	add_child(_panel)


func show_controls(controls: Dictionary[StringName, PackedStringArray], development: bool) -> void:
	var move: Array[String] = []
	for action: StringName in [&"move_away", &"move_left", &"move_closer", &"move_right"]:
		move.append(controls[action][0] if not controls[action].is_empty() else "-")
	_hint.text = "Move: %s    Jump: %s    Attack: %s    Magic: %s    Menu: %s" % [
		" ".join(move), " or ".join(controls[&"jump"]), " or ".join(controls[&"attack"]),
		" or ".join(controls[&"magic"]), " or ".join(controls[&"menu"])]
	if development:
		_hint.text += "    Reload config: F5"
	_hint.visible = not TouchControls.are_needed()
	_panel.hide()


func show_problems(problems: Array[String]) -> void:
	_problems.text = "Please fix these config files, then press F5:\n\n" + "\n".join(problems)
	_panel.show()
