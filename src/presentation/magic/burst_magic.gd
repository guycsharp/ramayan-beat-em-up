## Base for magic that ends with a painted burst on every enemy.
class_name BurstMagic
extends MagicEffect

@export var burst: Texture2D
@export var burst_height := 3.2
## How far below the ground the painting begins.
@export var burst_depth := 0.12
## How far the burst moves along the level while it lasts, such as a wave rolling on.
@export var burst_travel := 0.0
@export var spark_color := Color.ORANGE
## Sparks rise when this is positive, and fall when it is negative.
@export var spark_lift := 2.0


func _strike() -> void:
	_burst_on_targets()


func _burst_on_targets() -> void:
	for target in _targets:
		if is_instance_valid(target):
			_add_burst(target.position, burst_height)


func _add_burst(at: Vector3, height: float) -> void:
	var sprite := MagicSprite.new(burst, height)
	add_child(sprite)
	var from := Vector3(at.x - burst_travel / 2.0, -burst_depth, _depth_for_burst(at, height))
	sprite.burst(from, from + Vector3(burst_travel, 0.0, 0.0))
	_add_sparks(at + Vector3(0.0, 0.5, 0.4), 22)


## In front of the enemy, unless that would hide the hero. Then it goes behind both.
func _depth_for_burst(at: Vector3, height: float) -> float:
	var width := height * burst.get_width() / burst.get_height() + burst_travel
	if is_instance_valid(_caster) and absf(at.x - _caster.position.x) < width / 2.0:
		return minf(at.z, _caster.position.z) - 0.7
	return at.z + 0.9


func _add_sparks(at: Vector3, count: int) -> void:
	var sparks := MagicSparks.new(spark_color, spark_lift, count)
	sparks.position = at
	add_child(sparks)
