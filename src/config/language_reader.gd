## Turns one file of config/languages into its definition.
class_name LanguageReader
extends RefCounted


static func read(id: StringName, reader: FieldReader) -> LanguageDefinition:
	var language := LanguageDefinition.new()
	language.id = id
	language.name = reader.text("name")
	language.english_name = reader.text("english_name")
	if reader.has("font"):
		language.font = reader.text("font")
	_collect(reader.section("texts"), "", language.texts)
	reader.report_unknown_fields()
	return language


## Groups inside groups become one key, such as "levels.patala.name".
static func _collect(
	reader: FieldReader, path: String, into: Dictionary[StringName, String]
) -> void:
	for key: String in reader.keys():
		if reader.is_section(key):
			_collect(reader.section(key), path + key + ".", into)
		else:
			into[StringName(path + key)] = reader.text(key)
