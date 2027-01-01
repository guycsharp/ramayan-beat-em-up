## Plays one cutscene over a level that is standing still: text, camera, and what everyone does.
class_name CutscenePlayer
extends CanvasLayer

signal finished

const BAR_SHARE := 0.11
## How much higher the lower bar is for large text, which needs more lines.
const HIGHER_FOR_LARGE_TEXT := 1.7
const BAR_COLOR := Color("#0b0d18")
const FADE_SECONDS := 0.3
## The speaker's name is a little smaller than what is said.
const SPEAKER_SHARE := 0.9
## The silence after a spoken line.
const BREATH_SECONDS := 0.4
const SPEAKER_COLOR := Color("#ffd166")
const SKIP_SIZE := 20
const TOUCH_SKIP_SIZE := Vector2(190, 84)

var _scene: CutsceneDefinition
var _figures: Dictionary[StringName, StageFigure]
var _camera: SideCamera
var _sounds: SoundPlayer
## Holds the bursts and sparks, and goes with the scene.
var _effects := Node3D.new()
var _step := -1
var _elapsed := 0.0
## How long this step takes: as the scene says, or longer when its text or its voice needs it.
var _seconds := 0.0
var _letters_per_second: float
## Cues of this step that have not begun.
var _waiting: Array[CutsceneCue] = []
var _changes: Array[Change] = []
var _is_over := false
## Nobody fights after this scene.
var _ends_level: bool
var _speaker := Label.new()
var _text := Label.new()


## figures has everyone the cues speak of, already standing in the level.
func _init(
	scene: CutsceneDefinition, figures: Dictionary[StringName, StageFigure],
	camera: SideCamera, sounds: SoundPlayer, skip_hint: String,
	sizes: ScreenSizesDefinition, letters_per_second: float, ends_level := false
) -> void:
	_scene = scene
	_figures = figures
	_camera = camera
	_sounds = sounds
	_ends_level = ends_level
	_letters_per_second = letters_per_second
	_effects.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	for figure: StageFigure in figures.values():
		figure.take_over()
	add_child(_effects)
	_add_bars(lower_share(sizes))
	_add_text(sizes.cutscene_text, lower_share(sizes))
	_add_skip_button(skip_hint, sizes.made_for_touch)


func _ready() -> void:
	_begin_next_step()


func _process(delta: float) -> void:
	advance(delta)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed(&"confirm"):
		get_viewport().set_input_as_handled()
		skip()


func advance(delta: float) -> void:
	if _is_over:
		return
	_elapsed += delta
	for cue: CutsceneCue in _waiting.duplicate():
		if _elapsed >= cue.after_seconds:
			_waiting.erase(cue)
			_begin(cue)
	for change: Change in _changes.duplicate():
		if change.advance(delta):
			_changes.erase(change)
	if _elapsed >= _seconds:
		_begin_next_step()


## Leaves everyone where the scene would have left them.
func skip() -> void:
	if _is_over:
		return
	_finish_changes()
	for cue in _waiting:
		_place(cue)
	for step in _scene.steps.slice(_step + 1):
		for cue in step.cues:
			_place(cue)
	_end()


func _begin_next_step() -> void:
	# Whatever takes longer than its step goes on into the next one.
	for cue in _waiting:
		_begin(cue)
	_step += 1
	if _step >= _scene.steps.size():
		_finish_changes()
		_end()
		return
	_elapsed = 0.0
	var step := _scene.steps[_step]
	_waiting = step.cues.duplicate()
	_speaker.visible = step.speaker != &""
	_speaker.text = (
		Texts.of(CharacterDefinition.name_key_of(step.speaker)) if _speaker.visible else "")
	_text.text = Texts.of(step.text_key) if step.text_key != &"" else ""
	_seconds = maxf(step.seconds, Texts.reading_seconds(_text.text, _letters_per_second))
	if step.text_key != &"":
		_seconds = maxf(_seconds, _sounds.speak(step.text_key) + BREATH_SECONDS)
	if not step.look_at.is_empty():
		var nodes: Array[Node3D] = []
		for who in step.look_at:
			nodes.append(_figures[who].node)
		_camera.look_closer(nodes, step.zoom, step.look_height)


func _end() -> void:
	_is_over = true
	_waiting.clear()
	_sounds.stop_speaking()
	_camera.look_normally()
	for figure: StageFigure in _figures.values():
		figure.give_back(_ends_level)
	finished.emit()


func _begin(cue: CutsceneCue) -> void:
	var figure := _figures[cue.who]
	_changes.append(_start_change(cue))
	if cue.animation != &"":
		figure.play(cue.animation, cue.animation_seconds)
	if cue.burst != "":
		_show_burst(figure, cue)
	if cue.has_sparks:
		var sparks := MagicSparks.new(cue.sparks, 2.0, 40)
		sparks.position = figure.node.position + Vector3(0.0, 0.8, 0.5)
		_effects.add_child(sparks)
	if cue.shakes:
		_camera.shake()
	if cue.sound != &"":
		_sounds.play(cue.sound)


func _place(cue: CutsceneCue) -> void:
	if cue.animation != &"":
		_figures[cue.who].play(cue.animation, cue.animation_seconds)
	_start_change(cue).finish()


func _finish_changes() -> void:
	for change in _changes:
		change.finish()
	_changes.clear()


## Turns and shows them at once, and returns the moving and growing that takes time.
func _start_change(cue: CutsceneCue) -> Change:
	var figure := _figures[cue.who]
	if cue.stand_at != &"":
		figure.node.position = _figures[cue.stand_at].node.position
	if cue.face != &"":
		figure.turn(_direction(figure, cue.face))
	if cue.visibility != &"":
		figure.node.visible = cue.visibility == CutsceneCue.SHOWN
	var to := figure.node.position + cue.move * Vector3(figure.facing, 1.0, 1.0)
	if cue.distance_metres > 0.0 and _figures.has(cue.face):
		to.x = _figures[cue.face].node.position.x - figure.facing * cue.distance_metres
	if to != figure.node.position:
		to = figure.reachable(to)
	return Change.new(
		figure, to, cue.size if cue.size > 0.0 else figure.size(), cue.over_seconds)


func _direction(figure: StageFigure, to: StringName) -> int:
	match to:
		CutsceneCue.LEFT:
			return -1
		CutsceneCue.RIGHT:
			return 1
	return 1 if _figures[to].node.position.x >= figure.node.position.x else -1


func _show_burst(figure: StageFigure, cue: CutsceneCue) -> void:
	var sprite := MagicSprite.new(load(cue.burst) as Texture2D, cue.burst_metres)
	_effects.add_child(sprite)
	var from := Vector3(figure.node.position.x, figure.node.position.y - 0.12, figure.node.position.z + 0.9)
	sprite.burst(from, from)


static func lower_share(sizes: ScreenSizesDefinition) -> float:
	return sizes.cutscene_bar_share * (HIGHER_FOR_LARGE_TEXT if ScreenText.is_large else 1.0)


func _add_bars(lower_share: float) -> void:
	for top: bool in [true, false]:
		var bar := ColorRect.new()
		bar.color = BAR_COLOR
		bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
		bar.anchor_right = 1.0
		bar.anchor_top = 0.0 if top else 1.0 - lower_share
		bar.anchor_bottom = BAR_SHARE if top else 1.0
		add_child(bar)


func _add_text(size: int, lower_share: float) -> void:
	var lines := VBoxContainer.new()
	lines.anchor_left = 0.07
	lines.anchor_right = 0.93
	lines.anchor_top = 1.0 - lower_share
	lines.anchor_bottom = 1.0
	lines.alignment = BoxContainer.ALIGNMENT_CENTER
	lines.add_theme_constant_override("separation", 0)
	ScreenText.style(_speaker, roundi(size * SPEAKER_SHARE))
	_speaker.add_theme_color_override("font_color", SPEAKER_COLOR)
	ScreenText.style(_text, size)
	_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	for label: Label in [_speaker, _text]:
		label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		lines.add_child(label)
	add_child(lines)


## Also for touch. A tap anywhere else does nothing, because it may have been meant for the fight.
func _add_skip_button(hint: String, is_for_touch: bool) -> void:
	var button := MenuStyle.button(hint, TOUCH_SKIP_SIZE) if is_for_touch else Button.new()
	if not is_for_touch:
		button.text = hint
		button.flat = true
		button.add_theme_font_size_override("font_size", SKIP_SIZE)
	button.focus_mode = Control.FOCUS_NONE
	button.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT, Control.PRESET_MODE_MINSIZE, 20)
	button.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	button.pressed.connect(skip)
	var area := SafeArea.new()
	area.add_child(button)
	add_child(area)


## Somebody on their way to another place and size.
class Change:
	var _figure: StageFigure
	var _from: Vector3
	var _to: Vector3
	var _size_from: float
	var _size_to: float
	var _seconds: float
	var _elapsed := 0.0

	func _init(figure: StageFigure, to: Vector3, size: float, seconds: float) -> void:
		_figure = figure
		_from = figure.node.position
		_to = to
		_size_from = figure.size()
		_size_to = size
		_seconds = seconds
		if seconds <= 0.0:
			finish()

	## Returns true once it has arrived.
	func advance(delta: float) -> bool:
		_elapsed += delta
		if _elapsed >= _seconds:
			finish()
			return true
		_show(smoothstep(0.0, 1.0, _elapsed / _seconds))
		return false

	func finish() -> void:
		_elapsed = _seconds
		_show(1.0)

	func _show(share: float) -> void:
		if _from != _to:
			_figure.node.position = _from.lerp(_to, share)
		if _size_from != _size_to:
			_figure.resize(lerpf(_size_from, _size_to, share))
