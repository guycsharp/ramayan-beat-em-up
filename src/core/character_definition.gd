## One hero, enemy or boss, as described in config/characters.
class_name CharacterDefinition
extends RefCounted

const HEROES := &"heroes"
const ENEMIES := &"enemies"
const DIE := &"die"
const YIELD := &"yield"
const FLEE := &"flee"
const SURRENDER := &"surrender"

var id: StringName
var display_name: String:
	get: return Texts.of(name_key())
## One line about a hero, for the menu.
var about: String:
	get: return Texts.of(about_key())
## The hero's picture in the menu. Empty for everyone else.
var portrait := ""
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
## The attack that follows when the button is held, and the one in the air. Empty for none.
var heavy_attack := &""
var jump_attack := &""
## The powers this character can call on, used in turn. Empty for no magic.
var magic: Array[StringName] = []
## Null for someone who fights the same way to the end.
var fury: FuryDefinition
## How far a long body, such as an elephant's, sticks out in front and behind. It can be hit there.
var body_metres := 0.0
## Farther than this from an opponent only the shadow can be seen. 0 for someone always in sight.
var unseen_beyond_metres := 0.0
## Whether a beaten one dies, kneels and gives up, runs away, or first gives up and then runs.
var on_defeat := DIE
var controller_type: StringName
## Extra numbers for this type of controller, such as how often it attacks.
var controller_settings: Dictionary[StringName, float] = {}


## Also for someone who only speaks in cutscenes and has no file in config/characters.
static func name_key_of(character: StringName) -> StringName:
	return StringName("characters.%s.name" % character)


func name_key() -> StringName:
	return name_key_of(id)


func about_key() -> StringName:
	return StringName("characters.%s.about" % id)
