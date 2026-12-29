## Rules shared by every character, as described in config/balance.json.
class_name BalanceDefinition
extends RefCounted

## How much health one fruit gives back.
var fruit_health: float
var minimum_damage: float
var combo_window_seconds: float
var hit_pause_seconds: float
var hurt_seconds: float
## Nobody can hit a hero again this soon after a hit, so that a crowd cannot pin one down.
var hero_safe_seconds: float
var knocked_down_seconds: float
var get_up_seconds: float
var dead_seconds: float
var gravity: float
var depth_speed_factor: float
var magic := MagicRules.new()
var difficulty: Dictionary[StringName, DifficultyDefinition] = {}
