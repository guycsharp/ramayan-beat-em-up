extends TestSuite

var _attack := AttackDefinition.new()
var _hero := CharacterDefinition.new()
var _enemy := CharacterDefinition.new()
var _hard := DifficultyDefinition.new()


func _init() -> void:
	_attack.damage = 8.0
	_attack.damage_type = &"blade"
	_hero.team = CharacterDefinition.HEROES
	_hero.power = 1.0
	_hero.max_health = 100.0
	_enemy.team = CharacterDefinition.ENEMIES
	_enemy.power = 1.0
	_enemy.max_health = 30.0
	_hard.enemy_damage = 1.5
	_hard.enemy_health = 1.3
	_hard.enemy_attack_rate = 2.0


func test_resistance_lowers_damage() -> void:
	_enemy.resistances[&"blade"] = 0.25
	check_equal(_rules().damage(_attack, _hero, _enemy), 6)


func test_resistance_to_another_type_changes_nothing() -> void:
	_enemy.resistances[&"fire"] = 0.5
	check_equal(_rules().damage(_attack, _hero, _enemy), 8)


func test_difficulty_only_raises_enemy_damage() -> void:
	check_equal(_rules().damage(_attack, _enemy, _hero), 12)
	check_equal(_rules().damage(_attack, _hero, _enemy), 8)


func test_damage_never_falls_below_the_minimum() -> void:
	_enemy.resistances[&"blade"] = 1.0
	check_equal(_rules().damage(_attack, _hero, _enemy), 1)


func test_difficulty_only_raises_enemy_health() -> void:
	check_equal(_rules().starting_health(_enemy), 39)
	check_equal(_rules().starting_health(_hero), 100)


func test_difficulty_only_changes_how_often_enemies_strike() -> void:
	check_equal(_rules().seconds_towards_attack(0.5, _enemy), 1.0)
	check_equal(_rules().seconds_towards_attack(0.5, _hero), 0.5)


func _rules() -> DamageCalculator:
	return DamageCalculator.new(1.0, _hard)
