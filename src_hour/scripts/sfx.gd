extends Node
# Звук: пул позиционных источников, музыка с перекрёстным затуханием, голоса.
var bank := {}
var pool3: Array = []
var pool2: Array = []
var mus: Array = []
var mus_i := 0
var mus_name := ""
var voice: AudioStreamPlayer
var amb: AudioStreamPlayer
var last := {}
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for b in ["Music", "Voice", "Fx"]: AudioServer.add_bus(); AudioServer.set_bus_name(AudioServer.bus_count - 1, b)
	var ls := ResourceLoader.list_directory("res://audio")
	for f in ls:
		if f.ends_with(".ogg") or f.ends_with(".wav") or f.ends_with(".mp3"):
			var n := f.get_basename(); bank[n] = load("res://audio/" + f)
			if n.begins_with("amb_") or n.begins_with("mus_"):
				if bank[n] is AudioStreamWAV: bank[n].loop_mode = 1; bank[n].loop_begin = 0; bank[n].loop_end = int(bank[n].get_length() * bank[n].mix_rate)
				elif bank[n] is AudioStreamMP3: bank[n].loop = true
	for i in 28: var p := AudioStreamPlayer3D.new(); p.bus = "Fx"; p.unit_size = 6.0; p.max_distance = 45.0; add_child(p); pool3.append(p)
	for i in 12: var p := AudioStreamPlayer.new(); p.bus = "Fx"; add_child(p); pool2.append(p)
	for i in 2: var p := AudioStreamPlayer.new(); p.bus = "Music"; add_child(p); mus.append(p)
	voice = AudioStreamPlayer.new(); voice.bus = "Voice"; add_child(voice); amb = AudioStreamPlayer.new(); amb.bus = "Fx"; add_child(amb)
func pick(n: String) -> AudioStream:
	if bank.has(n + "_1"):
		var k := 1
		while bank.has("%s_%d" % [n, k + 1]): k += 1
		var i := randi_range(1, k)
		if k > 1 and last.get(n, 0) == i: i = i % k + 1
		last[n] = i; return bank["%s_%d" % [n, i]]
	return bank.get(n)
func at(n: String, p: Vector3, db := 0.0, pv := 0.08, dist := 45.0) -> void:
	var s := pick(n)
	if s == null: return
	for q in pool3:
		if not q.playing: q.stream = s; q.volume_db = db; q.pitch_scale = randf_range(1 - pv, 1 + pv); q.max_distance = dist; q.global_position = p; q.play(); return
func ui(n: String, db := 0.0, pv := 0.04) -> void:
	var s := pick(n)
	if s == null: return
	for q in pool2:
		if not q.playing: q.stream = s; q.volume_db = db; q.pitch_scale = randf_range(1 - pv, 1 + pv); q.play(); return
func music(n: String, db := -8.0, t := 2.0) -> void:
	if n == mus_name: return
	mus_name = n; var a: AudioStreamPlayer = mus[mus_i]; mus_i = 1 - mus_i; var b: AudioStreamPlayer = mus[mus_i]
	if a.playing: var tw := create_tween(); tw.tween_property(a, "volume_db", -60.0, t); tw.tween_callback(a.stop)
	if n != "" and bank.has("mus_" + n): b.stream = bank["mus_" + n]; b.volume_db = -40.0; b.play(); create_tween().tween_property(b, "volume_db", db, t * 0.7)
func say(n: String, db := 0.0) -> float:
	if bank.has(n): voice.stream = bank[n]; voice.volume_db = db; voice.play(); return bank[n].get_length()
	return 0.0
func ambience(n: String, db := -14.0) -> void:
	if bank.has(n) and amb.stream != bank[n]: amb.stream = bank[n]; amb.volume_db = db; amb.play()
	elif not bank.has(n): amb.stop()
