## What a controller may know about the fight. Positions are (along the level, depth).
class_name Surroundings
extends RefCounted

var position: Vector2
## How far this character's next attack reaches, along the level and in depth.
var reach: Vector2
var has_target := false
var target_position: Vector2
var target_can_be_hit := false
## The walkable range: x along the level, y in depth.
var bounds: Rect2
var ally_positions: Array[Vector2] = []
