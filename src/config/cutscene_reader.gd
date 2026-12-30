## Turns one file of config/cutscenes into its definition.
class_name CutsceneReader
extends RefCounted

const ANYWHERE := -1000.0
const DIRECTIONS: Array[StringName] = [CutsceneCue.LEFT, CutsceneCue.RIGHT]
const VISIBILITIES: Array[StringName] = [CutsceneCue.SHOWN, CutsceneCue.HIDDEN]


static func read(id: StringName, reader: FieldReader) -> CutsceneDefinition:
	var scene := CutsceneDefinition.new()
	scene.id = id
	if reader.has("needs_hero"):
		scene.needs_hero = StringName(reader.text("needs_hero"))
	if reader.has("cast"):
		var cast := reader.section("cast")
		for key: String in cast.keys():
			scene.cast[StringName(key)] = _read_member(cast.section(key))
	if reader.has("props"):
		for prop in reader.text_list("props"):
			scene.props.append(StringName(prop))
	for step in reader.sections("steps"):
		scene.steps.append(_read_step(id, step))
	reader.report_unknown_fields()
	return scene


static func _read_member(reader: FieldReader) -> CastMember:
	var member := CastMember.new()
	if reader.has("picture"):
		member.picture = reader.text("picture")
		member.picture_metres = reader.number("picture_metres", 0.1)
	else:
		member.model = StringName(reader.text("model"))
	member.place = _read_place(reader, "at")
	if reader.has("facing"):
		member.facing = -1 if reader.choice("facing", DIRECTIONS) == CutsceneCue.LEFT else 1
	if reader.has("visibility"):
		member.is_shown = reader.choice("visibility", VISIBILITIES) == CutsceneCue.SHOWN
	reader.report_unknown_fields()
	return member


static func _read_step(scene: StringName, reader: FieldReader) -> CutsceneStep:
	var step := CutsceneStep.new()
	step.seconds = reader.number("seconds", 0.1)
	if reader.has("speaker"):
		step.speaker = StringName(reader.text("speaker"))
	if reader.has("line"):
		step.text_key = StringName("cutscenes.%s.%s" % [scene, reader.text("line")])
	if reader.has("look_at"):
		for who in reader.text_list("look_at"):
			step.look_at.append(StringName(who))
	if reader.has("zoom"):
		step.zoom = reader.number("zoom", 0.5, 4.0)
	if reader.has("look_height"):
		step.look_height = reader.number("look_height", ANYWHERE)
	if reader.has("cues"):
		for cue in reader.sections("cues"):
			step.cues.append(_read_cue(cue))
	reader.report_unknown_fields()
	return step


static func _read_cue(reader: FieldReader) -> CutsceneCue:
	var cue := CutsceneCue.new()
	cue.who = StringName(reader.text("who"))
	if reader.has("after_seconds"):
		cue.after_seconds = reader.number("after_seconds")
	if reader.has("over_seconds"):
		cue.over_seconds = reader.number("over_seconds")
	if reader.has("animation"):
		cue.animation = StringName(reader.text("animation"))
	if reader.has("animation_seconds"):
		cue.animation_seconds = reader.number("animation_seconds")
	if reader.has("face"):
		cue.face = StringName(reader.text("face"))
	if reader.has("stand_at"):
		cue.stand_at = StringName(reader.text("stand_at"))
	cue.move = _read_place(reader, "move")
	if reader.has("distance_metres"):
		cue.distance_metres = reader.number("distance_metres")
	if reader.has("size"):
		cue.size = reader.number("size", 0.01)
	if reader.has("visibility"):
		cue.visibility = reader.choice("visibility", VISIBILITIES)
	if reader.has("burst"):
		cue.burst = reader.text("burst")
		cue.burst_metres = reader.number("burst_metres", 0.1)
	if reader.has("sparks"):
		cue.has_sparks = true
		cue.sparks = reader.color("sparks")
	if reader.has("shake"):
		cue.shakes = reader.number("shake") > 0.0
	if reader.has("sound"):
		cue.sound = StringName(reader.text("sound"))
	reader.report_unknown_fields()
	return cue


## Three numbers: along the level, up, and towards the camera.
static func _read_place(reader: FieldReader, key: String) -> Vector3:
	if not reader.has(key):
		return Vector3.ZERO
	var numbers := reader.number_list(key)
	if numbers.size() != 3:
		reader.report(key, "must have three numbers: along the level, up, towards the camera")
		return Vector3.ZERO
	return Vector3(numbers[0], numbers[1], numbers[2])
