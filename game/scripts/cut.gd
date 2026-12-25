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
func vl(id: String, d: float, lead := 0.0) -> float: return maxf(d, Sfx.bank[id].get_length() - lead + 0.2) if Sfx.bank.has(id) else d # план не короче реплики
var ts0 := 1.0
func start() -> void: ts0 = float(G.args.get("ts", "1")); skip = false; G.in_cut = true; G.hud.on = false; G.hud.letter_w = 1.0; G.hud.skip_a = 1.0; G.hud.pan_menu.visible = false; Sfx.voice.stop()
func finish() -> void:
	Engine.time_scale = ts0; G.main.dim = 1.0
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
func human(kind: String, p: Vector3, r: float, an := "idle") -> Node3D:
	var n := Rig.human(kind, p); G.level.add_child(n); n.global_position = p; n.rotation.y = deg_to_rad(r); act.append(n); n.play(an); return n
func ghost(s0: float, s1: float, d: float) -> void:
	# чёрный силуэт Привратника по ту сторону портала
	var n := Rig.from_glb("boss", Vector3(-4, -2.4, -166)); if n == null: return
	G.level.add_child(n); act.append(n); for q in n.mats:
		if q.get_shader_parameter("emit") == null: q.set_shader_parameter("tint", Vector3.ZERO); q.set_shader_parameter("amb", 0.0); q.set_shader_parameter("fog_d", 0.0); q.set_shader_parameter("rough_mul", 2.0); q.set_shader_parameter("emit_e", 0.0); q.set_shader_parameter("pano_scale", 0.0)
	n.rotation.y = PI; n.play("idle"); var tw: Tween = n.create_tween(); tw.tween_method(func(k: float): if is_instance_valid(n): n.scale = Vector3.ONE * k; n.global_position = Vector3(-4, -2.5 - 3.6 * k, -166.9), s0, s1, d).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
func keylight(p: Vector3, c: Color, e: float, r: float) -> void: # свет для крупного плана, живёт до конца сцены
	var l := OmniLight3D.new(); l.position = p; l.light_color = c; l.light_energy = e; l.omni_range = r; l.light_specular = 0.4; l.light_cull_mask = 10; G.level.add_child(l); act.append(l)
func lamp(n: Node3D) -> void: # фонарь на костюме: точка света издалека и пятно на полу
	var q := MeshInstance3D.new(); var m := QuadMesh.new(); m.size = Vector2(2, 2); q.mesh = m; var sm := ShaderMaterial.new(); sm.shader = load("res://shaders/halo.gdshader"); q.material_override = sm; q.extra_cull_margin = 3.0; q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.add_child(q); q.position = Vector3(0.12, 1.42, -0.30); var far: bool = G.level.cur in ["Z9", "ZS", "ZE", "ZT", "ZU", "ZO", "ZG", "ZI", "ZH"]; q.scale = Vector3.ONE * (0.26 if far else 0.8);
	if far: sm.set_shader_parameter("n0", 1.6); sm.set_shader_parameter("n1", 11.0) # вблизи ореол гаснет, иначе слепит на крупном плане
	keylight(n.global_position + Vector3(0, 1.9, 0) - n.global_basis.z * 1.6, Color(0.85, 0.93, 1.0), 0.5 if far else 1.6, 5.0)
func face(n: Node3D, p: Vector3) -> void: n.look_at(Vector3(p.x, n.global_position.y, p.z))
func walk_to(n: Node3D, p: Vector3, d: float) -> void:
	face(n, p); if n is Rig.R: n.pace(n.global_position.distance_to(p) / d)
	var tw: Tween = n.create_tween(); tw.tween_property(n, "global_position", p, d); tw.tween_callback(func(): if is_instance_valid(n): n.play("idle"))
func after(on: bool) -> void: # следы аварии: во вступлении их ещё нет
	for n in get_tree().get_nodes_in_group("after"): n.visible = on
	for m in G.level.zones.Z8.mats:
		if m.has_meta("after"): m.set_shader_parameter("fade", 1.0 if on else 0.0)
func intro() -> void:
	start(); after(false); G.hud.fade = 1.0; G.hud.fade_w = 0.0; G.hud.fade_k = 0.5; zone("ZX"); storm(true); Sfx.music("intro", -8); Sfx.ambience("amb_wind", -10); G.hud.title("ПОЛЫНЬЯ", "78° с. ш.   Подлёдная станция   Декабрь")
	await shot(X + Vector3(-34, 13, 46), X + Vector3(4, 6, -6), X + Vector3(-20, 7, 32), X + Vector3(4, 5, -4), 7.5, 48, 42); G.hud.title("")
	say("ВЕРА", "Седов, портал выходит на расчётную мощность. Лёша, проверь щиток в техпосте, свет прыгает.", "c_intro1"); await shot(X + Vector3(-4.6, 1.9, 17.5), X + Vector3(1.6, 4.4, 0), X + Vector3(-1.2, 2.0, 11.5), X + Vector3(2.2, 4.3, -2), vl("c_intro1", 5.5), 58, 50)
	storm(false); zone("Z8"); Sfx.ambience("amb_hall", -14); var P := Vector3(-4, -2.4, -167.5); G.main.portal_pow = 0.55
	var sed := human("sci", Vector3(-5.6, -9, -150), 0, "talk"); var s2 := human("sci", Vector3(-1.2, -9, -152.6), 0); var gd := human("guard", Vector3(2.4, -9, -155.5), 0); face(sed, Vector3(-4.6, 0, -166)); face(s2, P); face(gd, Vector3(-3, 0, -160))
	say("СЕДОВ", "Катушки в норме. Открываем на четыре секунды, берём пробу и закрываем.", "c_intro2"); await shot(Vector3(-3.2, -7.0, -143.6), Vector3(-3.9, -4.9, -160), Vector3(-3.6, -7.5, -146.0), Vector3(-3.9, -4.7, -163), vl("c_intro2", 5.2), 52, 46)
	G.main.portal_pow = 1.0; say("СЕДОВ", "Стоп… Там что-то есть. С той стороны что-то смотрит на нас!", "c_intro3"); sh = 0.2; arcs(4.0); keylight(Vector3(-4.6, -6.6, -152.2), Color(0.72, 0.88, 1.0), 1.7, 5.0); keylight(Vector3(-7.0, -7.0, -149.2), Color(1.0, 0.62, 0.35), 2.2, 3.5); await shot(Vector3(-4.75, -7.42, -151.75), sed.global_position + Vector3(0.10, 1.63, 0), Vector3(-4.95, -7.40, -151.45), sed.global_position + Vector3(0.08, 1.64, 0), 2.3, 30, 25); sed.play("reach"); ghost(0.25, 0.92, 2.6)
	await shot(Vector3(-1, -7.6, -150), P, Vector3(-3.6, -5, -156), P, vl("c_intro3", 2.8, 2.3), 50, 32)
	sh = 1.0; arcs(2.0); Sfx.ui("explode", 2); say("ВЕРА", "Отключай! Седов, отключай!", "c_intro4"); G.hud.flash = 0.6; s2.play("reach"); var pt := create_tween().set_parallel(); pt.tween_property(s2, "global_position", P + Vector3(1, -1, 2.5), 1.5).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_CUBIC); pt.tween_property(s2, "rotation:x", 1.3, 1.5); pt.tween_property(gd, "global_position", Vector3(-1.5, -6.5, -162), 1.8).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD); pt.tween_property(gd, "rotation:x", -1.1, 1.8)
	await shot(Vector3(4, -6, -148), Vector3(-4, -5, -160), Vector3(6, -6.4, -145), Vector3(-4, -3, -166), 1.8, 60, 72, 0.12)
	G.hud.flash = 1.0; Sfx.ui("blast_far", 4); G.hud.fade = 1.0; G.hud.fade_w = 1.0; await wait(1.6); sh = 0
	for a in act: a.queue_free()
	act.clear(); after(true); G.main.portal_pow = 0.35; zone("Z0"); Sfx.music("", 0, 1.0); Sfx.ambience("amb_base", -16); var s: Vector3 = G.level.start.origin
	if not skip:
		G.hud.fade_w = 0.0; G.hud.fade_k = 1.0; G.hud.eyes = 1.0; var tw := create_tween(); tw.tween_property(G.hud, "eyes", 0.55, 0.9); tw.tween_property(G.hud, "eyes", 0.95, 0.4); tw.tween_property(G.hud, "eyes", 0.3, 0.8); tw.tween_property(G.hud, "eyes", 0.75, 0.25); tw.tween_property(G.hud, "eyes", 0.0, 1.0)
		await wake(s)
	G.player.arms.scene_off(); hands_home(); G.hud.eyes = 0.0; G.hud.fade_w = 0.0; G.hud.fade_k = 2.0; finish()
func hands_here() -> void: var A: Arms = G.player.arms; A.reparent(cam, false); A.suit_on(false); A.scene_on()
func hands_home() -> void: var A: Arms = G.player.arms; if A.get_parent() != G.player.vm: A.reparent(G.player.vm, false)
func step(d: float, f: Callable) -> void: # отрезок сцены от первого лица: f(доля 0…1, dt)
	var k := 0.0
	while k < d and not skip:
		var dt := minf(get_process_delta_time(), 0.05); k = minf(d, k + dt); f.call(k / d, dt); G.player.arms.tick(dt); await get_tree().process_frame
func wake(s: Vector3, yw := 0.0) -> void: # очнулся без костюма: голая рука перед глазами, потом поднимается на ноги
	hands_here(); var A: Arms = G.player.arms; cam.current = true; Sfx.ui("player_hurt", -10); var rt := func(v: Vector3) -> Vector3: return v.rotated(Vector3.UP, yw)
	var p0: Vector3 = s + rt.call(Vector3(0.30, 0.25, 0.2)); var up := Transform3D(Basis.IDENTITY, p0).looking_at(s + rt.call(Vector3(0.75, 2.8, -1.35))); var p1 := Transform3D(Basis.IDENTITY, s + rt.call(Vector3(0.1, 1.05, 0.1))).looking_at(s + rt.call(Vector3(-0.5, 0.75, -2.6))); var p2 := Transform3D(Basis.IDENTITY, s + Vector3(0, 1.62, 0)).looking_at(s + rt.call(Vector3(0, 1.6, -4))); cam.fov = 72
	await step(5.2, func(u: float, dt: float) -> void:
		cam.global_transform = up; cam.rotate_object_local(Vector3.FORWARD, 0.30 - 0.1 * u + sin(t * 0.9) * 0.01); cam.rotate_object_local(Vector3.RIGHT, sin(t * 1.4) * 0.012)
		if u > 0.30: # ладонь к лицу, потом тыльная сторона
			var w := smoothstep(0.52, 0.72, u); var q := Vector3(0.95, 0.12, -0.15).slerp(Vector3(-0.90, 0.15, 0.30).normalized(), w * 0.98) if w > 0.0 else Vector3(0.95, 0.12, -0.15)
			A.to(0, Vector3(0.09, -0.12 + sin(t * 1.7) * 0.006, -0.36), Vector3(0.30, -0.92, 0.22), q, "open" if u < 0.55 else ("relax" if u < 0.70 else ("fist" if u < 0.86 else "relax")))
		if u > 0.92: A.away(0))
	await step(2.0, func(u: float, dt: float) -> void:
		A.away(0); if u < 0.5: A.to(1, Vector3(0.20, -0.26, -0.40), Vector3(0.15, -0.35, 0.9), Vector3(-1, 0.1, 0), "open")
		else: A.away(1)
		cam.global_transform = up.interpolate_with(p1, smoothstep(0.0, 0.6, u)).interpolate_with(p2, smoothstep(0.35, 1.0, u)); cam.fov = lerpf(72, 78, u))
func suit_up(st: Ent.SuitStand) -> void: # герой надевает «Панцирь»: замок, рукава, перчатки, щиток
	var pl: Player = G.player; var A := pl.arms; var c := pl.cam; var hd := pl.head; skip = false; G.hud.on = false; G.hud.skip_a = 1.0; c.current = true; pl.velocity = Vector3.ZERO; pl.vm.visible = true; A.suit_on(false); A.scene_on(); Sfx.music("", 0, 1.5)
	var sp := st.global_position; var h0 := hd.global_position; var y0 := pl.yaw; var q0 := pl.pitch; var W := st.W; var fl := st.base; var h1 := Vector3(sp.x - 0.74 * W, fl + 1.62, sp.z); var y1 := y0 + wrapf(-PI / 2 * W - y0, -PI, PI); var d := {"a": false, "b": false, "c": false, "d": false, "e": false, "f": false}
	c.fov = 78.0; c.rotation = Vector3(q0, 0, 0); var once := func(k: String, f: Callable) -> void: if not d[k]: d[k] = true; f.call()
	# 1. подойти, взяться за замки на груди
	await step(1.9, func(u: float, dt: float) -> void:
		var e := smoothstep(0.0, 0.5, u); hd.global_position = h0.lerp(h1, e); hd.global_rotation = Vector3(0, lerpf(y0, y1, e), 0); c.rotation = Vector3(lerpf(q0, -0.22, e), 0, sin(t * 1.3) * 0.004)
		if u > 0.22: var z := -0.44 - 0.05 * smoothstep(0.45, 0.6, u) + 0.03 * smoothstep(0.62, 0.7, u); for s in 2: A.to(s, Vector3(0.13, -0.10, z), Vector3(0.35, -0.62, 0.70), Vector3(-0.75, 0.55, 0.1), "open" if u < 0.56 else "pinch")
		if u > 0.60: once.call("a", func(): Sfx.ui("unlock", -2); Sfx.ui("switch", -2); steam(sp + Vector3(-0.25 * W, 0.25, 0.22), W); steam(sp + Vector3(-0.25 * W, 0.25, -0.22), W); G.hud.flash = 0.05))
	G.hud.fade_k = 4.0; G.hud.fade_w = 1.0; await step(0.34, func(u: float, dt: float) -> void: hd.global_position = h1 + Vector3(0.16 * u * W, 0, 0))
	# 2. герой уже в нише лицом к комнате: рукава
	st.take(); var h2 := Vector3(sp.x - 0.12 * W, fl + 1.62 + 0.18, sp.z); pl.global_position = Vector3(sp.x - 0.12 * W, fl + 0.2, sp.z); pl.yaw = PI / 2 * W; pl.rotation.y = pl.yaw; pl.pitch = 0.0; pl.reset_physics_interpolation(); hd.global_rotation = Vector3(0, pl.yaw, 0); hd.global_position = h2
	for r in A.a: r.part.sleeve.visible = true
	if not skip: Sfx.ui("door_open", -14)
	for s in 2: A.a[s].h = A.rest_l(); A.fingers(s, A.poses.slim); A.a[s].fq = A.poses.slim.duplicate()
	await step(0.25, func(u: float, dt: float) -> void: c.rotation = Vector3(-0.10, 0, 0); for s in 2: A.slide_part(A.a[s], "sleeve", A.a[s].f * -0.27); A.a[s].part.skin.visible = false)
	G.hud.fade_k = 2.6; G.hud.fade_w = 0.0
	await step(2.5, func(u: float, dt: float) -> void:
		var tt := u * 2.5; c.rotation = Vector3(-0.10 - 0.10 * smoothstep(0, 0.4, u), 0.03 * sin(u * 4.0), sin(t * 1.3) * 0.004); hd.global_position = h2 + Vector3(0, sin(t * 1.5) * 0.004, 0)
		for s in 2:
			var a := tt - s * 0.55; var k := smoothstep(0.55, 1.35, a); A.to(s, Vector3(0.15, -0.17 - 0.01 * s, -0.46 - 0.03 * sin(k * PI)), Vector3(0.10, -0.24, 0.96), Vector3(-1, 0.12 + 0.3 * sin(k * PI), 0), "slim" if k < 0.70 else ("open" if k < 0.93 else "relax")); A.slide_part(A.a[s], "sleeve", A.a[s].f * (-0.27 * (1.0 - k))); A.a[s].part.skin.visible = k > 0.24
		if tt > 0.62: once.call("b", func(): Sfx.ui("throw", -7))
		if tt > 1.17: once.call("c", func(): Sfx.ui("throw", -7))
		if tt > 1.36: once.call("d", func(): Sfx.ui("mine_place", -9))
		if tt > 1.92: once.call("e", func(): Sfx.ui("mine_place", -9)))
	# 3. перчатки: сначала правая, потом левая; кольцо на манжете защёлкивается
	for g in 2: await glove(A, g, c)
	# 4. сжать кулаки, проверить кисти, щиток вниз
	if not skip: var l := Sfx.say("c_suit"); G.hud.sub("КОСТЮМ", "Костюм «Панцирь» активирован. Герметизация завершена. Жизненные показатели в норме.", maxf(l + 0.4, 3.0))
	for k in d: d[k] = false
	var pz := pl.global_position
	await step(4.4, func(u: float, dt: float) -> void:
		var tt := u * 4.4; c.rotation = Vector3(lerpf(-0.20, 0.0, smoothstep(0.42, 0.7, u)), 0, sin(t * 1.3) * 0.004); hd.global_position = h2 + Vector3(-0.5 * W * smoothstep(0.62, 1.0, u), -0.18 * smoothstep(0.62, 1.0, u) + sin(t * 1.5) * 0.004, 0); pl.global_position = pz + Vector3(-0.5 * W * smoothstep(0.62, 1.0, u), 0, 0)
		if tt < 2.3:
			var w := smoothstep(0.9, 1.35, tt)
			for s in 2: A.to(s, Vector3(0.125, -0.13, -0.42), Vector3(0.28, -0.86, 0.42), Vector3(0.95, 0.10, -0.3).slerp(Vector3(-0.95, 0.12, 0.28).normalized(), clampf(w, 0.001, 0.98)), "open" if tt < 0.45 else ("fist" if tt < 1.0 else ("open" if tt < 1.45 else "fist")))
		else: A.away(0); A.away(1)
		if tt > 0.5: once.call("a", func(): Sfx.ui("switch", -8))
		if tt > 1.5: once.call("b", func(): Sfx.ui("switch", -6))
		if tt > 1.9: once.call("c", func(): Sfx.ui("land", -8); Sfx.ui("charge", -9))
		G.hud.boot = clampf((tt - 1.9) / 3.4, 0.0, 1.0))
	if skip: Sfx.voice.stop(); G.hud.sub("", "", 0)
	A.scene_off(); A.suit_on(true); G.hud.skip_a = 0.0; G.hud.fade_w = 0.0; G.hud.fade_k = 3.0; c.rotation = Vector3.ZERO; pl.global_position = Vector3(sp.x - (0.62 if not skip else 1.1) * W, fl + 0.2, sp.z); pl.reset_physics_interpolation(); pl.eye_h = 1.62; skip = false
	var tw := create_tween(); if G.hud.boot > 0.0: tw.tween_property(G.hud, "boot", 1.0, 1.9 * (1.0 - G.hud.boot) + 0.1)
	else: tw.tween_method(func(v: float): G.hud.boot = v, 0.24, 1.0, 1.6)
	tw.tween_callback(func(): G.hud.boot = 0.0)
func steam(p: Vector3, W := 1.0) -> void: Fx.parts(p, Vector3(-0.6 * W, 0.5, 0), {"n": 16, "life": 1.1, "v0": 0.5, "v1": 1.6, "g": 0.4, "damp": 1.6, "spread": 26.0, "size": 0.26, "smoke": true, "sc": [0.4, 2.0], "gc": [Color(0.85, 0.92, 1, 0.22), Color(0.85, 0.92, 1, 0)]})
func glove(A: Arms, g: int, c: Camera3D) -> void: # рука g всовывается в перчатку, вторая тянет её за раструб
	var r: Arms.Arm = A.a[g]; var o := 1 - g; var d := {"v": false, "k": false, "z": false}
	await step(1.75, func(u: float, dt: float) -> void:
		var tt := u * 1.75; var k := smoothstep(0.42, 1.05, tt); var s := 0.235 * (1.0 - k); var y := Vector3(0.34, -0.74, 0.50).normalized(); var P := Vector3(0.055, -0.15, -0.41)
		c.rotation = Vector3(-0.20, (0.05 if g == 0 else -0.05) * smoothstep(0, 0.3, u) * (1.0 - smoothstep(0.8, 1, u)), sin(t * 1.3) * 0.004)
		A.to(g, P + y * 0.02 * sin(k * PI), y, Vector3(-0.84, 0.50, 0.12), "open" if tt < 1.02 else "fist" if tt < 1.4 else "relax")
		if tt > 0.24: r.part.glove.visible = true; if not d.v: d.v = true; Sfx.ui("throw", -11)
		A.slide_part(r, "glove", -r.h.basis.y.normalized() * s)
		# вторая рука держит раструб: точка раструба в её зеркальных координатах
		var q := r.h * Vector3(-0.030, -0.005, 0.0) - r.h.basis.y.normalized() * s; q.x = -q.x; var hy := Vector3(0.62, -0.42, 0.66).normalized(); var pm := Vector3(-0.82, 0.55, 0.12); pm = (pm - hy * pm.dot(hy)).normalized()
		if tt < 1.36: A.to(o, q + hy * 0.098 - pm * 0.046, hy, pm.cross(hy), "pinch")
		else: A.to(o, Vector3(0.17, -0.27, -0.40), Vector3(0.2, -0.6, 0.75), Vector3(-0.8, 0.5, 0), "relax")
		if tt > 1.10 and not d.k: d.k = true; Sfx.ui("reload_shotgun", -2)
		if tt > 1.24 and not d.z: d.z = true; Sfx.ui("ui_h", -4); r.part.skin.visible = false; r.part.shirt.visible = false)
	if skip: r.part.glove.visible = true; r.part.skin.visible = false; r.part.shirt.visible = false; A.slide_part(r, "glove", Vector3.ZERO)
func arcs(d: float) -> void:
	for i in int(d * 9): get_tree().create_timer(i / 9.0, false).timeout.connect(func():
		if not G.in_cut: return
		var a := randf() * TAU; var c := Vector3(-4, -2.4, -167.3); Fx.arc(c + Vector3(cos(a), sin(a), 0) * 5.0, c + Vector3(cos(a + 1.5) * 5.0, sin(a + 1.5) * 5.0, randf() * 5.0), Color(0.5, 0.9, 1), 0.05, 0.12, 0.9); if randf() < 0.5: Fx.flash(c + Vector3(0, 0, 3), Color(0.5, 0.85, 1), 7, 26, 0.1); Sfx.at("spark", c, 4, 0.2, 90))
const PC := Vector3(-4, -2.4, -167.5) # середина кольца
var run := 0 # номер показа: отложенные события старой или пропущенной сцены не срабатывают
func at(d: float, f: Callable) -> void: var r := run; get_tree().create_timer(d, false).timeout.connect(func(): if r == run and G.in_cut and not skip: f.call())
func bpos(b: Boss, x: float, y: float, z: float) -> Vector3: return b.global_transform * Vector3(x, z, -y) # точка из осей анимации (вправо, вперёд, вверх)
func grip(b: Boss, x: float) -> void: # когти впиваются в кольцо
	var p := bpos(b, x, 0.75, 5.35); sh = 0.9; Sfx.at("boss_slam", p, -2, 0.05, 90); Sfx.at("clang", p, 6, 0.2, 90); Fx.flash(p, Color(0.6, 0.85, 1), 7, 14, 0.18); Fx.parts(p, Vector3(0, 0, 1), {"n": 44, "life": 0.9, "v0": 2.0, "v1": 9.0, "spread": 75.0, "size": 0.07, "stretch": 4.0}); Fx.parts(p, Vector3(0, -0.4, 1), {"n": 8, "life": 1.6, "v0": 0.5, "v1": 2.2, "spread": 80.0, "g": -0.6, "damp": 1.0, "size": 1.1, "smoke": true, "sc": [0.5, 1.7], "gc": [Color(0.35, 0.45, 0.55, 0.30), Color(0.3, 0.4, 0.5, 0)]})
	for i in 5: Fx.chunk(p, Vector3(randf_range(-2, 2), randf_range(-1, 3), randf_range(2, 6)), Vector3(0.05, 0.03, 0.09) * randf_range(0.7, 2.0), Rig.m(Color(0.2, 0.21, 0.2), 0.5, 0.7, p))
	at(0.25, func(): sh = 0.35)
func volley(n: Rig.R, b: Boss, d: float) -> void: # солдат бьёт очередями по боссу
	for i in int(d / 0.11): if fmod(i * 0.11, 0.62) < 0.42: at(i * 0.11 + randf() * 0.05, func():
		if not is_instance_valid(n) or n.has_meta("down"): return
		var o := n.global_position + Vector3(0, 1.36, 0) - n.global_basis.z * 0.75; var e := bpos(b, randf_range(-0.6, 0.6), 0.5, randf_range(3.0, 5.0)); Fx.tracer(o, e, Color(1, 0.7, 0.35, 0.9), 0.02, 0.06); Fx.flash(o, Color(1, 0.7, 0.35), 2.0, 5, 0.05); Fx.parts(o, (e - o).normalized(), {"n": 1, "life": 0.05, "v0": 0.1, "v1": 0.2, "size": 0.5, "g": 0.0}); Sfx.at("rifle", o, 0, 0.06, 70); n.play("shoot", 1.0, true)
		if randf() < 0.6: Fx.parts(e, Vector3(0, 0.3, 1), {"n": 7, "life": 0.35, "v0": 2.0, "v1": 7.0, "spread": 60.0, "size": 0.05, "stretch": 3.0, "gc": [Color(1.2, 0.8, 1.6, 1), Color(0.5, 0.2, 0.9, 0)]}))
func fling(n: Rig.R, v: Vector3) -> Rag: # солдата сбивает волной: дальше тело летит само
	if not is_instance_valid(n) or n.has_meta("down"): return null
	n.set_meta("down", 1); act.erase(n); n.set_all("rim", Vector3.ZERO); n.set_meta("blood", Vector3(0.24, 0.008, 0.006)); n.set_all("blood", Vector3(0.24, 0.008, 0.006)); for m in n.find_children("*", "MeshInstance3D", true, false): m.extra_cull_margin = 14.0
	var g := Rag.make(n, v); g.green = false; g.limp = true; Rag.gun_off(n, v * 0.8 + Vector3(randf_range(-2, 2), 1.5, randf_range(-1, 2)))
	for q in g.order: q.b.angular_velocity = Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * v.length() * 0.9
	return g
func impact(p: Vector3) -> void: # удар Привратника о пол
	sh = 1.7; G.hud.flash = 0.35; Sfx.ui("boss_slam", 6); Sfx.ui("blast_far", 2); Fx.flash(p + Vector3.UP, Color(0.7, 0.55, 1), 16, 26, 0.4)
	for i in 3: at(i * 0.09, func(): Fx.ring(p + Vector3.UP * (0.15 + i * 0.1), 9.0 + i * 4.0, Color(0.65, 0.5, 1, 0.8), 0.7 + i * 0.12, 0.5))
	Fx.parts(p, Vector3.UP, {"n": 40, "life": 2.2, "v0": 4.0, "v1": 12.0, "spread": 88.0, "flat": 0.9, "g": -0.6, "damp": 5.0, "size": 2.0, "r": 1.6, "smoke": true, "sc": [0.4, 1.9], "gc": [Color(0.34, 0.38, 0.44, 0.42), Color(0.25, 0.28, 0.33, 0)]}); Fx.parts(p, Vector3.UP, {"n": 60, "life": 1.1, "v0": 6.0, "v1": 17.0, "spread": 80.0, "size": 0.08, "stretch": 4.0, "r": 1.5})
	var m := Rig.m(Color(0.22, 0.23, 0.23), 0.6, 0.5, p); for i in 16: var a := randf() * TAU; Fx.chunk(p + Vector3(cos(a), 0.2, sin(a)) * 1.6, Vector3(cos(a) * randf_range(3, 9), randf_range(4, 10), sin(a) * randf_range(3, 9)), Vector3(randf_range(0.08, 0.30), randf_range(0.03, 0.08), randf_range(0.08, 0.36)), m)
	Fx.decal_floor(p)
func pre_boss() -> void:
	start(); run += 1; zone("Z8"); var b: Boss = G.main.boss; var B0 := Vector3(PC.x, -5.1, PC.z); var B1 := Vector3(-4, -9, -160.4); b.global_position = B0; b.rotation.y = PI; b.visible = false; b.shield = 0.0; G.main.portal_pow = 0.4; G.main.portal_eye = 0.0; Sfx.music("tension", -8, 0.6); G.shake(0.0)
	# 1. Отряд «Полюса» вбегает к порталу, поле разгоняется само
	var sq: Array = []; for q in [[-7.4, -146.2, -6.7, -156.0, 2.5], [-0.6, -145.0, -1.6, -156.6, 2.7], [-10.0, -148.0, -9.6, -157.6, 2.3], [3.0, -147.4, 2.0, -155.4, 2.4]]:
		var n := human("soldier", Vector3(q[0], -9, q[1]), 0, "run"); face(n, Vector3(q[2], 0, q[3])); sq.append(n); n.pace(Vector2(q[2] - q[0], q[3] - q[1]).length() / q[4]); n.ap.seek(randf() * n.ap.current_animation_length); var tw0: Tween = n.create_tween(); tw0.tween_property(n, "global_position", Vector3(q[2], -9, q[3]), q[4]); tw0.tween_callback(func(): n.play("idle"); face(n, Vector3(-4, 0, -166)))
	at(0.7, func(): Sfx.at("s_flank_1", sq[1].global_position, 3, 0.0, 60))
	at(1.6, func(): G.main.portal_pow = 1.15; G.main.dim = 0.62; sh = 0.4; arcs(7.0); Sfx.ui("portal_surge", 2); G.hud.flash = 0.25); at(2.0, func(): say("ВЕРА", "Лёша, поле растёт само! Кто-то открывает его с той стороны!", "c_boss1")); at(2.7, func(): G.main.portal_eye = 1.0)
	await shot(Vector3(-2.2, -7.75, -143.6), Vector3(-4, -4.6, -166), Vector3(-3.4, -7.9, -149.4), Vector3(-4, -3.6, -166), 3.9, 64, 52)
	# 2. Когти хватаются за кольцо
	b.visible = true; b.pose("emerge"); b.g.ap.speed_scale = 1.0; at(0.97, func(): grip(b, 3.9)); at(1.97, func(): grip(b, -3.9)); at(0.05, func(): Sfx.ui("boss_charge", 0))
	await shot(Vector3(-11.4, -5.6, -159.4), Vector3(-5.8, -0.6, -167), Vector3(-9.8, -3.6, -161.4), Vector3(-5.2, -0.9, -167), 2.9, 50, 42, 0.04)
	# 3. Он вытягивает себя наружу; солдаты открывают огонь
	Sfx.ui("boss_emerge", 3); G.main.portal_pow = 1.3; at(0.9, func(): Sfx.at("s_contact_2", sq[0].global_position, 6, 0.0, 80); for n in sq: volley(n, b, 2.6))
	await shot(Vector3(-3.0, -8.35, -152.6), Vector3(-4, -2.6, -167), Vector3(-3.7, -8.1, -154.2), Vector3(-4, -1.9, -167), 3.1, 54, 40)
	# 4. Прыжок и удар: отряд разлетается
	b.pose("jump"); G.main.portal_eye = 0.0; b.g.ap.speed_scale = 1.1; var tj := create_tween(); tj.tween_method(func(k: float): b.global_position = B0.lerp(B1, k) + Vector3.UP * 1.9 * 4.0 * k * (1.0 - k) * (1.0 - 0.45 * k), 0.0, 1.0, 0.82).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	var held: Array = []; at(0.82, func():
		b.global_position = B1; b.pose("land"); b.g.ap.speed_scale = 1.0; impact(B1 + Vector3(0, 0, 1.2)); Engine.time_scale = 0.32 * ts0; get_tree().create_timer(1.05, false, false, true).timeout.connect(func(): Engine.time_scale = ts0)
		var h := fling(sq[0], Vector3(0.3, 1.2, 0.8)); if h: h.hold = true; held.append(h)
		for i in [1, 2, 3]: var o: Vector3 = sq[i].global_position - B1; o.y = 0; fling(sq[i], o.normalized() * randf_range(6.5, 8.5) + Vector3.UP * randf_range(4.0, 5.5)); Sfx.at("soldier_die", sq[i].global_position if is_instance_valid(sq[i]) else B1, 2, 0.12, 60))
	at(1.7, func(): sh = 0.35)
	await shot(Vector3(4.6, -8.35, -152.8), Vector3(-3.6, -4.2, -165), Vector3(3.6, -8.1, -152.0), Vector3(-3.8, -6.6, -160), 2.5, 62, 54, -0.03)
	Engine.time_scale = ts0; sh = 0.15
	# 5. Поднимает уцелевшего, разглядывает и бросает
	keylight(Vector3(-7.6, -5.2, -153.8), Color(0.66, 0.76, 1.0), 2.2, 11.0); keylight(Vector3(0.6, -6.8, -155.0), Color(0.75, 0.5, 1.0), 1.0, 9.0)
	b.pose("lift"); var hb: int = b.g.skel.find_bone("hand_R") if b.g else -1; var lifted := {"t": 0.0}; var th := create_tween(); th.tween_method(func(t0: float):
		if held.is_empty() or hb < 0 or not is_instance_valid(held[0]): return
		var g: Rag = held[0]; if t0 > 3.12: if g.kt != null: g.carry(null); g.hold = false; g.P.chest.b.linear_velocity = Vector3(4.5, 5.0, 15.0); g.P.hips.b.linear_velocity = Vector3(4.0, 5.5, 14.0); Sfx.at("soldier_die", g.center(), 6, 0.05, 80)
		if t0 < 0.62 or t0 > 3.12: return
		var H := b.g.skel.global_transform * b.g.skel.get_bone_global_pose(hb); var pal := H.origin + H.basis.y.normalized() * 0.62; var k := smoothstep(0.62, 0.95, t0); var up := Basis.looking_at(Vector3(0, 0, 1), Vector3.UP).rotated(Vector3.UP, 0.5 + 0.25 * sin(t0 * 5.0)); var c0: Transform3D = g.P.chest.b.global_transform
		if g.kt == null: g.carry(c0); Sfx.at("soldier_pain", pal, 5, 0.05, 80); Sfx.at("flesh_hit", pal, 4)
		g.kt = Transform3D(c0.basis.orthonormalized().slerp(up, 0.12), c0.origin.lerp(pal, k if k < 0.99 else 1.0)), 0.0, 4.2, 4.2)
	at(0.2, func(): Sfx.at("s_down_1", Vector3(0, -8, -150), 4, 0.0, 80)); at(1.5, func(): Sfx.at("boss_charge", b.core(), 2, 0.05, 90))
	await shot(Vector3(-8.8, -8.4, -153.2), Vector3(-4.7, -7.3, -159.0), Vector3(-7.6, -7.3, -151.7), Vector3(-4.3, -4.2, -160.0), 3.55, 52, 47, 0.03)
	# 6. Рёв и имя
	b.pose("howl"); at(0.8, func(): Sfx.ui("boss_roar", 6); sh = 1.5; G.hud.flash = 0.22; G.main.portal_pow = 1.35; Fx.parts(b.core() + Vector3(0, 1.4, 1.2), Vector3(0, -0.1, 1), {"n": 26, "life": 1.3, "v0": 5.0, "v1": 13.0, "spread": 34.0, "g": 0.0, "damp": 3.0, "size": 0.9, "smoke": true, "sc": [0.4, 2.0], "gc": [Color(0.55, 0.45, 0.85, 0.22), Color(0.4, 0.4, 0.7, 0)]}); G.hud.title("ПРИВРАТНИК", "он держал дверь с той стороны", 0.76))
	at(0.9, func(): for i in 26: Fx.shard(Vector3(randf_range(-9, 1), randf_range(-1, 2), randf_range(-158, -153)), Vector3(randf_range(-0.6, 0.6), randf_range(-2, 0), randf_range(-0.6, 0.6)), randf_range(0.05, 0.16)))
	at(2.35, func(): sh = 0.4; G.hud.title(""))
	await shot(Vector3(-2.6, -7.7, -153.4), Vector3(-4, -5.0, -160), Vector3(-3.4, -6.7, -154.6), Vector3(-4, -4.35, -160), 3.5, 54, 41, 0.05)
	# 7. Поле смыкается вокруг него; Лёша один у входа
	b.pose("idle"); var MP: Vector3 = Vector3(G.player.global_position.x, -9, minf(G.player.global_position.z, -140.0)); var me := human("suit", MP, 0); face(me, b.global_position); lamp(me); var ts := create_tween(); ts.tween_property(b, "shield", 1.0, 1.1).set_delay(0.25); at(0.25, func(): Sfx.ui("coil", 2); Fx.flash(b.core(), Color(0.5, 0.8, 1), 10, 24, 0.4))
	await shot(Vector3(-1.2, -3.2, -166.4), MP + Vector3(0.4, 1.6, 0), Vector3(-1.9, -3.7, -165.8), MP + Vector3(0.0, 1.5, 0), 2.3, 46, 36)
	run += 1; tj.kill(); th.kill(); ts.kill(); Engine.time_scale = ts0; G.main.dim = 1.0; G.main.portal_eye = 0.0; for h in held: if is_instance_valid(h): h.carry(null); h.hold = false
	b.visible = true; b.global_position = Vector3(-4, -9, -161); b.shield = 1.0; b.rotation.y = PI; b.pose("idle"); if b.g and b.g.ap: b.g.ap.speed_scale = 1.0
	G.main.portal_pow = 0.8; finish()
func ending() -> void:
	start(); run += 1; zone("Z8"); var b: Boss = G.main.boss; var P := PC; sh = 0.7; Sfx.ui("boss_die", 5); G.main.portal_pow = 1.3; arcs(9.0); b.beam.visible = false; b.shield = 0; var B := b.global_position; B = Vector3(clampf(B.x, -10.0, 2.0), -9, clampf(B.z, -160.0, -150.0)); b.global_position = B; b.rotation.y = PI; b.pose("stun"); var p: Vector3 = b.core()
	# 1. Ядро трескается
	for i in 7: at(0.2 + i * 0.33, func(): var c := b.core() + Vector3(randf_range(-0.8, 0.8), randf_range(-0.6, 1.4), 0.6); Fx.flash(c, Color(0.8, 0.5, 1), 8, 12, 0.12); Fx.parts(c, Vector3(randf_range(-1, 1), randf_range(-0.2, 1), 1), {"n": 22, "life": 0.7, "v0": 3.0, "v1": 11.0, "spread": 24.0, "size": 0.08, "stretch": 4.0, "gc": [Color(1.6, 0.9, 2.4, 1), Color(0.6, 0.2, 1.0, 0)]}); Fx.arc(c, c + Vector3(randf_range(-3, 3), randf_range(-2, 3), randf_range(0, 2)), Color(0.8, 0.5, 1), 0.04, 0.14, 0.7); Sfx.at("spark", c, 3, 0.2, 90))
	keylight(p + Vector3(3.4, 1.2, 4.6), Color(0.66, 0.76, 1.0), 1.8, 11.0); await shot(p + Vector3(4.6, -2.0, 7.2), p + Vector3(0, -0.6, 0), p + Vector3(2.8, -1.7, 5.8), p + Vector3(0, -0.5, 0), 2.6, 54, 46)
	# 2. Портал тянет его обратно: когти скребут по полу
	b.pose("drag"); Sfx.ui("portal_surge", 4); sh = 0.55; var E := Vector3(PC.x, -9, PC.z + 3.4); var tw := create_tween(); tw.tween_property(b, "global_position", E, 2.5).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	for i in 34: at(i * 0.07, func(): var q := bpos(b, [1.4, -1.4][i % 2] + randf_range(-0.2, 0.2), 3.1, 0.12); Fx.parts(q, Vector3(0, 0.7, 1), {"n": 9, "life": 0.5, "v0": 2.0, "v1": 8.0, "spread": 26.0, "size": 0.05, "stretch": 4.0}); if i % 3 == 0: Sfx.at("clang", q, -2, 0.25, 70); Fx.flash(q, Color(1, 0.7, 0.4), 2.5, 5, 0.06))
	say("ВЕРА", "Поле схлопывается! Держись за что-нибудь!", "c_end1"); await shot(Vector3(B.x + 1.2, -8.55, B.z + 6.4), B + Vector3(0, 1.8, 0), Vector3(B.x * 0.6 - 1.2, -8.4, B.z + 4.6), Vector3(-4, -6.4, -164.4), 2.5, 58, 46, -0.04)
	# 3. Последний раз цепляется за кольцо и рассыпается
	tw.kill(); b.global_position = Vector3(PC.x, -5.1, PC.z); G.main.portal_pow = 1.4; G.main.portal_eye = 1.0; G.main.eye = 1.0; if b.g and b.g.ap: b.g.play("emerge", 1.0, true); b.g.ap.seek(5.3, true); b.g.ap.speed_scale = -1.05
	Sfx.ui("boss_pain", 6); sh = 0.8; at(0.05, func(): grip(b, 3.9); grip(b, -3.9); sh = 0.8); var td := create_tween(); td.tween_method(func(v: float): if b.g: b.g.set_all("dissolve", v), 0.0, 1.0, 1.35).set_delay(1.05)
	await shot(Vector3(-7.6, -6.6, -157.4), Vector3(-4, -1.6, -167), Vector3(-5.4, -4.6, -159.6), Vector3(-4, -1.4, -167), 2.5, 52, 38, 0.05)
	run += 1; td.kill(); b.visible = false; G.main.portal_eye = 0.0
	G.main.portal_pow = 0.02; G.hud.flash = 1.0; Sfx.ui("explode", 4); Sfx.ui("blast_far", 5); sh = 1.6; Fx.explode(P + Vector3(0, 0, 2), 0, 1); await shot(Vector3(2, -7, -146), P, Vector3(3, -6.6, -143), P, 2.2, 60, 70, 0.1); G.hud.fade_w = 1.0; G.hud.fade_k = 0.8; await wait(1.8); b.visible = false
	finish(); G.hud.fade = 1.0; G.hud.fade_w = 1.0
func arrive() -> void: # по ту сторону: лёжа на дне, вода висит над головой
	start(); run += 1; zone("Z9"); G.main.portal_pow = 0.25; var s: Vector3 = G.level.marks.start9; Sfx.ambience("amb_beyond", -9); Sfx.music("beyond", -9); if Abyss.levi: Abyss.levi.t = 0.20
	cam.current = true; cam.fov = 74; G.hud.fade = 1.0; G.hud.fade_w = 0.0; G.hud.fade_k = 0.35; var A := Transform3D(Basis.IDENTITY, s + Vector3(0.3, 0.32, 0.4)).looking_at(s + Vector3(-3.0, 30.0, -9.0)); var B := Transform3D(Basis.IDENTITY, s + Vector3(0.1, 0.75, 0.2)).looking_at(s + Vector3(0.5, 9.0, -14.0)); at(1.2, func(): say("ВЕРА", "Лёша?.. Твой сигнал идёт с той стороны. Я слышу, как ты дышишь. Только не останавливайся.", "c_over1"))
	at(2.6, func(): Sfx.ui("whale", -2)); G.player.arms.visible = false
	await step(8.2, func(u: float, _dt: float) -> void: cam.global_transform = A.interpolate_with(B, smoothstep(0.45, 1.0, u)); cam.rotate_object_local(Vector3.FORWARD, 0.34 * (1.0 - u) + sin(t * 0.9) * 0.012); cam.rotate_object_local(Vector3.RIGHT, sin(t * 1.5) * 0.010))
	var pl := human("suit", s, 0.0); lamp(pl); keylight(s + Vector3(1.6, 2.2, 1.8), Color(0.45, 0.8, 1.0), 2.6, 6.0); keylight(s + Vector3(-2.2, 2.6, -1.6), Color(1.0, 0.8, 0.55), 1.8, 6.0); await shot(s + Vector3(2.3, 0.75, -4.6), s + Vector3(-0.2, 1.45, 0.4), s + Vector3(-1.4, 1.5, -5.4), s + Vector3(0, 1.8, 1.0), 4.6, 50, 44)
	G.hud.title("ПО ТУ СТОРОНУ", "", 0.80); await shot(s + Vector3(1.5, 1.5, 2.9), s + Vector3(0, 3.0, -26), s + Vector3(-0.4, 5.6, 1.6), s + Vector3(0, 2.6, -60), 5.4, 58, 66); G.player.arms.visible = true
	finish()
func leave(_a: Node = null) -> void: # прыжок в кольцо под падающим океаном
	start(); run += 1; zone("Z9"); var g: Vector3 = Abyss.gate.global_position; var p: Vector3 = G.player.cam.global_position; Sfx.ui("portal_surge", 4); sh = 1.0; await shot(p, g, g + Vector3(0, -0.6, -0.4), g + Vector3(0, 0, 6), 0.95, 78, 104, 0.25); G.hud.flash = 1.0; Sfx.ui("splash", 5); Sfx.ui("blast_far", 3); G.hud.fade_w = 1.0; G.hud.fade_k = 2.4; await wait(1.9); finish(); G.hud.fade = 1.0; G.hud.fade_w = 1.0
func rise() -> void: # из чёрной воды наверх: сияние, багровый юг и огни станции
	start(); run += 1; X = Vector3(800, 0, 0); zone("ZS"); Surface.set_storm(0.12); var M: Dictionary = G.level.marks; var h: Vector3 = M.hole; var s: Vector3 = M.startx; Sfx.ambience("amb_wind", -10); Sfx.music("cold", -10); G.player.arms.visible = false; storm(true)
	cam.current = true; cam.fov = 82; G.hud.fade = 1.0; G.hud.fade_w = 1.0; Sfx.ui("splash", -8, 0.0); cam.global_transform = Transform3D(Basis.IDENTITY, h + Vector3(0, -0.3, 0)).looking_at(h + Vector3(-3, 9, -9)); await wait(1.1)
	G.hud.flash = 0.7; G.hud.fade = 0.0; G.hud.fade_w = 0.0; Sfx.ui("splash", 5); for i in 3: Fx.parts(h + Vector3(0, -0.4, 0), Vector3.UP, {"n": 40, "life": 1.0, "v0": 2.0, "v1": 6.5, "spread": 42.0, "r": 0.7, "size": 0.05, "stretch": 2.5, "gc": [Color(0.55, 0.78, 1, 0.9), Color(0.4, 0.6, 1, 0)]})
	var A := Transform3D(Basis.IDENTITY, h + Vector3(0, -0.10, 0)).looking_at(h + Vector3(-3, 10, -9)); var B := Transform3D(Basis.IDENTITY, h + Vector3(-0.7, 1.15, -1.3)).looking_at(h + Vector3(-14, 3.4, -44)); at(0.9, func(): say("ВЕРА", "Лёша? Датчики видят тебя на поверхности. Вертолёт будет через двадцать минут.", "c_end2"))
	await step(6.4, func(u: float, _dt: float) -> void: cam.global_transform = A.interpolate_with(B, smoothstep(0.22, 0.9, u)); cam.rotate_object_local(Vector3.FORWARD, 0.22 * (1.0 - u) * sin(t * 1.4) + 0.10 * (1.0 - u)); cam.rotate_object_local(Vector3.RIGHT, sin(t * 1.9) * 0.012))
	var pl := human("suit", s, 0.0); face(pl, M.yard); lamp(pl); keylight(s + Vector3(-2.4, 2.4, 2.6), Color(1.0, 0.48, 0.32), 2.0, 7.0); keylight(s + Vector3(2.2, 2.0, -1.8), Color(0.45, 0.70, 1.0), 1.4, 6.0); var f: Vector3 = (M.yard - s); f.y = 0; f = f.normalized(); var r := f.cross(Vector3.UP); await shot(s + f * 3.4 + r * 0.9 + Vector3(0, 0.55, 0), s + Vector3(0, 1.35, 0), s + f * 2.6 - r * 0.8 + Vector3(0, 1.35, 0), s + Vector3(0, 1.6, 0), 4.4, 46, 40)
	G.hud.title("ПОВЕРХНОСТЬ", "78° с. ш.   Полдень. Полярная ночь", 0.80); await shot(s - f * 2.6 + r * 0.8 + Vector3(0, 1.3, 0), s + f * 20.0 + Vector3(0, 2.6, 0), s - f * 4.4 - r * 1.3 + Vector3(0, 2.5, 0), s + f * 30.0 + Vector3(0, 1.4, 0), 6.0, 50, 58); G.player.arms.visible = true
	finish(); X = Vector3(400, 0, 0)
func outro(a: Node) -> void: # посадка, взлёт в багровый полдень и человек на снегу
	start(); run += 1; sh = 0; X = Vector3(800, 0, 0); zone("ZS"); storm(true); Surface.set_storm(0.22); a.snow.visible = false; var h: Surface.Heli = a.heli; var M: Dictionary = G.level.marks; var P: Vector3 = M.pad; Sfx.ambience("amb_wind", -12); Sfx.music("ending", -7); G.hud.fade = 1.0; G.hud.fade_w = 0.0; G.hud.fade_k = 1.2; h.global_position = P; h.rotation = Vector3(0, deg_to_rad(-62), 0); h.down = true; h.k = 1.0
	var side: Vector3 = -h.global_basis.x; var s0 := Surface.on_ground(P + side * 9.0 + Vector3(0, 0.5, -3.0)); var nose: Vector3 = -h.global_basis.z; s0 = Surface.on_ground(P + side * 9.0 + nose * 7.0 + Vector3(0, 0.5, 0)); var s1 := Surface.on_ground(P + side * 1.7 + nose * 3.9 + Vector3(0, 0.5, 0)); var pl := human("suit", s0, 0.0, "walk"); lamp(pl); face(pl, s1); walk_to(pl, s1, 4.6); get_tree().create_timer(4.6, false).timeout.connect(func(): if is_instance_valid(pl): pl.visible = false); keylight(P + side * 5.0 + Vector3(0, 3.0, 2.0), Color(1.0, 0.62, 0.42), 2.2, 10.0)
	say("ВЕРА", "Я тебя вижу. Садись, Лёша. Всё закончилось.", "c_end4"); await shot(P + side * 19.0 + Vector3(2.0, 1.0, 8.0), P + side * 2.0 + Vector3(0, 2.6, 0), P + side * 16.0 + Vector3(1.0, 1.5, 9.5), P + nose * 1.5 + Vector3(0, 2.7, 0), minf(vl("c_end4", 4.6), 6.0), 52, 42); pl.visible = false
	h.leave(); Sfx.at("thump", P, 2); var c0 := P + side * 11.0 + Vector3(3.0, 1.0, -9.0); await step(6.2, func(u: float, _dt: float) -> void: cam.fov = lerpf(62, 48, u); cam.global_transform = Transform3D(Basis.IDENTITY, c0 + Vector3(0, u * 1.2, 0)).looking_at(h.global_position + Vector3(0, 2.6, 0)))
	var op := Surface.on_ground(M.yard + Vector3(-1.5, 1.0, 4.5)); var ob := human("observer", op, 0.0); face(ob, h.global_position); ob.play("tie"); var o: Vector3 = ob.global_position; var fw: Vector3 = -ob.global_basis.z; var rt: Vector3 = ob.global_basis.x; say("НЕИЗВЕСТНЫЙ", "Объект потерян. Свидетель жив. Он нам ещё пригодится.", "c_end3"); keylight(o - fw * 1.2 + rt * 1.4 + Vector3(0, 2.2, 0), Color(1.0, 0.45, 0.35), 1.6, 5.0); await shot(o - fw * 3.0 + rt * 1.0 + Vector3(0, 0.55, 0), o + fw * 6.0 + Vector3(0, 4.3, 0), o - fw * 2.5 + rt * 0.8 + Vector3(0, 0.7, 0), o + fw * 6.0 + Vector3(0, 3.7, 0), 3.6, 52, 44)
	ob.play("talk"); keylight(o + fw * 1.5 + rt * 1.1 + Vector3(0, 2.2, 0), Color(1.0, 0.72, 0.58), 0.9, 4.0); keylight(o - fw * 1.0 - rt * 0.9 + Vector3(0, 2.0, 0), Color(0.35, 0.7, 1.0), 2.2, 3.0); await shot(o + fw * 1.75 + rt * 0.55 + Vector3(0, 1.62, 0), o + Vector3(0, 1.66, 0), o + fw * 1.35 + rt * 0.3 + Vector3(0, 1.66, 0), o + Vector3(0, 1.69, 0), 3.4, 32, 27)
	G.hud.flash = 0.5; Fx.flash(o + Vector3(0, 1.2, 0.6), Color(0.4, 0.8, 1), 8, 9, 0.35); Sfx.ui("coil", -4); ob.visible = false; await shot(o + fw * 1.35 + rt * 0.3 + Vector3(0, 1.66, 0), o + Vector3(0, 1.69, 0), o + fw * 1.6 + rt * 0.4 + Vector3(0, 2.4, 0), o + Vector3(0, 3.4, 0) - fw * 5.0, 2.4, 34, 46); G.hud.fade_w = 1.0; G.hud.fade_k = 0.7; await wait(1.8)
	finish(); G.hud.fade = 1.0; G.hud.fade_w = 1.0; X = Vector3(400, 0, 0)

# ---------- «Ледокол» ----------
func ship_heli(p: Vector3, yw: float) -> Node3D: # тот самый вертолёт на палубе бака
	var h := Surface.Heli.new(); h.free = true; h.down = false; G.level.add_child(h); h.global_position = p; h.rotation = Vector3(0, yw, 0); act.append(h); return h
func brig() -> void: # вертолёт садится не туда, куда обещали
	start(); run += 1; zone("ZE"); X = Vector3(1200, 0, -130); G.hud.fade = 1.0; G.hud.fade_w = 0.0; G.hud.fade_k = 0.8; Sfx.ambience(Sfx.alt("amb_sea", "amb_wind"), -9); Sfx.music("tension", -9, 1.0); G.player.arms.visible = false; storm(true); var a: Node = G.main.act; if a.kr == null: a.boss_on()
	var h := ship_heli(Vector3(1140, 44, -236), 0.0); var H := Vector3(1200, 8.0, -122.5); var th := create_tween(); th.tween_method(func(u: float) -> void:
		var e := 1.0 - pow(1.0 - u, 2.0); var p: Vector3 = Vector3(1132, 46, -250).lerp(H + Vector3(0, 15, -10), e); p.x += sin(e * PI) * 14.0; var f: Vector3 = p - h.global_position; if f.length() > 0.01 and u < 0.97: h.rotation.y = lerp_angle(h.rotation.y, atan2(-f.x, -f.z), 0.05)
		h.global_position = p; h.rotation.x = -0.16 * (1.0 - u), 0.0, 1.0, 13.5)
	h.rotation.y = -2.5; at(1.4, func(): G.hud.title("ЛЕДОКОЛ", "Атомоход «Надежда»   Карское море", 0.78)); at(6.2, func(): G.hud.title(""))
	await shot(Vector3(1166, 5.0, -214), Vector3(1200, 13, -140), Vector3(1177, 9.5, -201), Vector3(1200, 15, -130), 6.6, 52, 44)
	var L := []; for q in [[1194.6, -118.6, 150], [1205.2, -119.4, 205], [1193.6, -125.0, 120]]: var n := human("soldier", Vector3(q[0], 8, q[1]), 0.0); face(n, H + Vector3(0, 0, -3)); L.append(n)
	var ob := human("observer", Vector3(1201.6, 8, -116.2), 0.0); face(ob, H); keylight(Vector3(1198, 11.5, -119), Color(0.6, 0.75, 1.0), 1.8, 10.0); say("ВЕРА · ЭФИР", "Лёша, это не спасатели! Меня встретили те же люди. Не садись на корабль!", "c_ship1")
	await shot(Vector3(1203.6, 9.5, -113.6), Vector3(1199, 14.5, -128), Vector3(1202.7, 9.6, -114.2), Vector3(1199.6, 12.4, -127), vl("c_ship1", 5.4), 60, 50)
	th.kill(); h.global_position = H + Vector3(0, 0, -4.5); h.rotation = Vector3(0, 0.3, 0); ob.play("talk"); var o: Vector3 = ob.global_position; var fw: Vector3 = -ob.global_basis.z; var rt: Vector3 = ob.global_basis.x; keylight(o + fw * 1.5 + rt * 1.0 + Vector3(0, 2.1, 0), Color(1.0, 0.75, 0.6), 1.0, 4.0); keylight(o - fw * 1.0 - rt * 0.9 + Vector3(0, 2.0, 0), Color(0.35, 0.7, 1.0), 2.2, 3.0)
	say("НЕИЗВЕСТНЫЙ", "Добро пожаловать на борт «Надежды». Костюм мы пока снимем.", "c_ship2"); await shot(o + fw * 1.9 + rt * 0.5 + Vector3(0, 1.62, 0), o + Vector3(0, 1.66, 0), o + fw * 1.35 + rt * 0.25 + Vector3(0, 1.66, 0), o + Vector3(0, 1.69, 0), vl("c_ship2", 4.4), 34, 27)
	G.hud.flash = 0.5; Sfx.ui("flesh_hit", 4); G.hud.fade = 1.0; G.hud.fade_w = 1.0; await wait(1.5); for n in act: if is_instance_valid(n): n.queue_free()
	act.clear(); storm(false); zone("ZA"); Sfx.ambience(Sfx.alt("amb_ship", "amb_hall"), -10); Sfx.music("", 0, 1.0); G.player.arms.visible = true; var s: Vector3 = G.level.marks.startZA
	if not skip: # камера: лампа, решётка, часовой уходит по коридору
		var gd := human("soldier", G.level.marks.guard, 90.0); G.hud.fade_w = 0.0; G.hud.fade_k = 1.0; G.hud.eyes = 1.0; var tw := create_tween(); tw.tween_property(G.hud, "eyes", 0.5, 0.9); tw.tween_property(G.hud, "eyes", 0.95, 0.4); tw.tween_property(G.hud, "eyes", 0.25, 0.8); tw.tween_property(G.hud, "eyes", 0.7, 0.25); tw.tween_property(G.hud, "eyes", 0.0, 1.0)
		at(4.4, func(): if is_instance_valid(gd): walk_to(gd, G.level.marks.guard + Vector3(1.0, 0, -3.6), 3.4); Sfx.at("step_metal", gd.global_position, -2)); await wake(s, -PI / 2)
	G.player.arms.scene_off(); hands_home(); G.player.arms.suit_on(false); G.hud.eyes = 0.0; G.hud.fade_w = 0.0; G.hud.fade_k = 2.0; X = Vector3(400, 0, 0); finish()
func vera() -> void: # рубка: наконец лицом к лицу
	start(); run += 1; G.level.cur = "ZD"; zone("ZD"); G.level.force_vis = ["ZD", "ZE"]; G.level.zones["ZE"].root.visible = true; var a: Node = G.main.act; var V: Vector3 = G.level.marks.zd_vera; var B := Vector3(1200, 11.6, -107.5); Sfx.music("ending", -10, 1.0); for e in get_tree().get_nodes_in_group("corpse"): if e.global_position.distance_to(V) < 2.4: e.visible = false
	G.player.arms.visible = false; var ve := human("vera", V, 180.0); var me := human("suit", V + Vector3(-1.5, 0, 0.5), 0.0); lamp(me); face(ve, me.global_position); face(me, ve.global_position); var v0: Vector3 = ve.global_position; var fw: Vector3 = -ve.global_basis.z; var rt: Vector3 = ve.global_basis.x; keylight(v0 + fw * 1.3 + rt * 0.9 + Vector3(0, 2.0, 0), Color(1.0, 0.80, 0.64), 0.26, 4.5); keylight(v0 - fw * 0.9 - rt * 0.8 + Vector3(0, 2.0, 0), Color(0.4, 0.65, 1.0), 0.5, 3.5)
	say("ВЕРА", "Лёша… Живой. Я считала твои шаги по датчикам. Боялась сбиться.", "c_vera1"); await shot(v0 + fw * 3.4 + rt * 1.5 + Vector3(0, 1.55, 0), v0 + fw * 0.6 + Vector3(0, 1.45, 0), v0 + fw * 2.6 + rt * 1.1 + Vector3(0, 1.55, 0), v0 + fw * 0.5 + Vector3(0, 1.5, 0), vl("c_vera1", 4.6), 46, 40)
	ve.play("talk"); say("ВЕРА", "Они вывозят кристаллы. Сорок ящиков уже в Посёлке, на берегу. Там живут люди, Лёша. Две тысячи человек.", "c_vera2"); await shot(v0 + fw * 1.55 + rt * 0.35 + Vector3(0, 1.58, 0), v0 + Vector3(0, 1.58, 0), v0 + fw * 1.25 + rt * 0.2 + Vector3(0, 1.60, 0), v0 + Vector3(0, 1.60, 0), vl("c_vera2", 7.0), 33, 29)
	var W := Vector3(1201.4, 13.1, -112); say("ВЕРА", "А океан идёт за своим. Он не воюет с нами. Он всё забирает обратно.", "c_vera3"); await shot(Vector3(1203.9, 13.35, -107.4), W + Vector3(0, 0.2, -20), Vector3(1202.6, 13.2, -107.6), W + Vector3(-0.6, 0.0, -20), vl("c_vera3", 5.0) * 0.72, 56, 48)
	if a.kr == null: a.boss_on()
	Sfx.ui("tent_slam_1", 6); Sfx.ui("groan", 5); sh = 1.3; G.hud.flash = 0.12; for i in [1, 0]: a.kr.tents[i].rise(); a.kr.tents[i].set_process(true)
	at(0.9, func(): sh = 0.4; say("ВЕРА", "Он здесь. Прямо под нами!", "c_vera4")); face(ve, W + Vector3(0, 0, -20)); await shot(Vector3(1202.6, 13.2, -107.6), W + Vector3(-0.6, 0.0, -20), Vector3(1202.2, 13.3, -109.2), W + Vector3(3.0, 3.4, -14), maxf(3.6, vl("c_vera4", 2.4) + 0.9), 52, 60, 0.04)
	for i in 2: var k = a.kr.tents[i]; k.st = "hidden"; k.mi.visible = false; for s in k.segs: s.collision_layer = 0; s.remove_from_group("hurt")
	G.player.arms.visible = true; act.erase(ve); a.vera = ve; ve.play("idle"); finish()
func kraken() -> void: # хозяин полыньи поднимается вокруг корабля
	start(); run += 1; zone("ZE"); G.level.force_vis = ["ZE"]; var a: Node = G.main.act; var K: Kraken = a.kr; X = Vector3(1200, 0, -130); storm(true); Sfx.music("", 0, 0.8); Sfx.ambience(Sfx.alt("amb_sea", "amb_wind"), -10); var p: Vector3 = G.level.marks.ze_mid + Vector3(0, -0.95, 1.5); var pl := human("suit", p, 0.0); lamp(pl); keylight(p + Vector3(1.6, 2.4, 1.8), Color(0.5, 0.75, 1.0), 1.8, 6.0); var N := G.level.marks.ze_tip as Vector3
	# 1. груз на кране: кристаллы звенят, лёд отвечает
	at(1.0, func(): Sfx.at("crystal_1", N, 6, 0.0, 200)); at(2.2, func(): Sfx.ui("ice_crack", 4); sh = 0.5; Sfx.ui("whale", 0)); await shot(p + Vector3(-2.2, 2.7, 4.2), N + Vector3(0, -6.0, 0), p + Vector3(-1.5, 2.2, 3.0), N + Vector3(0, -4.0, 0), 3.6, 58, 48)
	# 2. щупальца встают над бортами
	Sfx.music(Sfx.alt("mus_kraken", "mus_boss").trim_prefix("mus_"), -7, 0.6); for i in 4: at(0.15 + [0.0, 0.5, 0.95, 1.3][i], func(): K.tents[i].rise(); sh = 1.0)
	at(2.4, func(): sh = 0.35); await shot(p + Vector3(0.4, 2.0, 5.8), Vector3(1200, 12.0, -136), p + Vector3(0.0, 1.2, 4.2), Vector3(1200, 17.0, -134), 3.9, 74, 68, 0.03)
	# 3. голова за форштевнем
	K.head.go("rise"); Sfx.at("kraken_roar", K.head.mouth(), 12, 0.0, 300); sh = 1.6; at(1.0, func(): G.hud.flash = 0.18; G.hud.title("ХОЗЯИН ПОЛЫНЬИ", "он пришёл за своим", 0.78)); at(2.2, func(): sh = 0.8)
	await shot(Vector3(1201.4, 10.4, -142.0), Vector3(1200, 9.0, -165), Vector3(1200.5, 11.2, -148.5), Vector3(1200, 12.0, -165), 4.6, 62, 50, -0.03)
	G.hud.title(""); K.head.go("dive"); sh = 0.4; await shot(Vector3(1194.4, 17.5, -148.6), p + Vector3(0, 1.2, 0), Vector3(1195.4, 15.5, -145.0), p + Vector3(0, 1.2, 0), 2.6, 44, 38)
	run += 1; X = Vector3(400, 0, 0); K.head.st = "hidden"; K.head.visible = false; for i in 4: var k: Kraken.Tent = K.tents[i]; k.st = "hidden"; k.mi.visible = false; k.gl.light_energy = 0.0; for s in k.segs: s.collision_layer = 0; if s.is_in_group("hurt"): s.remove_from_group("hurt")
	finish()
func town(_a: Node = null) -> void: # льды отпускают корабль, а впереди — море над Посёлком
	start(); run += 1; zone("ZE"); G.level.force_vis = ["ZE"]; X = Vector3(1200, 0, -130); storm(true); Sfx.music("ending", -7); G.hud.fade = 1.0; G.hud.fade_w = 0.0; G.hud.fade_k = 0.9; Ship.make_town(); var p := Vector3(1200.4, 8, -151.6); var me := human("suit", p, 0.0); var ve := human("vera", p + Vector3(1.25, 0, 0.25), 0.0); lamp(me); keylight(p + Vector3(2.2, 2.4, 1.8), Color(1.0, 0.86, 0.74), 1.3, 6.0); keylight(p + Vector3(-1.8, 2.4, -1.6), Color(0.4, 0.7, 1.0), 1.8, 6.0)
	say("ВЕРА", "Отпустил. Взял своё и ушёл.", "c_town1"); await shot(p + Vector3(2.9, 1.5, 4.6), p + Vector3(0.6, 1.3, 0), p + Vector3(2.2, 1.55, 3.5), p + Vector3(0.6, 1.4, -1), maxf(4.4, vl("c_town1", 3.0) + 1.0), 48, 42)
	ve.play("reach"); say("ВЕРА", "Лёша… Это Посёлок. Почему вода… наверху?", "c_town2"); await shot(p + Vector3(0.9, 1.75, 3.2), Vector3(1200, 9.5, -230), p + Vector3(0.7, 2.3, 1.6), Vector3(1200, 34, -230), maxf(6.0, vl("c_town2", 4.0) + 1.4), 56, 62)
	Sfx.ui("whale", 0); await shot(Vector3(1203, 13.5, -146), Vector3(1200, 30, -230), Vector3(1203, 21, -140), Vector3(1200, 44, -230), 6.4, 60, 70); G.hud.title(""); G.hud.fade_w = 1.0; G.hud.fade_k = 0.7; await wait(1.8)
	if Ship.town: Ship.town.queue_free(); Ship.town = null
	finish(); G.hud.fade = 1.0; G.hud.fade_w = 1.0; X = Vector3(400, 0, 0)


# ---------- «Посёлок» ----------
func w5(m: String) -> Vector3: return Flip.W(G.level.marks[m])
func all5() -> void:
	G.level.cur = "ZT"; G.level.force_vis = ["ZT", "ZO", "ZU", "ZV"]
	for k in G.level.zones: G.level.zones[k].root.visible = k in G.level.force_vis
	for m in get_tree().get_nodes_in_group("dynmat"): G.level.retint(m)
func yard() -> void: # море над крышами: въезд в Посёлок
	start(); run += 1; all5(); var M: Dictionary = G.level.marks; var s: Vector3 = M.startt; Sfx.ambience(Sfx.alt("amb_town", "amb_wind"), -10); Sfx.music("beyond", -9, 1.2); G.player.arms.visible = false; cam.current = true; G.hud.fade = 1.0; G.hud.fade_w = 0.0; G.hud.fade_k = 0.7
	var car: Node3D = Rig.from_glb("uaz", s); var g: Vector3 = M.gate; if car: G.level.add_child(car); act.append(car); car.global_position = g + Vector3(-1.2, 0, 1.0); car.rotation.y = deg_to_rad(-38)
	var pl := human("suit", s + Vector3(-0.4, 0, 0.2), 0.0); var ve := human("vera", s + Vector3(0.9, 0, 0.9), 0.0); lamp(pl); var Y: Vector3 = M.yard; face(pl, Y); face(ve, Y); keylight(s + Vector3(1.8, 2.3, -1.6), Color(1.0, 0.82, 0.66), 1.2, 6.0); keylight(s + Vector3(-1.6, 2.4, 1.8), Color(0.35, 0.8, 0.95), 1.8, 6.0)
	at(0.8, func(): Sfx.ui("whale", 0)); await shot(s + Vector3(4.6, 0.8, -2.8), s + Vector3(0.2, 1.7, 0.4), s + Vector3(3.4, 0.55, -1.9), s + Vector3(-0.2, 4.4, 1.0), 4.4, 52, 58)
	at(1.4, func(): G.hud.title("ПОСЁЛОК", "Берег Карского моря   Полдень", 0.78)); await shot(s + Vector3(-2.6, 2.2, 3.4), Y + Vector3(-14, 20, 0), s + Vector3(-1.2, 7.5, 1.6), Y + Vector3(0, 13, -8), 6.6, 74, 70)
	G.hud.title(""); var v0: Vector3 = ve.global_position; var fw: Vector3 = -ve.global_basis.z; var rt: Vector3 = ve.global_basis.x; say("ВЕРА", "Вся бухта… висит над крышами. И не падает.", "c5_vera1"); await shot(v0 + fw * 1.9 + rt * 0.7 + Vector3(0, 1.35, 0), v0 + Vector3(0, 1.62, 0), v0 + fw * 1.5 + rt * 0.45 + Vector3(0, 1.30, 0), v0 + Vector3(0, 1.72, 0), vl("c5_vera1", 4.2), 38, 33)
	ve.play("talk"); say("ВЕРА", "Он пришёл за ящиками. А люди ещё в домах, Лёша. Я в школу, там радиоузел и убежище. Пробейся ко мне!", "c5_vera2"); var c0 := v0 - fw * 2.5 - rt * 1.0 + Vector3(0, 1.8, 0); var D := vl("c5_vera2", 6.6); at(D * 0.62, func(): if is_instance_valid(ve): walk_to(ve, M.school + Vector3(-14, 0, 14), 9.0); ve.play("run")); await shot(c0, v0 + fw * 7.0 + Vector3(0, 2.2, 0), c0 + rt * 0.5 + Vector3(0, 0.4, 0), v0 + fw * 16.0 + Vector3(0, 2.8, 0), D, 56, 50)
	G.player.arms.visible = true; finish()
func radio5() -> void: # убежище под школой: Вера и три адреса, которые молчат
	start(); run += 1; G.level.cur = "ZV"; zone("ZV"); var V: Vector3 = G.level.marks.vera5; G.player.arms.visible = false; Sfx.music("ending", -12, 1.0); var ve := human("vera", V, 0.0); var me := human("suit", V + Vector3(-1.4, 0, -0.9), 0.0); lamp(me); face(ve, me.global_position); face(me, V); var fw: Vector3 = -ve.global_basis.z; var rt: Vector3 = ve.global_basis.x; keylight(V + fw * 1.3 + rt * 0.9 + Vector3(0, 1.9, 0), Color(1.0, 0.80, 0.62), 0.35, 4.5); keylight(V - fw * 0.7 - rt * 0.8 + Vector3(0, 1.9, 0), Color(0.4, 0.7, 1.0), 0.6, 3.5); ve.play("talk")
	say("ВЕРА", "Три адреса молчат. Тётя Зина: первый дом, четвёртый этаж. Петрович в котельной, без него посёлок замёрзнет.", "c5_vera3"); await shot(V + fw * 2.5 + rt * 1.1 + Vector3(0, 1.5, 0), V + fw * 0.4 + Vector3(0, 1.4, 0), V + fw * 1.9 + rt * 0.7 + Vector3(0, 1.55, 0), V + fw * 0.2 + Vector3(0, 1.5, 0), vl("c5_vera3", 7.4), 48, 40)
	say("ВЕРА", "И двое на крыше третьего дома: отец и бабушка Маши. Маша здесь, со мной. Она всё время спрашивает.", "c5_vera4"); await shot(V + fw * 1.5 + rt * 0.3 + Vector3(0, 1.58, 0), V + Vector3(0, 1.58, 0), V + fw * 1.2 + rt * 0.15 + Vector3(0, 1.60, 0), V + Vector3(0, 1.60, 0), vl("c5_vera4", 6.4), 34, 29)
	G.player.arms.visible = true; act.erase(ve); G.main.act.vera = ve; ve.play("idle"); finish(); G.main.act.vis()
func bird5() -> void: # борт «Полюса» выходит между домами и водой
	start(); run += 1; all5(); var C := Vector3(1703, 0, 0); G.player.arms.visible = false; Sfx.music("tension", -7, 0.8); var h := Surface.Heli.new(); h.free = true; h.at = C + Vector3.UP * 10.0; G.level.add_child(h); act.append(h); h.g.set_all("tint", Vector3(0.62, 0.68, 0.78)); h.g.set_all("rim", Vector3(0.10, 0.22, 0.30)); var kl := OmniLight3D.new(); kl.position = Vector3(-6, -4.5, -5); kl.omni_range = 17.0; kl.light_energy = 2.6; kl.light_color = Color(0.62, 0.82, 1.0); kl.light_cull_mask = 11; h.add_child(kl); var a0 := C + Vector3(-92, 27, -64); var b0 := C + Vector3(-6, 17.5, -4); h.global_position = a0; var th := create_tween(); th.tween_method(func(u: float) -> void:
		var e := 1.0 - pow(1.0 - u, 2.2); var p := a0.lerp(b0, e) + Vector3(0, sin(e * PI) * -3.0, sin(e * PI) * 12.0); var f: Vector3 = p - h.global_position; h.global_position = p; if f.length() > 0.02: h.rotation.y = lerp_angle(h.rotation.y, atan2(-f.x, -f.z), 0.08)
		h.rotation.x = -0.18 * (1.0 - u), 0.0, 1.0, 9.0)
	h.rotation.y = -2.2; await shot(C + Vector3(4, 1.9, 13), C + Vector3(-50, 24, -40), C + Vector3(7, 2.6, 15), C + Vector3(-12, 15, -10), 4.8, 60, 50)
	say("НЕИЗВЕСТНЫЙ", "Вы собрали их всех в одном подвале. Очень удобно. Благодарю.", "c5_obs"); var rc: Vector3 = G.level.marks.roofc; await shot(rc + Vector3(-1.5, 1.7, 2.6), C + Vector3(-10, 17, -6), rc + Vector3(-0.6, 1.7, 1.2), C + Vector3(-5, 18, -3), vl("c5_obs", 5.2), 60, 46)
	G.hud.title("ВЕРТОЛЁТ «ПОЛЮС»", "", 0.80); Sfx.at("mg_spin", h.global_position, 8, 0.0, 200); sh = 0.5; await shot(b0 + Vector3(9, -7.5, 11), b0 + Vector3(0, -1.0, 0), b0 + Vector3(6, -5.0, 9), b0 + Vector3(0, -0.6, -1), 2.6, 56, 48); G.hud.title(""); th.kill(); G.player.arms.visible = true; finish(); G.main.act.vis()
func gates(_a: Node = null) -> void: # ящики раскрываются, и дверь отвечает голосом Седова
	start(); run += 1; all5(); var M: Dictionary = G.level.marks; var K: Vector3 = M.camp; G.player.arms.visible = false; Sfx.music("ending", -8, 1.5); G.hud.fade = 1.0; G.hud.fade_w = 0.0; G.hud.fade_k = 0.8
	var me := human("suit", K + Vector3(-2.2, 0, 7.0), 0.0); var ve := human("vera", K + Vector3(-3.7, 0, 6.8), 0.0); face(me, K); face(ve, K); lamp(me); keylight(K + Vector3(-1.4, 2.4, 9.6), Color(1.0, 0.82, 0.68), 0.7, 6.0); var gl := OmniLight3D.new(); gl.position = K + Vector3(0, 2.2, 0); gl.light_color = Color(0.3, 0.9, 1.0); gl.light_energy = 0.0; gl.omni_range = 26.0; gl.light_cull_mask = 11; G.level.add_child(gl); act.append(gl)
	for i in 7: at(1.0 + i * 0.34, func(): var q := K + Vector3(randf_range(-4, 4), 1.0, randf_range(-3, 3)); Fx.flash(q, Color(0.4, 0.9, 1.0), 9, 12, 0.35); Fx.ring(q, 2.4, Color(0.4, 0.9, 1.0, 0.8), 0.5); Sfx.at("crystal_%d" % (i % 3 + 1) if Sfx.bank.has("crystal_%d" % (i % 3 + 1)) else "coil", q, 4, 0.1, 80); sh = 0.5; gl.light_energy += 0.28)
	await shot(K + Vector3(-5.6, 1.9, 11.4), K + Vector3(-0.6, 1.5, 0), K + Vector3(-4.8, 1.6, 10.2), K + Vector3(-0.4, 2.4, 0), 4.2, 54, 47); var col := MeshInstance3D.new(); var cy := CylinderMesh.new(); cy.top_radius = 1.0; cy.bottom_radius = 1.0; cy.height = 40.0; cy.radial_segments = 48; cy.rings = 1; cy.cap_top = false; cy.cap_bottom = false; col.mesh = cy; var m := ShaderMaterial.new(); m.shader = load("res://shaders/well6.gdshader"); m.set_shader_parameter("noise_tex", Mats.noise); m.set_shader_parameter("amt", 1.0); m.render_priority = 2; col.material_override = m; col.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; col.position = K + Vector3(0, 18, 0); G.level.add_child(col); act.append(col); col.scale = Vector3(0.05, 1, 0.05); col.create_tween().tween_property(col, "scale", Vector3(1.6, 1, 1.6), 2.6).set_trans(Tween.TRANS_BACK); Sfx.ui("portal_surge", 3); G.hud.flash = 0.5; sh = 1.0
	at(1.6, func(): sh = 0.25; say("СЕДОВ", "Лёша… Дверь не закрыта. Я держу её. Один. Поторопись.", "c5_sedov")); await shot(K + Vector3(-5.4, 1.2, 10.4), K + Vector3(0, 7, 0), K + Vector3(-6.4, 0.9, 12.4), K + Vector3(0, 21, 0), 1.6 + vl("c5_sedov", 7.0), 62, 74)
	var v0: Vector3 = ve.global_position; var fw: Vector3 = -ve.global_basis.z; var rt: Vector3 = ve.global_basis.x; keylight(v0 + fw * 1.4 + rt * 0.6 + Vector3(0, 1.8, 0), Color(0.45, 0.9, 1.0), 0.16, 4.0); say("ВЕРА", "Это голос Седова. Он жив. Он там, вместо Привратника.", "c5_vera9"); await shot(v0 + fw * 1.6 + rt * 0.5 + Vector3(0, 1.55, 0), v0 + Vector3(0, 1.6, 0), v0 + fw * 1.25 + rt * 0.25 + Vector3(0, 1.58, 0), v0 + Vector3(0, 1.62, 0), vl("c5_vera9", 4.6), 36, 30)
	if "ZG" in G.level.ACTS: # Лёша уходит в свет
		var c0 := K + Vector3(-0.4, 0, 1.6); me.global_position = K + Vector3(-1.9, 0, 6.6); face(me, c0); walk_to(me, c0, 5.4); face(ve, K); Sfx.ui("whale", -4)
		await shot(K + Vector3(-3.4, 1.7, 10.6), K + Vector3(-1.0, 1.5, 0), K + Vector3(-2.6, 1.5, 9.4), K + Vector3(-0.4, 2.0, 0), 3.6, 50, 44)
		at(1.2, func(): Sfx.ui("portal_surge", 2); sh = 0.4); await shot(c0 + Vector3(-1.6, 0.9, 3.4), c0 + Vector3(0, 1.5, 0), c0 + Vector3(-1.1, 0.5, 2.8), c0 + Vector3(0, 3.6, 0), 2.2, 58, 66); G.hud.flash = 1.0; Sfx.ui("flip", 0); G.hud.fade_w = 1.0; G.hud.fade_k = 2.6; await wait(1.2); finish(); G.hud.fade = 1.0; G.hud.fade_w = 1.0; return
	G.hud.title("ПРОДОЛЖЕНИЕ СЛЕДУЕТ", "Глава шестая: «Привратник»", 0.80); await shot(K + Vector3(-16, 5, 14), K + Vector3(0, 12, 0), K + Vector3(-24, 13, 22), K + Vector3(0, 19, 0), 5.6, 62, 70); G.hud.title(""); G.hud.fade_w = 1.0; G.hud.fade_k = 0.7; await wait(1.8)
	finish(); G.hud.skip_a = 0; cam.current = true; G.hud.fade_w = 0.0; G.hud.fade_k = 0.5


# ---------- «Привратник» ----------
func w6(m: String) -> Vector3: return Flip.W(G.level.marks[m])
func see6(L: Array) -> void:
	G.level.cur = L[0]; G.level.force_vis = L
	for k in G.level.zones: G.level.zones[k].root.visible = k in L
	for m in get_tree().get_nodes_in_group("dynmat"): G.level.retint(m)
func crystal(p: Vector3, d: float) -> void: at(d, func(): Sfx.at("crystal_%d" % (randi() % 3 + 1) if Sfx.bank.has("crystal_2") else "crystal_1", p, 2, 0.2, 90))
func door6() -> void: # свет ящиков гаснет, и вокруг снова та самая раздевалка. Только за коридором — пустота
	start(); run += 1; see6(["ZG", "ZI"]); var s := w6("start6"); var e := w6("cor6"); Sfx.ambience(Sfx.alt("amb_keeper", "amb_beyond"), -10); Sfx.music(Sfx.alt("mus_flip", "mus_beyond").trim_prefix("mus_"), -10); G.player.arms.visible = false; cam.current = true; G.hud.fade = 1.0; G.hud.fade_w = 1.0; cam.global_transform = Transform3D(Basis.IDENTITY, s + Vector3(0, 0.3, 0)).looking_at(s + Vector3(0.4, 2.6, -1.6)); say("ВЕРА", "Связь пойдёт через ящики, пока они светятся. Минут двадцать. Лёша… Вернись, ладно?", "c6_vera0"); await wait(3.4)
	G.hud.fade = 0.0; G.hud.fade_w = 0.0; G.hud.flash = 1.0; Sfx.ui("flip", 0, 0.0); var A := Transform3D(Basis.IDENTITY, s + Vector3(0.1, 0.28, 0.2)).looking_at(s + Vector3(0.8, 3.0, -1.2)); var B := Transform3D(Basis.IDENTITY, s + Vector3(0, 1.45, 0)).looking_at(s + Vector3(1.0, 1.35, -6.0)); await step(4.6, func(u: float, _dt: float) -> void: cam.fov = 76; cam.global_transform = A.interpolate_with(B, smoothstep(0.30, 0.95, u)); cam.rotate_object_local(Vector3.FORWARD, 0.20 * (1.0 - u) + sin(t * 0.9) * 0.01))
	var pl := human("suit", s + Vector3(0.3, 0, -0.6), 0.0); lamp(pl); keylight(s + Vector3(1.8, 2.3, -2.4), Color(1.0, 0.85, 0.7), 1.2, 6.0); await shot(s + Vector3(2.7, 1.1, -3.4), s + Vector3(0.2, 1.4, -0.6), s + Vector3(1.9, 1.5, -3.8), s + Vector3(0.2, 1.5, -0.6), 3.4, 52, 45)
	say("СЕДОВ", "Ты пришёл. Не верь полу. Здесь он никому ничего не должен.", "c6_sedov0"); at(1.0, func(): Sfx.ui("whale", -4)); await shot(e + Vector3(0.2, 1.6, 6.0), e + Vector3(0, 1.4, -10), e + Vector3(0.0, 1.7, -1.0), e + Vector3(0.0, 0.6, -20), 4.6, 62, 70)
	G.hud.title("ПРИВРАТНИК", "По ту сторону двери", 0.80); await shot(e + Vector3(0.4, 2.2, -3.4), e + Vector3(0, 0.0, -22), e + Vector3(15.0, 9.0, 3.0), e + Vector3(0, 6.0, -30), maxf(5.4, vl("c6_sedov0", 6.0, 4.6)), 70, 74); G.hud.title(""); G.player.arms.visible = true; finish()
func shard_halo(n: Node3D, k: float) -> void: # осколки за спиной Седова
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/gem.gdshader"); m.set_shader_parameter("noise_tex", Mats.noise); m.set_shader_parameter("emit", Vector3(0.36, 0.36, 1.0) * 0.8); m.set_shader_parameter("rim", Vector3(0.5, 0.45, 1.0)); var piv := Node3D.new(); piv.position = Vector3(0, 1.30, 0.38); n.add_child(piv)
	for i in 9: var h := (1.1 + 0.9 * absf(sin(i * 1.9))) * k; var q := Ent.Lock.gem((0.09 + 0.03 * (i % 3)) * k, h, m); var a := TAU * i / 9.0; q.position = Vector3(cos(a), sin(a), 0) * 0.95 * k * 1.6; q.rotation.z = a - PI / 2; piv.add_child(q)
	var tw := piv.create_tween().set_loops(); tw.tween_property(piv, "rotation:z", TAU, 34.0).from(0.0)
func sedov6(p: Vector3, y: float, an: String, big := 1.0) -> Node3D: var n := human("sedov" if ResourceLoader.exists("res://models/en_sedov.glb") else "sci", p, 0.0, "idle"); n.scale = Vector3.ONE * big; n.rotation.y = y; n.play(an if n.ap and n.ap.has_animation(an) else "idle"); return n
func meet6() -> void: # зал кольца: дверь держит человек
	start(); run += 1; see6(["ZH", "ZI"]); var C := w6("arena"); var R := w6("ring"); var h := w6("home6"); G.player.arms.visible = false; Sfx.music("", 0, 1.0); var sd := sedov6(C + Vector3(0, 3.4, -6.4), PI, "hover", Sedov.S); shard_halo(sd, 1.0); var pl := human("suit", h, 0.0); lamp(pl); var bob := sd.create_tween().set_loops(); bob.tween_property(sd, "global_position:y", C.y + 3.75, 2.2).set_trans(Tween.TRANS_SINE); bob.tween_property(sd, "global_position:y", C.y + 3.4, 2.2).set_trans(Tween.TRANS_SINE); var hd := C + Vector3(0, 3.4 + 1.62 * Sedov.S, -6.4); keylight(hd + Vector3(1.8, 0.6, 2.4), Color(1.0, 0.86, 0.74), 1.9, 6.0); keylight(hd + Vector3(-2.2, 0.2, 1.0), Color(0.45, 0.5, 1.0), 1.45, 6.0)
	walk_to(pl, h + Vector3(0, 0, -5.0), 4.4); at(0.6, func(): Sfx.ui("whale", 0)); await shot(h + Vector3(1.4, 1.2, 2.6), C + Vector3(0, 4.5, -8), h + Vector3(0.9, 1.9, 0.6), C + Vector3(0, 5.6, -8), 4.8, 70, 60)
	say("СЕДОВ", "Привратник закрывал дверь с этой стороны. Мы его убили. Кто-то должен был встать на его место.", "c6_meet1"); var d1 := vl("c6_meet1", 8.0); await shot(hd + Vector3(3.6, -1.6, 7.0), hd + Vector3(0, -0.6, 0), hd + Vector3(1.6, -0.7, 4.6), hd + Vector3(0, -0.3, 0), d1 * 0.52, 48, 40); await shot(hd + Vector3(-1.1, 0.0, 2.5), hd + Vector3(0, -0.05, 0), hd + Vector3(-0.7, 0.0, 2.0), hd + Vector3(0, 0.0, 0), d1 * 0.48, 34, 29)
	say("СЕДОВ", "Я встал. Держал, сколько мог. Теперь держит кристалл, а ему всё равно, кого убивать. Беги!", "c6_meet2"); var d2 := vl("c6_meet2", 9.0); crystal(hd, d2 * 0.5); await shot(h + Vector3(-1.4, 1.9, -3.2), hd + Vector3(0, -0.8, 0), h + Vector3(-0.8, 1.7, -4.4), hd + Vector3(0, -0.6, 0), d2 * 0.70, 40, 34)
	sd.play("spread", 1.0, true) if sd.ap.has_animation("spread") else sd.play("reach"); Sfx.at("boss_roar", hd, 4, 0.05, 160); Fx.flash(hd - Vector3(0, 0.4, -0.6), Color(0.55, 0.5, 1.0), 16, 30, 1.0)
	for i in 3: Fx.ring(hd - Vector3(0, 0.6, 0), 9.0 + i * 5.0, Color(0.55, 0.5, 1.0, 0.8), 0.7 + i * 0.3)
	sh = 1.0; G.hud.title("СЕДОВ", "дверь держит его руками", 0.80); await shot(hd + Vector3(0.6, -2.6, 5.4), hd, hd + Vector3(0.9, -3.0, 7.6), hd + Vector3(0, 0.3, 0), maxf(2.6, d2 * 0.30), 50, 62); G.hud.title(""); G.player.arms.visible = true; finish()
func fall6() -> void: # кристалл отпустил: старик на колене перед кольцом
	start(); run += 1; see6(["ZH", "ZI"]); var C := w6("arena"); var p := C + Vector3(0, 0.05, -5.0); G.player.arms.visible = false; G.hud.fade = 1.0; G.hud.fade_w = 0.0; G.hud.fade_k = 1.2; Sfx.music(Sfx.alt("mus_home", "mus_ending").trim_prefix("mus_"), -9, 1.5); if G.main.act.boss: G.main.act.boss.visible = false
	var g := Surface.ground(p, 2.0); if g: p = g.position
	var sd := sedov6(p, PI, "kneel"); var q := p + Vector3(0.5, 0, 2.7); var g2 := Surface.ground(q, 2.0); if g2: q = g2.position
	var me := human("suit", q, 0.0); face(me, p); lamp(me); keylight(p + Vector3(1.2, 1.9, 1.6), Color(1.0, 0.86, 0.72), 1.5, 5.0); keylight(p + Vector3(-1.6, 1.4, -1.2), Color(0.4, 0.55, 1.0), 2.4, 5.0)
	for i in 6: crystal(p, 0.5 + i * 0.7)
	await shot(p + Vector3(3.4, 0.5, 4.8), p + Vector3(0, 1.4, -1), p + Vector3(2.4, 0.9, 3.8), p + Vector3(0, 1.1, 0), 3.6, 54, 46); say("СЕДОВ", "Тихо… Как тихо. Дверь сейчас никто не держит. У нас минута, Лёша.", "c6_fall"); var hd := p + Vector3(0, 1.12, 0.32); await shot(hd + Vector3(-0.75, 0.1, 1.7), hd, hd + Vector3(-0.45, 0.12, 1.35), hd, vl("c6_fall", 6.6), 38, 32)
	sd.play("rise", 1.0, true) if sd.ap.has_animation("rise") else sd.play("idle"); await shot(p + Vector3(-3.2, 1.5, 3.6), w6("ring") + Vector3(0, -2.0, 0), p + Vector3(-4.6, 1.9, 5.2), w6("ring") + Vector3(0, -2.4, 0), 3.4, 58, 64); sd.play("idle"); act.erase(sd); G.main.act.old = sd; G.player.arms.visible = true; finish()
func ice6(who: Array) -> Dictionary: # берег Полыньи: лёд, фонари и ночь, снятые на другой стороне зала
	if not Flip.on: kp.flip.turn(true)
	see6(["ZH"]); G.level.force_vis = ["ZH"]; var c := w6("arena1"); if Keeper.sky_m: Keeper.sky_m.set_shader_parameter("dawn", 1.0)
	for w in kp.wells: if is_instance_valid(w): w.visible = false # дверь закрыта: столбов света больше нет
	for n in G.level.get_children(): if n is StaticBody3D and n.global_position.distance_to(c) > 45.0: n.visible = false # ящики с дальних островов: сами острова уже спрятаны
	X = Vector3(2200, 0, c.z - 14.0); storm(true); if snow: snow.global_position = c + Vector3(0, 9, 0); snow.amount = 380
	var out := {"c": c}
	for q in who:
		var p: Vector3 = c + q[1]; var g := Surface.ground(p, 2.0); p = g.position if g else Vector3(p.x, c.y, p.z)
		var n := human(q[0] if ResourceLoader.exists("res://models/en_%s.glb" % q[0]) else "sci", p, 0.0); n.rotation.y = deg_to_rad(q[2]); out[q[0]] = n
	return out
var kp: Node # глава, которая уже закончилась, но её зал ещё нужен концовке
func end6(a: Node = null) -> void:
	kp = a if a else G.main.act
	if G.flags.get("end6", "leave6") == "stay6": await stay6()
	else: await leave6()
func white(d: float) -> void: G.hud.flash = 1.0; Sfx.ui("flip", 2, 0.0); G.hud.fade_w = 1.0; G.hud.fade_k = 3.0; await wait(d)
func stay6() -> void: # он встаёт у двери. Каждую ночь три удара по льду
	start(); run += 1; see6(["ZH", "ZI"]); var K: Node = kp; var C := w6("arena"); var R := w6("ring"); G.player.arms.visible = false; if K is Keeper and is_instance_valid(K.old): K.old.queue_free()
	for n in K.picks: if is_instance_valid(n): n.visible = false # выбор сделан: столбы света гаснут
	var p := Vector3(R.x, C.y + 0.05, R.z + 2.4); var g := Surface.ground(p + Vector3.UP, 2.0); if g: p = g.position
	var me := human("suit", p, 0.0); lamp(me); var q := p + Vector3(-1.3, 0, 4.2); var g2 := Surface.ground(q + Vector3.UP, 2.0); if g2: q = g2.position
	var sd := sedov6(q, 0.0, "idle"); face(sd, p); Sfx.music(Sfx.alt("mus_stay", "mus_ending").trim_prefix("mus_"), -7, 1.5); keylight(q + Vector3(1.4, 2.0, -1.6), Color(0.6, 0.7, 1.0), 1.8, 5.0); keylight(p + Vector3(-1.6, 2.2, 1.6), Color(1.0, 0.86, 0.74), 1.0, 5.0); keylight(p + Vector3(0, 1.6, -1.8), Color(0.45, 0.5, 1.0), 3.0, 6.0)
	await shot(p + Vector3(0.9, 1.5, 6.6), R, p + Vector3(0.5, 1.7, 4.8), R + Vector3(0, -1.2, 0), 4.0, 60, 52); say("СЕДОВ", "Спасибо, сынок. Я передам ей.", "c6_stay1"); var hd := q + Vector3(0, 1.62, 0); var f: Vector3 = (p - q).normalized(); var r := f.cross(Vector3.UP); await shot(hd + f * 1.6 + r * 0.5, hd, hd + f * 1.25 + r * 0.3, hd, vl("c6_stay1", 4.0), 36, 31)
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/gem.gdshader"); m.set_shader_parameter("noise_tex", Mats.noise); m.set_shader_parameter("emit", Vector3(0.30, 0.55, 1.0)); face(me, q)
	for i in 14: at(0.3 + i * 0.2, func(): var a := i * 2.4; var h := randf_range(0.5, 1.5); var z := Ent.Lock.gem(randf_range(0.05, 0.12), h, m); var d := Vector3(cos(a) * 0.5, 1.0, sin(a) * 0.5).normalized(); z.quaternion = Quaternion(Vector3.UP, d); G.level.add_child(z); act.append(z); z.global_position = p + Vector3(cos(a) * randf_range(0.5, 0.9), -h * 0.6, sin(a) * randf_range(0.5, 0.9)); var tw := z.create_tween(); tw.tween_property(z, "global_position:y", p.y + h * 0.30, 0.8).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT); Sfx.at("crystal_1", p, -2, 0.3, 60))
	await shot(p + Vector3(1.6, 0.7, 3.4), p + Vector3(0, 1.2, 0), p + Vector3(0.7, 1.5, 2.2), p + Vector3(0, 1.45, 0), 4.4, 48, 38); await white(1.6)
	for x in act: if is_instance_valid(x): x.queue_free()
	act.clear(); var I := ice6([["vera", Vector3(-1.1, 0, -5.6), 180.0], ["sedov", Vector3(0.9, 0, -6.6), 150.0]]); var ve: Node3D = I.vera; var so: Node3D = I.get("sedov", null); var v0: Vector3 = ve.global_position; var o0: Vector3 = so.global_position; face(ve, o0); face(so, v0); var fv: Vector3 = (o0 - v0).normalized(); var rv := fv.cross(Vector3.UP); keylight(v0 + fv * 1.2 - rv * 1.4 + Vector3(0, 2.1, 0), Color(1.0, 0.82, 0.66), 4.6, 7.0); keylight(o0 + rv * 1.6 + Vector3(0, 1.8, 0), Color(0.5, 0.75, 1.0), 1.8, 5.0); G.hud.fade_w = 0.0; G.hud.fade_k = 0.9
	say("ВЕРА", "Седов? Вы живы… А где Лёша? Где он?!", "c6_stay2"); await shot(v0 + fv * 1.8 + rv * 0.4 + Vector3(0, 1.55, 0), v0 + Vector3(0, 1.58, 0), v0 + fv * 1.4 + rv * 0.2 + Vector3(0, 1.58, 0), v0 + Vector3(0, 1.58, 0), vl("c6_stay2", 5.5), 38, 32)
	say("СЕДОВ", "Дверь закрыта. Он стоит с той стороны.", "c6_stay3"); await shot(o0 - fv * 1.7 + rv * 0.5 + Vector3(0, 1.6, 0), o0 + Vector3(0, 1.62, 0), o0 - fv * 1.35 + rv * 0.3 + Vector3(0, 1.62, 0), o0 + Vector3(0, 1.62, 0), vl("c6_stay3", 4.4), 36, 31); G.hud.fade_w = 1.0; G.hud.fade_k = 0.9; await wait(1.5)
	so.visible = false; ve.global_position = v0; ve.rotation.y = PI; G.hud.fade_w = 0.0; G.hud.fade_k = 0.6; var c: Vector3 = I.c; for i in 3: at(1.0 + i * 0.75, func(): Sfx.at("hit_concrete", v0, 2, 0.02, 60); Sfx.at("ice_crack", v0, -10, 0.02, 60))
	for i in 3: at(6.4 + i * 0.75, func(): Sfx.at("thump", v0 + Vector3(0, -3, 3), 8, 0.02, 90); Fx.ring(v0 + Vector3(0, 0.06, 1.6), 2.4, Color(0.35, 0.8, 1.0, 0.7), 0.9))
	at(2.6, func(): say("ВЕРА", "Каждую ночь я стучу по льду три раза. И каждую ночь мне отвечают.", "c6_stay4")); await shot(v0 + Vector3(2.6, 1.3, 5.0), v0 + Vector3(0, 1.0, 0), v0 + Vector3(4.4, 5.4, 10.0), v0 + Vector3(0, 0.4, 1.0), maxf(10.5, 2.6 + vl("c6_stay4", 7.0) + 1.2), 46, 52)
	await shot(c + Vector3(7.5, 5.2, 13.5), c + Vector3(0, 0.4, -1), c + Vector3(10.5, 6.6, 16.5), c + Vector3(0, 0.2, -1), 5.0, 50, 54); G.hud.fade_w = 1.0; G.hud.fade_k = 0.6; await wait(2.0); home6()
func leave6() -> void: # Седов снова встаёт у двери, океан ложится на место
	start(); run += 1; see6(["ZH", "ZI"]); var K: Node = kp; var C := w6("arena"); var R := w6("ring"); G.player.arms.visible = false; if K is Keeper and is_instance_valid(K.old): K.old.queue_free()
	for n in K.picks: if is_instance_valid(n): n.visible = false # выбор сделан: столбы света гаснут
	var p := Vector3(R.x, C.y + 0.05, R.z + 2.4); var g := Surface.ground(p + Vector3.UP, 2.0); if g: p = g.position
	var sd := sedov6(p, PI, "idle"); var h := w6("home6") + Vector3(0, 0, -2.0); var me := human("suit", h, 0.0); lamp(me); Sfx.music(Sfx.alt("mus_home", "mus_ending").trim_prefix("mus_"), -7, 1.5); var hd := p + Vector3(0, 1.62, 0); keylight(hd + Vector3(1.2, 0.5, 1.6), Color(1.0, 0.86, 0.72), 0.9, 5.0); keylight(p + Vector3(0, 1.6, -1.8), Color(0.45, 0.5, 1.0), 1.6, 6.0)
	await shot(p + Vector3(1.2, 1.2, 5.4), R + Vector3(0, -1.6, 0), p + Vector3(0.6, 1.4, 3.8), R + Vector3(0, -2.6, 0), 3.2, 58, 48); say("СЕДОВ", "Иди. И не открывайте больше. Ни из любопытства, ни из жалости.", "c6_go1"); await shot(hd + Vector3(0.7, 0.0, 1.9), hd, hd + Vector3(0.4, 0.02, 1.4), hd, vl("c6_go1", 6.0), 37, 31)
	sd.play("spread", 1.0, true) if sd.ap.has_animation("spread") else sd.play("reach"); Fx.flash(hd, Color(0.5, 0.6, 1.0), 12, 24, 1.2)
	for i in 3: Fx.ring(R, 6.0 + i * 5.0, Color(0.5, 0.6, 1.0, 0.8), 0.9 + i * 0.3)
	Sfx.ui("whale", 2); sh = 0.5; await shot(h + Vector3(0.8, 1.7, 1.8), R + Vector3(0, -1.0, 0), h + Vector3(1.4, 2.1, 3.0), R + Vector3(0, -0.4, 0), 3.0, 46, 54); sh = 0; await white(1.6)
	for x in act: if is_instance_valid(x): x.queue_free()
	act.clear(); var I := ice6([["vera", Vector3(-1.1, 0, -5.6), 180.0], ["suit", Vector3(0.8, 0, -6.4), 150.0]]); var ve: Node3D = I.vera; var su: Node3D = I.suit; var v0: Vector3 = ve.global_position; var o0: Vector3 = su.global_position; face(ve, o0); face(su, v0); var fv: Vector3 = (o0 - v0).normalized(); var rv := fv.cross(Vector3.UP); keylight(v0 + fv * 1.2 - rv * 1.4 + Vector3(0, 2.1, 0), Color(1.0, 0.82, 0.66), 4.8, 7.0); keylight(o0 + rv * 1.6 + Vector3(0, 1.8, 0), Color(0.5, 0.75, 1.0), 1.4, 5.0); G.hud.fade_w = 0.0; G.hud.fade_k = 0.9
	say("ВЕРА", "Ты вернулся… Смотри, вода уходит! Лёша, она уходит!", "c6_go2"); await shot(o0 - rv * 0.55 + fv * 1.0 + Vector3(0, 1.75, 0), v0 + Vector3(0, 1.55, 0), o0 - rv * 0.4 + fv * 0.5 + Vector3(0, 1.72, 0), v0 + Vector3(0, 1.56, 0), vl("c6_go2", 6.0) * 0.55, 42, 34); at(0.2, func(): Sfx.ui("ice_crack", 2); Sfx.ui("whale", 0)); face(ve, v0 + Vector3(0, 0, -10)); await shot(v0 + Vector3(1.6, 1.2, 4.6), v0 + Vector3(0.6, 3.0, -8), v0 + Vector3(0.9, 1.0, 5.6), v0 + Vector3(0.6, 6.0, -14), maxf(3.6, vl("c6_go2", 6.0) * 0.45 + 0.8), 58, 64)
	var c: Vector3 = I.c; say("ВЕРА", "Море легло на место. Петрович говорит, теперь это просто погода. А лёд по ночам всё равно гудит. Как будто кто-то считает вслух.", "c6_go3"); var D := vl("c6_go3", 11.0); await shot(v0 + Vector3(-3.4, 1.5, 5.6), v0 + Vector3(0.4, 1.3, 0), v0 + Vector3(-4.6, 2.6, 8.4), v0 + Vector3(0.4, 1.0, 0), D * 0.5, 44, 48); for i in 3: at(D * 0.5 - 1.0 + i * 0.9, func(): Sfx.at("groan", c + Vector3(0, -6, 0), 2, 0.05, 160))
	await shot(c + Vector3(7.5, 5.0, 13.5), c + Vector3(0, 0.4, -1), c + Vector3(10.5, 6.8, 16.5), c + Vector3(0, 0.2, -1), D * 0.5 + 2.6, 50, 54); G.hud.fade_w = 1.0; G.hud.fade_k = 0.6; await wait(2.0); home6()
func home6() -> void: # под титрами — ночной лёд
	var c := w6("arena1"); finish(); G.hud.skip_a = 0; see6(["ZH"]); G.level.force_vis = ["ZH"]; cam.current = true; cam.fov = 58; cam.global_transform = Transform3D(Basis.IDENTITY, c + Vector3(-12, 5.0, 16)).looking_at(c + Vector3(3, 0.5, -2)); G.hud.fade_w = 0.0; G.hud.fade_k = 0.5
