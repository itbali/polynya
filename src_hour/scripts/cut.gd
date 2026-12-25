class_name Cut extends Node3D
# Постановщик катсцен: планы камеры, реплики, эффекты.
var cam: Camera3D; var skip := false; var t := 0.0; var men := false; var act: Array = []; var snow: CPUParticles3D; var sh := 0.0; var X := Vector3(400, 0, 0)
func _ready() -> void: process_mode = Node.PROCESS_MODE_PAUSABLE; cam = Camera3D.new(); cam.fov = 55; cam.near = 0.05; cam.far = 600; cam.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(cam)
func _process(dt: float) -> void:
	t += dt; if men: cam.global_position = X + Vector3(-22 + sin(t * 0.05) * 6, 4.2, 27); cam.look_at(X + Vector3(4, 5.5, -4)); sh = 0
func ease3(k: float) -> float: return k * k * (3 - 2 * k)
func zone(n: String) -> void:
	G.level.cur = n
	G.level.force_vis = [n]
	for k in G.level.zones:
		G.level.zones[k].root.visible = k == n
	for m in get_tree().get_nodes_in_group("dynmat"): G.level.retint(m)
func menu_cam(s: bool) -> void:
	men = s
	if s:
		cam.current = true
		cam.fov = 50
		zone("ZX")
		storm(true)
	else: storm(false)
func storm(s: bool) -> void:
	if s and snow == null:
		snow = Fx.parts(X + Vector3(0, 12, 14), Vector3(1, -0.25, 0.2), {"n": 900, "life": 4.0, "size": 0.07, "spread": 12.0, "v0": 9.0, "v1": 17.0, "g": -1.0, "ex": 0.0, "s0": 0.4, "s1": 1.2, "gc": [Color(0.8, 0.9, 1, 0.55), Color(0.8, 0.9, 1, 0.4)]}); snow.one_shot = false; snow.preprocess = 4.0; snow.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX; snow.emission_box_extents = Vector3(45, 14, 26); snow.set_meta("keep", 1); snow.emitting = true
	elif not s and snow: snow.queue_free(); snow = null
func shot(a: Vector3, la: Vector3, b: Vector3, lb: Vector3, d: float, f0 := 55.0, f1 := 55.0, roll := 0.0) -> void:
	var k := 0.0; cam.current = true
	while k < 1.0 and not skip:
		k = minf(1.0, k + get_process_delta_time() / d); var e := ease3(k); var tr := Transform3D(Basis.IDENTITY, a.lerp(b, e)).looking_at(la.lerp(lb, e)); cam.global_transform = tr; cam.fov = lerpf(f0, f1, e); cam.rotate_object_local(Vector3.FORWARD, roll * e + sin(t * 0.9) * 0.004); cam.rotate_object_local(Vector3.RIGHT, sin(t * 1.3) * 0.003); if sh > 0: cam.rotate_object_local(Vector3.UP, sin(t * 43) * 0.012 * sh); cam.rotate_object_local(Vector3.RIGHT, sin(t * 51 + 1) * 0.012 * sh)
		await get_tree().process_frame
func wait(d: float) -> void:
	var k := 0.0
	while k < d and not skip: k += get_process_delta_time(); await get_tree().process_frame
func say(n: String, s: String, id: String, d := 0.0) -> void:
	if skip:
		return
	var l := Sfx.say(id); G.hud.sub(n, s, maxf(maxf(l + 0.3, d), 1.6 + s.length() * 0.05))
func start() -> void: skip = false; G.in_cut = true; G.hud.on = false; G.hud.letter_w = 1.0; G.hud.skip_a = 1.0; G.hud.pan_menu.visible = false; Sfx.voice.stop()
func finish() -> void:
	G.hud.skip_a = 0.0
	G.hud.letter_w = 0.0
	G.hud.title("")
	G.level.force_vis = []
	sh = 0
	for a in act:
		if is_instance_valid(a):
			a.queue_free()
	act.clear(); storm(false); if skip: Sfx.voice.stop(); G.hud.sub("", "", 0)
	skip = false
func human(kind: String, p: Vector3, r: float) -> Node3D: var n := Rig.human(kind, p); G.level.add_child(n); n.global_position = p; n.rotation.y = deg_to_rad(r); act.append(n); return n
func intro() -> void:
	start(); G.hud.fade = 1.0; G.hud.fade_w = 0.0; G.hud.fade_k = 0.5; zone("ZX"); storm(true); Sfx.music("intro", -8); Sfx.ambience("amb_wind", -10); G.hud.title("ПОЛЫНЬЯ", "78° с. ш.   Подлёдная станция   Декабрь")
	await shot(X + Vector3(-34, 13, 46), X + Vector3(4, 6, -6), X + Vector3(-20, 7, 32), X + Vector3(4, 5, -4), 7.5, 48, 42); G.hud.title("")
	say("ВЕРА", "Седов, портал выходит на расчётную мощность. Лёша, проверь щиток в техпосте, свет прыгает.", "c_intro1"); await shot(X + Vector3(16, 2.2, 18), X + Vector3(4, 4, 0), X + Vector3(9, 2.0, 14), X + Vector3(2, 5, -4), 5.5, 50, 44)
	storm(false); zone("Z8"); Sfx.ambience("amb_hall", -14); var P := Vector3(-4, -2.4, -167.5); G.main.portal_pow = 0.55; human("sci", Vector3(-7.2, -9, -150), 10); human("sci", Vector3(-1.5, -9, -152), -15); human("guard", Vector3(1.6, -9, -146), 20)
	say("СЕДОВ", "Катушки в норме. Открываем на четыре секунды, берём пробу и закрываем.", "c_intro2"); await shot(Vector3(-13, -7, -141), Vector3(-4, -4, -165), Vector3(-9, -7.2, -145), P, 5.0, 60, 50)
	G.main.portal_pow = 1.0; say("СЕДОВ", "Стоп… Там что-то есть. С той стороны что-то смотрит на нас!", "c_intro3"); sh = 0.25; arcs(3.0); await shot(Vector3(-1, -7.6, -150), P, Vector3(-3.6, -5, -156), P, 4.6, 50, 34)
	sh = 1.0; arcs(2.0); Sfx.ui("explode", 2); say("ВЕРА", "Отключай! Седов, отключай!", "c_intro4"); G.hud.flash = 0.6; await shot(Vector3(4, -6, -148), Vector3(-4, -5, -160), Vector3(6, -6.4, -145), Vector3(-4, -3, -166), 1.8, 60, 72, 0.12)
	G.hud.flash = 1.0; Sfx.ui("blast_far", 4); G.hud.fade = 1.0; G.hud.fade_w = 1.0; await wait(1.6); sh = 0
	for a in act: a.queue_free()
	act.clear(); G.main.portal_pow = 0.35; zone("Z0"); Sfx.music("", 0, 1.0); Sfx.ambience("amb_base", -16); var s: Vector3 = G.level.start.origin
	if not skip:
		G.hud.fade_w = 0.0; G.hud.fade_k = 1.0; G.hud.eyes = 1.0; var tw := create_tween(); tw.tween_property(G.hud, "eyes", 0.55, 0.9); tw.tween_property(G.hud, "eyes", 0.95, 0.4); tw.tween_property(G.hud, "eyes", 0.3, 0.8); tw.tween_property(G.hud, "eyes", 0.75, 0.25); tw.tween_property(G.hud, "eyes", 0.0, 1.0)
		say("КОСТЮМ", "Удар зафиксирован. Перезапуск системы. Жизненные показатели в норме.", "c_wake"); await shot(s + Vector3(0.3, 0.25, 0.2), s + Vector3(1.2, 2.8, -1.6), s + Vector3(0.25, 0.3, 0.2), s + Vector3(-0.6, 2.2, -2.5), 3.0, 70, 74, 0.35); await shot(s + Vector3(0.25, 0.3, 0.2), s + Vector3(-0.6, 2.2, -2.5), s + Vector3(0, 1.62, 0), s + Vector3(0, 1.6, -4), 2.0, 74, 78)
	G.hud.eyes = 0.0; G.hud.fade_w = 0.0; G.hud.fade_k = 2.0; finish()
func arcs(d: float) -> void:
	for i in int(d * 9): get_tree().create_timer(i / 9.0, false).timeout.connect(func():
		if not G.in_cut: return
		var a := randf() * TAU; var c := Vector3(-4, -2.4, -167.3); Fx.arc(c + Vector3(cos(a), sin(a), 0) * 5.0, c + Vector3(cos(a + 1.5) * 5.0, sin(a + 1.5) * 5.0, randf() * 5.0), Color(0.5, 0.9, 1), 0.05, 0.12, 0.9); if randf() < 0.5: Fx.flash(c + Vector3(0, 0, 3), Color(0.5, 0.85, 1), 7, 26, 0.1); Sfx.at("spark", c, 4, 0.2, 90))
func pre_boss() -> void:
	start(); zone("Z8"); var P := Vector3(-4, -2.4, -167.5); var b: Boss = G.main.boss; b.global_position = Vector3(-4, -5.6, -172); b.visible = false; b.shield = 0.0; G.main.portal_pow = 0.4; Sfx.music("tension", -8, 0.6); G.shake(0.0)
	await shot(G.player.global_position + Vector3(0, 1.6, 0), P, Vector3(-4, -6.5, -147), P, 3.4, 70, 50); G.main.portal_pow = 1.15; sh = 0.4; arcs(6.0); Sfx.ui("portal_surge", 2); say("ВЕРА", "Лёша, поле растёт само! Кто-то открывает его с той стороны!", "c_boss1"); await shot(Vector3(-14, -8, -152), P, Vector3(-10, -7.6, -155), P + Vector3(0, -1, 0), 3.6, 46, 40)
	b.visible = true; b.rotation.y = PI; var tw := create_tween(); tw.tween_property(b, "global_position", Vector3(-4, -7.0, -165), 2.6).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT); tw.tween_property(b, "global_position", Vector3(-4, -9, -161), 1.8).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT); G.hud.flash = 0.7; Sfx.ui("boss_emerge", 3); sh = 0.8
	await shot(Vector3(-4, -8.2, -150), Vector3(-4, -3.5, -166), Vector3(-2.5, -8.4, -152), Vector3(-4, -4.6, -162), 4.4, 58, 46); Sfx.ui("boss_roar", 5); sh = 1.3; G.hud.flash = 0.25; var ts := create_tween(); ts.tween_property(b, "shield", 1.0, 1.4)
	await shot(Vector3(-1.4, -6.4, -154.2), Vector3(-4, -4.6, -161), Vector3(-2.6, -5.6, -155.6), Vector3(-4, -4.4, -161), 2.6, 52, 40, 0.06); b.visible = true; b.global_position = Vector3(-4, -9, -161); b.shield = 1.0; b.rotation.y = PI; G.main.portal_pow = 0.8; finish()
func ending() -> void:
	start(); zone("Z8"); var b: Boss = G.main.boss; var P := Vector3(-4, -2.4, -167.5); var p: Vector3 = b.core(); sh = 0.7; Sfx.ui("boss_die", 5); G.main.portal_pow = 1.3; arcs(6.0); b.beam.visible = false; b.shield = 0
	var side := (Vector3(6, 0.5, 9)); await shot(p + side, p, p + side * 0.75 + Vector3(0, 0.6, 0), p, 2.6, 55, 45); var tw := create_tween(); tw.tween_property(b, "global_position", P + Vector3(0, -3, 1), 2.0).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN); tw.parallel().tween_property(b.rig, "scale", Vector3(0.4, 1.3, 0.4), 2.0).set_ease(Tween.EASE_IN); tw.tween_property(b, "visible", false, 0.01)
	Sfx.ui("portal_surge", 4); say("ВЕРА", "Поле схлопывается! Держись за что-нибудь!", "c_end1"); await shot(Vector3(-9, -7.4, -150), Vector3(-4, -5, -162), Vector3(-7, -7, -152), P, 2.8, 58, 50); G.main.portal_pow = 0.02; G.hud.flash = 1.0; Sfx.ui("explode", 4); Sfx.ui("blast_far", 5); sh = 1.6; Fx.explode(P + Vector3(0, 0, 2), 0, 1); await shot(Vector3(2, -7, -146), P, Vector3(3, -6.6, -143), P, 2.2, 60, 70, 0.1); G.hud.fade_w = 1.0; G.hud.fade_k = 0.8; await wait(1.8); b.visible = false
	sh = 0; zone("ZX"); storm(true); Sfx.ambience("amb_wind", -10); Sfx.music("ending", -7); G.hud.fade_w = 0.0; G.hud.fade_k = 0.4; var pl := human("suit", X + Vector3(-6, 0, 13), 200); var ob := human("guard", X + Vector3(-13.5, 0, 26), 180); ob.visible = false
	say("ВЕРА", "Лёша? Датчики видят тебя на поверхности. Вертолёт будет через двадцать минут.", "c_end2"); await shot(X + Vector3(-9, 1.4, 19), pl.global_position + Vector3(0, 1.5, 0), X + Vector3(-12, 3.2, 24), X + Vector3(-2, 4, 2), 7.0, 45, 48)
	ob.visible = true; say("НЕИЗВЕСТНЫЙ", "Объект потерян. Свидетель жив. Он нам ещё пригодится.", "c_end3"); await shot(X + Vector3(-15.2, 1.9, 29.5), X + Vector3(-6, 1.6, 10), X + Vector3(-15.6, 2.0, 30.5), X + Vector3(-6, 2.4, 10), 6.0, 38, 34); G.hud.fade_w = 1.0; G.hud.fade_k = 0.7; await wait(1.8)
	finish(); G.hud.skip_a = 0; zone("ZX"); storm(true); men = true; cam.current = true; G.hud.fade_w = 0.0; G.hud.fade_k = 0.5
