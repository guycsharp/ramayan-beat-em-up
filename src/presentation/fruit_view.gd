## A small heap of mangoes that bobs gently, so that it is noticed.
class_name FruitView
extends Node3D

const RIPE := Color("#ffb52e")
const RED := Color("#f0703a")
const LEAF := Color("#4fae3c")
const BOB_METRES := 0.06
const BOBS_PER_SECOND := 0.8

var _elapsed := 0.0


func _init() -> void:
	_add_ball(Vector3(-0.16, 0.17, 0.0), Vector3(0.36, 0.3, 0.3), RIPE)
	_add_ball(Vector3(0.17, 0.17, 0.05), Vector3(0.34, 0.3, 0.3), RED)
	_add_ball(Vector3(0.02, 0.4, 0.0), Vector3(0.36, 0.3, 0.3), RIPE)
	_add_ball(Vector3(0.14, 0.58, 0.0), Vector3(0.26, 0.07, 0.12), LEAF).rotation.z = 0.5


func attach_to(fruit: Fruit) -> void:
	fruit.add_child(self)
	ContactShadow.new().attach_to(fruit, 0.8)


func _process(delta: float) -> void:
	_elapsed += delta
	position.y = BOB_METRES * (1.0 + sin(TAU * BOBS_PER_SECOND * _elapsed))


func _add_ball(at: Vector3, size: Vector3, color: Color) -> MeshInstance3D:
	var ball := MeshInstance3D.new()
	ball.mesh = SphereMesh.new()
	ball.material_override = PaintedStyle.character(color)
	ball.position = at
	ball.scale = size
	add_child(ball)
	return ball
