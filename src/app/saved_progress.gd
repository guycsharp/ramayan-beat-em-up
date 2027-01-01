## What the game remembers between runs: how far each way of playing has come, and the settings.
class_name SavedProgress
extends RefCounted

const FILE := "user://progress.json"

## The level the story goes on with. Empty when no story has been begun.
var story_level: StringName
## The same for free play, which has its own progress.
var free_level: StringName
## The warrior last chosen in free play.
var free_hero: StringName
## Whether free play was the last thing played.
var was_free_play := false
## Whether the player has tried the moves in the first level.
var has_practised := false
## The most stars won in each level.
var stars: Dictionary[StringName, int] = {}
## Empty until the player has chosen one.
var language: StringName
## Empty until the player has picked one.
var difficulty: StringName
## From 0 to 1, of the loudness set in config/sounds.json.
var music_volume := 1.0
var effects_volume := 1.0
var voice_volume := 1.0
## Whether a phone may vibrate.
var vibrates := true
var shakes := true
## The keys and the buttons of a gamepad that the player has changed, as in the config files.
var keys: Dictionary[StringName, PackedStringArray] = {}
var buttons: Dictionary[StringName, PackedStringArray] = {}
var has_large_text := false
var touch := TouchChanges.new()

var _file: String


func _init(file := FILE) -> void:
	_file = file


## A missing or damaged file simply means a fresh start.
func load_from_disk() -> void:
	if not FileAccess.file_exists(_file):
		return
	var data: Variant = JSON.parse_string(FileAccess.get_file_as_string(_file))
	if data is not Dictionary:
		return
	story_level = StringName(str(data.get("story_level", "")))
	free_level = StringName(str(data.get("free_level", "")))
	free_hero = StringName(str(data.get("free_hero", "")))
	was_free_play = data.get("was_free_play", false) == true
	has_practised = data.get("has_practised", false) == true
	language = StringName(str(data.get("language", "")))
	difficulty = StringName(str(data.get("difficulty", "")))
	var best: Variant = data.get("stars")
	if best is Dictionary:
		for level: String in best:
			keep_stars(StringName(level), clampi(int(str(best[level])), 0, LevelStars.MOST))
	vibrates = data.get("vibrates", true) == true
	touch.read(data.get("touch"))
	_read_controls(data.get("keys"), keys)
	_read_controls(data.get("buttons"), buttons)
	shakes = data.get("shakes", true) == true
	has_large_text = data.get("has_large_text", false) == true
	music_volume = _share(data.get("music_volume"))
	effects_volume = _share(data.get("effects_volume"))
	voice_volume = _share(data.get("voice_volume"))


func save() -> void:
	var file := FileAccess.open(_file, FileAccess.WRITE)
	if file == null:
		push_warning("The progress could not be saved in %s" % _file)
		return
	file.store_string(JSON.stringify({
		"story_level": story_level, "free_level": free_level, "free_hero": free_hero,
		"was_free_play": was_free_play, "has_practised": has_practised, "language": language, "difficulty": difficulty,
		"stars": stars, "vibrates": vibrates, "touch": touch.to_data(), "keys": keys, "buttons": buttons,
		 "shakes": shakes, "has_large_text": has_large_text,
		 "music_volume": music_volume, "effects_volume": effects_volume,
		"voice_volume": voice_volume,
	}, "  "))


func keep_stars(level: StringName, earned: int) -> void:
	stars[level] = maxi(stars_of(level), earned)


func stars_of(level: StringName) -> int:
	return stars.get(level, 0)


## The level to go on with in the way of playing that was used last. Empty for none.
func last_level() -> StringName:
	return free_level if was_free_play else story_level


func _read_controls(
	value: Variant, controls: Dictionary[StringName, PackedStringArray]
) -> void:
	if value is not Dictionary:
		return
	for action: String in value:
		if value[action] is Array:
			controls[StringName(action)] = PackedStringArray(value[action])


func _share(value: Variant) -> float:
	return clampf(value, 0.0, 1.0) if value is float else 1.0
