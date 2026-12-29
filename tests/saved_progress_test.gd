extends TestSuite

const FILE := "user://progress_test.json"


func test_progress_is_read_back() -> void:
	var progress := SavedProgress.new(FILE)
	progress.story_level = &"lake_pampa"
	progress.difficulty = &"hard"
	progress.is_sound_on = false
	progress.save()
	var again := SavedProgress.new(FILE)
	again.load_from_disk()
	check_equal(again.story_level, &"lake_pampa")
	check_equal(again.difficulty, &"hard")
	check_equal(again.is_sound_on, false)
	DirAccess.remove_absolute(FILE)


func test_a_damaged_file_means_a_fresh_start() -> void:
	var file := FileAccess.open(FILE, FileAccess.WRITE)
	file.store_string("[1, 2]")
	file.close()
	var progress := SavedProgress.new(FILE)
	progress.load_from_disk()
	check_equal(progress.story_level, &"")
	check(progress.is_sound_on, "sound is off")
	DirAccess.remove_absolute(FILE)
