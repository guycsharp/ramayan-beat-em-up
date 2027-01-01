## Where a phone's controls are drawn and how they look, as described in config/touch_controls.json.
class_name TouchLayoutDefinition
extends RefCounted

var button_color: Color
var edge_color: Color
var held_color: Color
var text_size: int
## Distance from the lower left corner to the place where the stick rests.
var stick_from_corner: Vector2
var stick_radius: float
var knob_radius: float
## The stick does nothing within this share of its radius.
var dead_share: float
## A finger in this share of the screen, from the left, moves the stick.
var stick_screen_share: float
var buttons: Array[TouchButtonDefinition] = []
var pause_from_top: float
var pause_radius: float
## How long the phone vibrates when the hero is hit, and when the ground shakes.
var hit_milliseconds: int
var shake_milliseconds: int
