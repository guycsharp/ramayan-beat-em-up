## Gives the languages of the config files to Godot, and changes between them.
class_name Languages
extends RefCounted

## The fonts of the texts and of the titles. Letters they do not have come from the languages' own.
const FONTS: Array[String] = [
	"res://assets/fonts/Mukta-SemiBold.ttf", "res://assets/fonts/YatraOne-Regular.ttf",
]

var _languages: Dictionary[StringName, LanguageDefinition] = {}
## Kept here, because a font forgets where to look for letters when nobody holds it.
var _fonts: Array[Font] = []


## Also used after the files have been edited.
func use(languages: Dictionary[StringName, LanguageDefinition]) -> void:
	TranslationServer.clear()
	_languages = languages
	var fallbacks: Array[Font] = []
	for language: LanguageDefinition in languages.values():
		var translation := Translation.new()
		translation.locale = language.id
		for key in language.texts:
			translation.add_message(key, language.texts[key])
		TranslationServer.add_translation(translation)
		if language.font != "":
			fallbacks.append(load(language.font) as Font)
	_fonts.clear()
	for file in FONTS:
		var font := load(file) as Font
		font.fallbacks = fallbacks
		_fonts.append(font)


func has(id: StringName) -> bool:
	return _languages.has(id)


func speak(id: StringName) -> void:
	TranslationServer.set_locale(id)


## The language of the computer or phone, or English when the game does not have it.
func of_device() -> StringName:
	var id := StringName(OS.get_locale_language())
	return id if has(id) else LanguageDefinition.FALLBACK
