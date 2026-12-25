extends Node
# Звук: пул позиционных источников, музыка с перекрёстным затуханием, голоса.
var bank := {}
var pool3: Array = []
var pool2: Array = []
var mus: Array = []
var mus_i := 0
var mus_name := ""
var voice: AudioStreamPlayer
var voice3: AudioStreamPlayer3D
var amb: AudioStreamPlayer
var bark_t := {}
var last := {}
var duck := 0.0; var bm := 0; var bf := 0
# громкость реплик выровнена в самих файлах (tools/voice_master.py)
const VG := {}
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for b in ["Music", "Voice", "Fx"]: AudioServer.add_bus(); AudioServer.set_bus_name(AudioServer.bus_count - 1, b)
	AudioServer.set_bus_volume_db(AudioServer.get_bus_index("Fx"), -3.0)
	bm = AudioServer.get_bus_index("Music"); bf = AudioServer.get_bus_index("Fx")
	scan()
	for i in 28: var p := AudioStreamPlayer3D.new(); p.bus = "Fx"; p.unit_size = 6.0; p.max_distance = 45.0; add_child(p); pool3.append(p)
	for i in 12: var p := AudioStreamPlayer.new(); p.bus = "Fx"; add_child(p); pool2.append(p)
	for i in 2: var p := AudioStreamPlayer.new(); p.bus = "Music"; add_child(p); mus.append(p)
	voice = AudioStreamPlayer.new(); voice.bus = "Voice"; add_child(voice); voice3 = AudioStreamPlayer3D.new(); voice3.bus = "Voice"; voice3.unit_size = 9.0; voice3.max_distance = 60.0; add_child(voice3); amb = AudioStreamPlayer.new(); amb.bus = "Fx"; add_child(amb)
func scan() -> void: # собрать звуки; второй раз — когда догрузился пакет новых глав
	var ls := ResourceLoader.list_directory("res://audio")
	for f in ls:
		if f.ends_with(".ogg") or f.ends_with(".wav") or f.ends_with(".mp3"):
			var n := f.get_basename(); if bank.has(n): continue
			bank[n] = load("res://audio/" + f)
			if n.begins_with("amb_") or n.begins_with("mus_") or n.begins_with("loop_"):
				if bank[n] is AudioStreamWAV: bank[n].loop_mode = 1; bank[n].loop_begin = 0; bank[n].loop_end = int(bank[n].get_length() * bank[n].mix_rate)
				elif bank[n] is AudioStreamMP3 or bank[n] is AudioStreamOggVorbis: bank[n].loop = n != "mus_ending"
func _process(dt: float) -> void:
	# музыка и эффекты уступают место голосу
	var k := move_toward(duck, 1.0 if voice.playing or voice3.playing else 0.0, dt / maxf(Engine.time_scale, 0.01) * (4.0 if voice.playing or voice3.playing else 1.2))
	if k == duck: return
	duck = k; AudioServer.set_bus_volume_db(bm, -6.0 * k); AudioServer.set_bus_volume_db(bf, -3.0 - 3.5 * k)
func preload_web(hud) -> void: # в браузере звук раскодируется целиком при первом запуске — делаем это заранее, а не посреди боя
	if not OS.has_feature("web"): return
	var i := 0; var t := Time.get_ticks_msec()
	for n in bank:
		i += 1
		if not AudioServer.is_stream_registered_as_sample(bank[n]): AudioServer.register_stream_as_sample(bank[n])
		if Time.get_ticks_msec() - t > 60: hud.loading(0.93 + 0.04 * i / bank.size()); await get_tree().process_frame; t = Time.get_ticks_msec()
func pick(n: String) -> AudioStream:
	if bank.has(n + "_1"):
		var k := 1
		while bank.has("%s_%d" % [n, k + 1]): k += 1
		var i := randi_range(1, k)
		if k > 1 and last.get(n, 0) == i: i = i % k + 1
		last[n] = i; return bank["%s_%d" % [n, i]]
	if not bank.has(n): lack(n)
	return bank.get(n)
var quiet := false
var miss := {}
func lack(n: String) -> void: # нет нужного файла: в проверках это видно сразу
	if not miss.has(n): miss[n] = 1; print("FALLBACK ", n)
func alt(a: String, b: String) -> String:
	if bank.has(a) or bank.has(a + "_1"): return a
	lack(a); return b
func at(n: String, p: Vector3, db := 0.0, pv := 0.08, dist := 45.0) -> void:
	if quiet: return # прогрев шейдеров идёт молча
	var s := pick(n)
	if s == null: return
	for q in pool3:
		if not q.playing: q.stream = s; q.volume_db = db; q.pitch_scale = randf_range(1 - pv, 1 + pv); q.max_distance = dist; q.global_position = p; q.play(); return
func ui(n: String, db := 0.0, pv := 0.04) -> void:
	if n.begins_with("k_"): vlog(n, "suit")
	var s := pick(n)
	if s == null: return
	for q in pool2:
		if not q.playing: q.stream = s; q.volume_db = db; q.pitch_scale = randf_range(1 - pv, 1 + pv); q.play(); return
func music(n: String, db := -8.0, t := 2.0) -> void:
	if n == mus_name: return
	mus_name = n; var a: AudioStreamPlayer = mus[mus_i]; mus_i = 1 - mus_i; var b: AudioStreamPlayer = mus[mus_i]
	if a.playing: var tw := create_tween(); tw.tween_property(a, "volume_db", -60.0, t); tw.tween_callback(a.stop)
	if n != "" and bank.has("mus_" + n): b.stream = bank["mus_" + n]; b.volume_db = -40.0; b.play(); create_tween().tween_property(b, "volume_db", db, t * 0.7)
func hold(s: bool) -> void:
	voice.stream_paused = s; voice3.stream_paused = s; for q in pool3: q.stream_paused = s
func vlog(n: String, k: String) -> void: if G.args.has("vlog") and bank.has(n): print("VOICE %.2f %.2f %s %s" % [Time.get_ticks_msec() * 0.001 * Engine.time_scale, bank[n].get_length(), k, n])
func say(n: String, db := 0.0) -> float:
	vlog(n, "say")
	if bank.has(n): voice.stream = bank[n]; voice.volume_db = db + VG.get(n, 0.0); voice.play(); return bank[n].get_length()
	return 0.0
func say3(n: String, p: Vector3) -> float: # голос живого человека на уровне
	vlog(n, "npc")
	if not bank.has(n): return 0.0
	voice3.stream = bank[n]; voice3.volume_db = 2.0 + VG.get(n, 0.0); voice3.global_position = p; voice3.play(); return bank[n].get_length()
func bark(k: String, p: Vector3) -> void: # переклички солдат: не чаще раза в две секунды, одна тема — не чаще раза в семь
	var now := Time.get_ticks_msec() * 0.001
	if voice.playing or now < bark_t.get("*", 0.0) or now < bark_t.get(k, 0.0): return
	bark_t["*"] = now + 2.2; bark_t[k] = now + 7.0; vlog("s_" + k, "bark"); vlog("s_" + k + "_1", "bark"); at("s_" + k, p, 5, 0.03, 60)
func ambience(n: String, db := -14.0) -> void:
	if bank.has(n) and amb.stream != bank[n]: amb.stream = bank[n]; amb.volume_db = db; amb.play()
	elif not bank.has(n): amb.stop()
