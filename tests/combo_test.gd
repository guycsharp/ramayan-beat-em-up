extends TestSuite


func test_attacks_follow_in_order_and_start_again() -> void:
	var combo := _combo()
	check_equal(_take(combo, 4), [&"one", &"two", &"three", &"one"])


func test_short_pause_keeps_the_combo() -> void:
	var combo := _combo()
	combo.take_next_attack()
	combo.rest(0.5)
	check_equal(combo.take_next_attack().id, &"two")


func test_long_pause_resets_the_combo() -> void:
	var combo := _combo()
	combo.take_next_attack()
	combo.rest(0.7)
	check_equal(combo.take_next_attack().id, &"one")


func _combo() -> ComboTracker:
	var attacks: Array[AttackDefinition] = []
	for id: StringName in [&"one", &"two", &"three"]:
		var attack := AttackDefinition.new()
		attack.id = id
		attacks.append(attack)
	return ComboTracker.new(attacks, 0.6)


func _take(combo: ComboTracker, count: int) -> Array:
	return range(count).map(func(_index: int) -> StringName: return combo.take_next_attack().id)
