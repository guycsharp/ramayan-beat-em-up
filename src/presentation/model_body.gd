## Something that can show a character. Subclasses hide how it is animated.
class_name ModelBody
extends Node3D


## seconds is how long the animation must take, or 0 for its natural length.
func play(_animation: StringName, _seconds: float) -> void:
	pass


## Shows one animation wherever another is asked for, if the character has it.
func replace(_animation: StringName, _by: StringName) -> void:
	pass


## share goes from 0, where only the shadow is left, to 1.
func show_share(_share: float) -> void:
	pass
