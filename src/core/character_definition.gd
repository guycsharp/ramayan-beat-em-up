## One hero, enemy or boss, as described in config/characters.
class_name CharacterDefinition
extends RefCounted

const HEROES := &"heroes"
const ENEMIES := &"enemies"

var id: StringName
var display_name: String
var team: StringName
var model: StringName
var max_health: float
var walk_speed: float
var jump_height: float
var power: float
## Only every one of this many hits makes the character flinch. 1 means every hit does.
var hits_to_stagger: int
## Damage type to the share of that damage which is ignored, from 0 to 1.
var resistances: Dictionary[StringName, float] = {}
var combo: Array[StringName] = []
## The powers this character can call on, used in turn. Empty for no magic.
var magic: Array[StringName] = []
var controller_type: StringName
## Extra numbers for this type of controller, such as how often it attacks.
var controller_settings: Dictionary[StringName, float] = {}
