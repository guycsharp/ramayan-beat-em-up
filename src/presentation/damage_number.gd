## A number that pops up from someone who was hit, then fades.
class_name DamageNumber
extends Label3D

const START_HEIGHT := 2.1
const RISE_METRES := 0.8
const SECONDS := 0.7
const ON_HERO := Color("#ff5a4a")
const ON_ENEMY := Color("#ffe14d")


static func show_over(actor: Actor, amount: int) -> void:
	var number := DamageNumber.new()
	number.text = str(amount)
	number.modulate = ON_HERO if actor.definition.team == CharacterDefinition.HEROES else ON_ENEMY
	number.position = actor.position + Vector3(0, START_HEIGHT, 0.3)
	actor.get_parent().add_child(number)


func _init() -> void:
	billboard = BaseMaterial3D.BILLBOARD_ENABLED
	no_depth_test = true
	font_size = 96
	outline_size = 28
	outline_modulate = Color("#3a1420")
	pixel_size = 0.005


func _ready() -> void:
	var tween := create_tween().set_parallel()
	var rise := tween.tween_property(self, "position:y", position.y + RISE_METRES, SECONDS)
	rise.set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	tween.tween_property(self, "modulate:a", 0.0, SECONDS / 2.0).set_delay(SECONDS / 2.0)
	tween.tween_property(self, "outline_modulate:a", 0.0, SECONDS / 2.0).set_delay(SECONDS / 2.0)
	tween.chain().tween_callback(queue_free)
