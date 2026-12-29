## Plays music and effects by their names in config/sounds.json.
class_name SoundPlayer
extends Node

## How many effects can be heard at the same time. After that the oldest one stops.
const VOICES := 12
## The same effect twice within this time is only louder, not richer.
const CLOSEST_SECONDS := 0.04
const FADE_SECONDS := 0.8
const SILENT_DECIBELS := -50.0
## Each time an effect is a little higher or lower than the last.
const PITCH_CHANGE := 0.06

var _sounds: SoundDefinition
var _is_on := true
var _music := AudioStreamPlayer.new()
var _playing: StringName
var _fade: Tween
var _voices: Array[AudioStreamPlayer] = []
var _next_voice := 0
var _last_heard: Dictionary[StringName, int] = {}
var _turns: Dictionary[StringName, int] = {}


func _init() -> void:
	# Music goes on while a level is paused.
	process_mode = Node.PROCESS_MODE_ALWAYS
	add_child(_music)
	for index in VOICES:
		var voice := AudioStreamPlayer.new()
		_voices.append(voice)
		add_child(voice)


func use(sounds: SoundDefinition) -> void:
	_sounds = sounds
	_playing = &""


func turn(is_on: bool) -> void:
	_is_on = is_on
	_music.stream_paused = not is_on
	if not is_on:
		for voice in _voices:
			voice.stop()


func play(effect: StringName) -> void:
	var now := Time.get_ticks_msec()
	if not _is_on or now - _last_heard.get(effect, -1000) < CLOSEST_SECONDS * 1000.0:
		return
	_last_heard[effect] = now
	var files := _sounds.effects[effect]
	var turn_number: int = _turns.get(effect, 0)
	_turns[effect] = turn_number + 1
	var voice := _voices[_next_voice]
	_next_voice = (_next_voice + 1) % VOICES
	voice.stream = load(files[turn_number % files.size()]) as AudioStream
	voice.volume_linear = _sounds.effects_volume
	voice.pitch_scale = randf_range(1.0 - PITCH_CHANGE, 1.0 + PITCH_CHANGE)
	voice.play()


## Goes on without a break if this piece is already playing.
func play_music(piece: StringName) -> void:
	if piece == _playing:
		return
	_playing = piece
	if _fade != null:
		_fade.kill()
	_fade = create_tween()
	if _music.playing:
		_fade.tween_property(_music, ^"volume_db", SILENT_DECIBELS, FADE_SECONDS)
	_fade.tween_callback(_start_music.bind(_sounds.music[piece]))


func _start_music(file: String) -> void:
	var stream := load(file) as AudioStreamOggVorbis
	stream.loop = true
	_music.stream = stream
	_music.volume_linear = _sounds.music_volume
	_music.play()
	_music.stream_paused = not _is_on
