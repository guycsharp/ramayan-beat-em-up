extends TestSuite

const FILE := "user://progress_test.json"


func test_progress_is_read_back() -> void:
	var progress := SavedProgress.new(FILE)
	progress.story_level = &"lake_pampa"
	progress.difficulty = &"hard"
	progress.language = &"ta"
	progress.free_level = &"patala"
	progress.was_free_play = true
	progress.music_volume = 0.3
	progress.has_practised = true
	progress.vibrates = false
	progress.save()
	var again := SavedProgress.new(FILE)
	again.load_from_disk()
	check_equal(again.story_level, &"lake_pampa")
	check_equal(again.difficulty, &"hard")
	check_equal(again.language, &"ta")
	check_equal(again.last_level(), &"patala")
	check(not again.vibrates, "the vibration is on again")
	check(again.has_practised, "the practice would be asked for again")
	check_near(again.music_volume, 0.3, 0.001)
	check_near(again.effects_volume, 1.0, 0.001)
	DirAccess.remove_absolute(FILE)


func test_a_damaged_file_means_a_fresh_start() -> void:
	var file := FileAccess.open(FILE, FileAccess.WRITE)
	file.store_string("[1, 2]")
	file.close()
	var progress := SavedProgress.new(FILE)
	progress.load_from_disk()
	check_equal(progress.story_level, &"")
	check_near(progress.music_volume, 1.0, 0.001)
	check(progress.vibrates, "the vibration is off at first")
	DirAccess.remove_absolute(FILE)
