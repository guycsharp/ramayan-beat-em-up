## Every definition the game knows, looked up by id. Filled in by src/config.
class_name DefinitionCatalog
extends RefCounted

var balance := BalanceDefinition.new()
var game := GameDefinition.new()
var sounds := SoundDefinition.new()
var characters: Dictionary[StringName, CharacterDefinition] = {}
var attacks: Dictionary[StringName, AttackDefinition] = {}
var magic: Dictionary[StringName, MagicDefinition] = {}
var models: Dictionary[StringName, ModelDefinition] = {}
var levels: Dictionary[StringName, LevelDefinition] = {}
var cutscenes: Dictionary[StringName, CutsceneDefinition] = {}
var lighting: Dictionary[StringName, LightingDefinition] = {}
var languages: Dictionary[StringName, LanguageDefinition] = {}
## Level ids in the order they are played.
var campaign: Array[StringName] = []
## Input action to the names of the keys that trigger it.
var controls: Dictionary[StringName, PackedStringArray] = {}
## The same for the buttons of a gamepad.
var gamepad: Dictionary[StringName, PackedStringArray] = {}


func attacks_named(ids: Array[StringName]) -> Array[AttackDefinition]:
	var result: Array[AttackDefinition] = []
	for attack_id in ids:
		result.append(attacks[attack_id])
	return result


func magic_for(character: CharacterDefinition) -> Array[MagicDefinition]:
	var result: Array[MagicDefinition] = []
	for magic_id in character.magic:
		result.append(magic[magic_id])
	return result
