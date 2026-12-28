## One move, as described in config/attacks.
class_name AttackDefinition
extends RefCounted

const MELEE := &"melee"
const PROJECTILE := &"projectile"
const RALLY := &"rally"
const GRAB := &"grab"
const STAGGER := &"stagger"
const KNOCK_DOWN := &"knock_down"

var id: StringName
var animation: StringName
var delivery: StringName
var damage: float
var damage_type: StringName
var duration_seconds: float
var hit_from_seconds: float
var hit_to_seconds: float
var reach_metres: float
var depth_metres: float
var knockback_metres: float
var reaction: StringName
## Metres per second. Only used by projectiles, like the scene that shows one.
var projectile_speed := 0.0
var projectile_scene := ""
## How much faster allies become, and for how long. Only used by a rally.
var speed_factor := 1.0
var lasts_seconds := 0.0
## What follows a grab, counted from the end of it. Only used by a grab.
var throw_animation: StringName
var throw_seconds := 0.0
var lifted_at_seconds := 0.0
var release_at_seconds := 0.0
