## One language, as described in config/languages. The name of its file is its code, such as "hi".
class_name LanguageDefinition
extends RefCounted

## Every word the game needs is in this one. The project settings name it as the fallback too.
const FALLBACK := &"en"

var id: StringName
## What the language calls itself.
var name: String
## Puts the languages in order, and helps whoever cannot read their letters.
var english_name: String
## Needed only for letters that the game's own fonts do not have.
var font := ""
## The words by their key, such as "menu.back".
var texts: Dictionary[StringName, String] = {}


## The names in braces that the words have places for.
func places_in(key: StringName) -> PackedStringArray:
	var result := PackedStringArray()
	for found in RegEx.create_from_string("\\{\\w+\\}").search_all(texts[key]):
		result.append(found.get_string())
	result.sort()
	return result
