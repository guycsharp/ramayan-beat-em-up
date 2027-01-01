## Turns key presses into intents.
class_name PlayerController
extends Controller


func next_intent(_surroundings: Surroundings, _delta: float) -> Intent:
	var intent := Intent.new()
	intent.move = Input.get_vector(&"move_left", &"move_right", &"move_away", &"move_closer")
	intent.jump = Input.is_action_just_pressed(&"jump")
	intent.attack = Input.is_action_just_pressed(&"attack")
	intent.attack_held = Input.is_action_pressed(&"attack")
	intent.dodge = Input.is_action_just_pressed(&"dodge")
	intent.magic = Input.is_action_just_pressed(&"magic")
	return intent
