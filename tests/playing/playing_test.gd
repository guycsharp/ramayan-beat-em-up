## Base for the tests that start the whole game and use it like a player. Each is its own program.
extends SceneTree

const LONGEST_SECONDS := 100.0

var main: Variant
var _problems := 0
var _file := ""


func _initialize() -> void:
	_run.call_deferred()


func _process(_delta: float) -> bool:
	if Time.get_ticks_msec() > LONGEST_SECONDS * 1000.0:
		check(false, "the test did not come to an end")
		_end()
	return false


func _run() -> void:
	_file = "user://playing_%d.json" % OS.get_process_id()
	main = (load("res://src/app/main.tscn") as PackedScene).instantiate()
	# A file of its own, so that the player's progress stays as it is.
	main._progress = SavedProgress.new(_file)
	main._progress.language = &"en"
	root.add_child(main)
	await frames(6)
	await play()
	_end()


func play() -> void:
	pass


func check(condition: bool, message: String) -> void:
	if not condition:
		_problems += 1
		printerr("FAILED ", message)


func frames(count: int) -> void:
	for frame in count:
		await process_frame


func _end() -> void:
	DirAccess.remove_absolute(_file)
	print("%d problems" % _problems)
	quit(1 if _problems > 0 else 0)
