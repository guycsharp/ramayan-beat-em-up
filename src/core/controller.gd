## Decides what one actor does. Subclasses live in src/control.
class_name Controller
extends RefCounted


func next_intent(_surroundings: Surroundings, _delta: float) -> Intent:
	return Intent.new()
