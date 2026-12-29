## What the game remembers between runs: how far the story has come, and the player's settings.
class_name SavedProgress
extends RefCounted

const FILE := "user://progress.json"

## The level the story goes on with. Empty when no story has been begun.
var story_level: StringName
## Empty until the player has picked one.
var difficulty: StringName
var is_sound_on := true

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
	difficulty = StringName(str(data.get("difficulty", "")))
	is_sound_on = data.get("is_sound_on", true) != false


func save() -> void:
	var file := FileAccess.open(_file, FileAccess.WRITE)
	if file == null:
		push_warning("The progress could not be saved in %s" % _file)
		return
	file.store_string(JSON.stringify({
		"story_level": story_level, "difficulty": difficulty, "is_sound_on": is_sound_on,
	}, "  "))
