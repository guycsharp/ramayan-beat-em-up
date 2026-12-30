## Reads one JSON object field by field and records every problem it finds.
##
## A missing or wrong field returns a harmless value, so one pass can report all
## the mistakes in a file. Nothing is used when there are errors.
class_name FieldReader
extends RefCounted

var _data: Dictionary
var _file: String
var _path: String
var _errors: Array[String]
var _known: Dictionary[String, bool] = {}


func _init(data: Dictionary, file: String, errors: Array[String], path := "") -> void:
	_data = data
	_file = file
	_errors = errors
	_path = path


func keys() -> Array:
	return _data.keys()


## Whether an optional field is there.
func has(key: String) -> bool:
	return _data.has(key)


## Whether a field is a group in { }.
func is_section(key: String) -> bool:
	return _data.get(key) is Dictionary


func text(key: String) -> String:
	var value: Variant = _required(key)
	if value == null:
		return ""
	if value is not String or value == "":
		report(key, "must be text")
		return ""
	return value


func choice(key: String, choices: Array[StringName]) -> StringName:
	var value := StringName(text(key))
	if value != &"" and value not in choices:
		report(key, "is \"%s\", but the choices are: %s" % [value, ", ".join(choices)])
	return value


func number(key: String, minimum := 0.0, maximum := INF) -> float:
	var value: Variant = _required(key)
	if value == null:
		return minimum
	if value is not float:
		report(key, "must be a number")
		return minimum
	if value < minimum or value > maximum:
		var limit := "at least %s" % minimum
		if maximum != INF:
			limit = "from %s to %s" % [minimum, maximum]
		report(key, "is %s, but must be %s" % [value, limit])
		return minimum
	return value


func flag(key: String) -> bool:
	var value: Variant = _required(key)
	if value == null:
		return false
	if value is not bool:
		report(key, "must be true or false")
		return false
	return value


func color(key: String) -> Color:
	var value := text(key)
	if value != "" and not Color.html_is_valid(value):
		report(key, "must be a colour such as \"#f5b81f\"")
		return Color.WHITE
	return Color(value) if value != "" else Color.WHITE


func text_list(key: String) -> PackedStringArray:
	var result := PackedStringArray()
	var value: Variant = _required(key)
	if value == null:
		return result
	if value is not Array:
		report(key, "must be a list")
		return result
	for item: Variant in value:
		if item is String:
			result.append(item)
		else:
			report(key, "must contain only text")
	return result


func number_list(key: String) -> PackedFloat32Array:
	var result := PackedFloat32Array()
	var value: Variant = _required(key)
	if value == null:
		return result
	if value is not Array:
		report(key, "must be a list")
		return result
	for item: Variant in value:
		if item is float:
			result.append(item)
		else:
			report(key, "must contain only numbers")
	return result


func section(key: String) -> FieldReader:
	var value: Variant = _required(key)
	if value != null and value is not Dictionary:
		report(key, "must be a group in { }")
	var data: Dictionary = value if value is Dictionary else {}
	return FieldReader.new(data, _file, _errors, _full_path(key))


## For a list of groups, such as the waves in a level.
func sections(key: String) -> Array[FieldReader]:
	var result: Array[FieldReader] = []
	var value: Variant = _required(key)
	if value == null:
		return result
	if value is not Array:
		report(key, "must be a list")
		return result
	for index: int in value.size():
		var item_name := "%s[%d]" % [key, index + 1]
		if value[index] is Dictionary:
			result.append(FieldReader.new(value[index], _file, _errors, _full_path(item_name)))
		else:
			report(item_name, "must be a group in { }")
	return result


## Call last. A field nobody read is usually a typo.
func report_unknown_fields() -> void:
	for key: String in _data:
		if not _known.has(key):
			report(key, "is not a known field")


func report(key: String, problem: String) -> void:
	_errors.append("%s: %s %s" % [_file, _full_path(key), problem])


func _required(key: String) -> Variant:
	_known[key] = true
	if not _data.has(key):
		report(key, "is missing")
		return null
	if _data[key] == null:
		report(key, "is empty")
	return _data[key]


func _full_path(key: String) -> String:
	return key if _path == "" else "%s.%s" % [_path, key]
