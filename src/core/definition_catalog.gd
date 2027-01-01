## Every definition the game knows, looked up by id. Filled in by src/config.
class_name DefinitionCatalog
extends RefCounted

## The kinds of device that have a section of their own in some config files.
const COMPUTER := &"computer"
const PHONE := &"phone"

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
var touch_layout := TouchLayoutDefinition.new()
## Kind of device, computer or phone, to how the game is drawn on it.
var graphics: Dictionary[StringName, GraphicsDefinition] = {}
## The same for the size of its buttons and text.
var screen_sizes: Dictionary[StringName, ScreenSizesDefinition] = {}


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
