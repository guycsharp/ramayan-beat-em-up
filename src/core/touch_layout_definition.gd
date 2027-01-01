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
var changes := TouchChanges.new()


func radius_of(button: TouchButtonDefinition) -> float:
	return button.radius * changes.size_share


func stick_size() -> float:
	return stick_radius * changes.size_share


## The middle of a button on a screen of this size. It never leaves the screen.
func place_of(button: TouchButtonDefinition, screen: Vector2) -> Vector2:
	var from: Vector2 = changes.moved.get(button.action, button.from_corner)
	var edge := Vector2.ONE * radius_of(button)
	return _for_hand(screen - from * changes.size_share, screen).clamp(edge, screen - edge)


func move(button: TouchButtonDefinition, to: Vector2, screen: Vector2) -> void:
	changes.moved[button.action] = (screen - _for_hand(to, screen)) / changes.size_share


## Where the stick rests.
func stick_place(screen: Vector2) -> Vector2:
	var from := stick_from_corner * changes.size_share
	return _for_hand(Vector2(from.x, screen.y - from.y), screen)


func is_for_stick(at: Vector2, screen: Vector2) -> bool:
	return _for_hand(at, screen).x < screen.x * stick_screen_share


func pause_place(screen: Vector2) -> Vector2:
	return Vector2(screen.x / 2.0, pause_from_top)


## margin is how much larger than it looks a button is for a finger. Null for none.
func button_at(at: Vector2, screen: Vector2, margin: float) -> TouchButtonDefinition:
	for button in buttons:
		if at.distance_to(place_of(button, screen)) <= radius_of(button) * margin:
			return button
	return null


## Whether it covers no other button, nor the stick.
func is_free(button: TouchButtonDefinition, screen: Vector2) -> bool:
	var place := place_of(button, screen)
	var radius := radius_of(button)
	return place.distance_to(stick_place(screen)) >= radius + stick_size() \
		and place.distance_to(pause_place(screen)) >= radius + pause_radius \
		and buttons.all(func(other: TouchButtonDefinition) -> bool:
			return other == button \
				or place.distance_to(place_of(other, screen)) >= radius + radius_of(other))


func _for_hand(at: Vector2, screen: Vector2) -> Vector2:
	return Vector2(screen.x - at.x, at.y) if changes.is_left_handed else at
