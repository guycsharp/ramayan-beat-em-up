extends TestSuite

const FILE := "user://stars_test.json"


func test_winning_not_falling_and_staying_healthy_each_give_a_star() -> void:
	check_equal(LevelStars.earned(true, 0.2, 0.5), 1)
	check_equal(LevelStars.earned(false, 0.2, 0.5), 2)
	check_equal(LevelStars.earned(true, 0.5, 0.5), 2)
	check_equal(LevelStars.earned(false, 1.0, 0.5), LevelStars.MOST)


func test_the_best_result_of_a_level_is_kept_and_read_back() -> void:
	var progress := SavedProgress.new(FILE)
	progress.keep_stars(&"patala", 2)
	progress.keep_stars(&"patala", 1)
	progress.keep_stars(&"ayodhya", 3)
	progress.save()
	var again := SavedProgress.new(FILE)
	again.load_from_disk()
	check_equal(again.stars_of(&"patala"), 2)
	check_equal(again.stars_of(&"ayodhya"), 3)
	check_equal(again.stars_of(&"lake_pampa"), 0)
	DirAccess.remove_absolute(FILE)


func test_the_level_list_shows_the_stars_of_won_levels() -> void:
	var catalog := ConfigRepository.new("res://config", ControllerTypes.settings()).load_all().catalog
	var progress := SavedProgress.new(FILE)
	progress.keep_stars(catalog.campaign[1], 2)
	var page := GameMenus.new(catalog, progress).levels()
	var rows := page.find_children("*", "StarRow", true, false)
	check_equal(rows.size(), 1)
	check_equal((rows[0] as StarRow).lit, 2)
	page.free()
