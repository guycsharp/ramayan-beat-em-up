## What a character wants to do this tick. Player input and enemy AI both produce this.
class_name Intent
extends RefCounted

## x is along the level (right is positive), y is depth (towards the camera is positive).
var move := Vector2.ZERO
## Direction to face, or 0 to face the way it moves.
var look := 0.0
var jump := false
var attack := false
## Whether the button is down, also after the moment it was pressed.
var attack_held := false
var dodge := false
var magic := false
