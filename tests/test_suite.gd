## Base for test files. Every method whose name starts with "test_" is run.
class_name TestSuite
extends RefCounted

var failures: Array[String] = []
var current_test := ""


func check(condition: bool, message: String) -> void:
	if not condition:
		failures.append("%s: %s" % [current_test, message])


func check_equal(actual: Variant, expected: Variant) -> void:
	check(actual == expected, "expected %s, got %s" % [expected, actual])


func check_near(actual: float, expected: float, tolerance: float) -> void:
	check(absf(actual - expected) <= tolerance, "expected about %s, got %s" % [expected, actual])
