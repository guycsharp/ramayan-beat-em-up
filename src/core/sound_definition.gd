## The files behind every sound and piece of music, as described in config/sounds.json.
class_name SoundDefinition
extends RefCounted

const SWING := &"swing"
const LAUNCH := &"launch"
const GRAB := &"grab"
const RALLY := &"rally"
const SHOCKWAVE := &"shockwave"
const JUMP := &"jump"
const DEFEAT := &"defeat"
const BOSS := &"boss"
const FURY := &"fury"
const YIELD := &"yield"
const FRUIT := &"fruit"
const GO := &"go"
const VICTORY := &"victory"
const FALLEN := &"fallen"
const MENU_MOVE := &"menu_move"
const MENU_CHOOSE := &"menu_choose"
const MAGIC_BEGIN := &"magic_begin"
## Every one of these must be in the file, and also one for each damage type (see hit_with).
const NEEDED: Array[StringName] = [
	SWING, LAUNCH, GRAB, RALLY, SHOCKWAVE, JUMP, DEFEAT, BOSS, FURY, YIELD, FRUIT, GO, VICTORY,
	FALLEN, MENU_MOVE, MENU_CHOOSE, MAGIC_BEGIN,
]

## From 0 to 1.
var effects_volume := 1.0
var music_volume := 1.0
var voice_volume := 1.0
## Where the spoken lines are, with {language} and {line} in the place of both.
var voices := ""
var menu_music: StringName
var boss_music: StringName
var music: Dictionary[StringName, String] = {}
## Several files for one effect are taken in turn, so that it does not sound the same every time.
var effects: Dictionary[StringName, PackedStringArray] = {}


## The file with a line of a scene. It need not exist: the scene then only shows the text.
func voice_file(language: StringName, text_key: StringName) -> String:
	var line := text_key.trim_prefix("cutscenes.").replace(".", "_")
	return voices.format({"language": language, "line": line})


static func hit_with(damage_type: StringName) -> StringName:
	return StringName("hit_%s" % damage_type)
