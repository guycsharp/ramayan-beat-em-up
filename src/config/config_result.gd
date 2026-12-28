## The outcome of loading the config folder: definitions, or the reasons they are unusable.
class_name ConfigResult
extends RefCounted

var catalog := DefinitionCatalog.new()
var errors: Array[String] = []


func is_ok() -> bool:
	return errors.is_empty()
