## What the game says, in the language the player has chosen. The words are in config/languages.
class_name Texts
extends RefCounted


## values fills the places in braces, such as {name}. Words that a language does not have yet are
## given in English.
static func of(key: StringName, values := {}) -> String:
	return String(TranslationServer.translate(key)).format(values)


## Empty when no language has these words.
static func if_any(key: StringName) -> String:
	var text := of(key)
	return text if text != key else ""


## How long somebody needs to read it. Signs that belong to the letter before them, as in Hindi and
## Tamil, are not counted.
static func reading_seconds(text: String, letters_per_second: float) -> float:
	var letters := TextServerManager.get_primary_interface().string_get_character_breaks(text)
	return letters.size() / letters_per_second


## For names of keys, such as "Enter or Space".
static func any_of(names: PackedStringArray) -> String:
	return (" %s " % of(&"controls.or")).join(names)
