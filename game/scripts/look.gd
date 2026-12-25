extends Node
# Съёмка существ для проверки: look=<json>, out=<папка>. Один вид на кадр, своя камера вокруг него; умеет смерть и раскадровку.
var cam: Camera3D
func _ready() -> void:
	var L: Array = JSON.parse_string(FileAccess.get_file_as_string(G.args.look)); var pl: Player = G.player; var od: String = G.args.get("out", "/tmp"); G.main.mode = "snap"; G.in_cut = false; pl.set_physics_process(false); pl.set_process(false); pl.god = true; pl.collision_layer = 0; pl.vm.visible = false; G.main.hud.visible = false
	cam = Camera3D.new(); cam.near = 0.05; cam.far = 300; cam.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(cam); cam.current = true; G.cam = cam; var fl: SpotLight3D = pl.flash; fl.reparent(cam, false)
	for n in get_tree().get_nodes_in_group("enemy"): n.queue_free()
	for s in L:
		if s.at is String: s.at = slope() # ровный уклон 12–20° поблизости
		var at := Vector3(s.at[0], s.at[1], s.at[2]); pl.global_position = at + Vector3(0, 0, 30.0); pl.reset_physics_interpolation(); G.level.cur = G.args.get("act", "ZX"); G.level.force_vis = []; G.level.update_vis(at, true); pl.global_position = at + Vector3(0, 40, 0)
		var en: Node3D = null; var b = null; seed(int(s.get("seed", 7)))
		if s.has("k"):
			if s.k == "boss": b = Boss.new(); G.flags["boss_pos"] = at; b.position = at; add_child(b); b.rotation.y = deg_to_rad(s.get("rot", 0.0)); b.shield = 0.0; b.rig.visible = true; b.g.play(s.get("anim", "idle"), 1.0, true); b.g.ap.seek(s.get("t", 0.5), true); en = b
			else:
				en = G.level.spawn({"kind": s.k, "skin": s.get("skin", s.k), "p": [at.x, at.y + s.get("up", 0.0), at.z], "rot": s.get("rot", 0.0)}); en.alert = false; en.reset_physics_interpolation(); en.rig.play(s.get("anim", "idle"), 1.0, true)
				if en.rig.ap: en.rig.ap.seek(s.get("t", 0.3), true); en.rig.ap.speed_scale = 0.0
		var ex: Node3D = null
		if s.has("also"): ex = G.level.spawn({"kind": s.also[0], "skin": s.also[0], "p": [s.also[1], s.also[2], s.also[3]], "rot": 0.0}); ex.alert = false; ex.set_physics_process(false); ex.reset_physics_interpolation()
		if s.has("sb"): fl.shadow_enabled = s.sb[0] > 0; fl.shadow_bias = s.sb[1]; fl.shadow_normal_bias = s.sb[2]
		fl.visible = s.get("flash", false); aim(s, at)
		for i in int(s.get("f", 6)): await get_tree().process_frame
		pl.flash.e = 0.3; pl.flash_tick(1.0, cam)
		if s.has("sb"): fl.shadow_enabled = s.sb[0] > 0; fl.shadow_bias = s.sb[1]; fl.shadow_normal_bias = s.sb[2]; for i in 3: await get_tree().process_frame # после автонастройки
		for q in s.get("hits", []): var dr := Vector3(q[2], 0, q[3]).rotated(Vector3.UP, deg_to_rad(s.get("rot", 0.0))).normalized(); en.hurt(1.0, at + Vector3(0, q[1], 0) + en.global_basis.x * float(q[0]) - dr * 1.0, dr, "bullet")
		if s.has("hits"): for i in 40: await get_tree().process_frame
		if s.has("walk"): await stride(s, en, od); en.queue_free(); continue
		if s.has("die"): await dying(s, en, at, od)
		else: await grab("%s/%s.png" % [od, s.n])
		if ex: ex.queue_free()
		if en: en.queue_free()
		get_tree().call_group("corpse", "queue_free"); Fx.clear_fx()
		await get_tree().process_frame; await get_tree().process_frame
	get_tree().quit()
func aim(s: Dictionary, at: Vector3) -> void:
	var c: Array = s.get("cam", [25, 8, 3.0]); var a := deg_to_rad(c[0] + s.get("rot", 0.0)); var e := deg_to_rad(c[1]); var t := at + Vector3(0, s.get("h", 1.0), 0); cam.fov = s.get("fov", 45.0)
	cam.global_position = t + Vector3(-sin(a) * cos(e), sin(e), -cos(a) * cos(e)) * float(c[2]); cam.look_at(t)
func grab(p: String) -> void:
	await RenderingServer.frame_post_draw; var im := get_viewport().get_texture().get_image()
	if p.ends_with("jpg"): im.save_jpg(p, 0.9)
	else: im.save_png(p)
func dying(s: Dictionary, en: Node3D, at: Vector3, od: String) -> void: # удар в точку тела и кадры через заданные доли секунды
	var D: Dictionary = s.die; if D.has("sg"): G.player.cur = "shotgun"; G.player.global_position = en.global_position + Vector3(0, 0, -2.5)
	if en.rig.ap: en.rig.ap.speed_scale = 1.0
	var dr := Vector3(D.dir[0], D.dir[1], D.dir[2]).normalized().rotated(Vector3.UP, deg_to_rad(s.get("rot", 0.0))); var p := at + Vector3(0, D.get("y", 1.0), 0) - dr * 0.25
	if D.has("run"): en.rig.play("run"); en.velocity = -en.global_basis.z * float(D.run)
	var ts := Time.get_ticks_msec(); var i := 0; en.hurt(D.get("dmg", 999.0), p, dr, D.get("src", "")); var t := 0.0
	while i < s.at_t.size():
		await get_tree().process_frame; t += get_process_delta_time(); G.player.flash_tick(get_process_delta_time(), cam)
		if t >= s.at_t[i]: await grab("%s/%s_%d.jpg" % [od, s.n, i]); i += 1
	print("LOOK ", s.n, " ", Time.get_ticks_msec() - ts, " мс")

func stride(s: Dictionary, en: Enemy, od: String) -> void: # проход: участки [сек, вперёд м/с, вправо м/с, поворот рад/с]; кадры сбоку и проскальзывание опорной стопы
	var P := {}; var c: Array = s.get("cam", [90, 6, 4.2]); var slip := []; var fr := 0; var nxt := 0.0; var t := 0.0; var v := Vector3.ZERO; var trace := []; en.set_physics_process(false); en.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; en.rig.ap.speed_scale = 1.0; en.alert = false
	for n in en.rig.skel.get_bone_count():
		var b := en.rig.skel.get_bone_name(n)
		if b.begins_with("foot_") or (b.length() == 4 and b.ends_with("_c")) or (b.begins_with("leg") and b.ends_with("_b")): var at := BoneAttachment3D.new(); at.bone_name = b; en.rig.skel.add_child(at); P[b] = [at, Vector3.ZERO, en.rig.rest_g(n).origin.y, 9.0]
	for g in s.walk:
		var left: float = g[0]
		while left > 0.0:
			await get_tree().process_frame; var dt := get_process_delta_time(); left -= dt; t += dt; var w := -en.global_basis.z * float(g[1]) + en.global_basis.x * float(g[2]); v = v.lerp(w, 1.0 - exp(-dt * 9.0)); en.rotation.y += float(g[3]) * dt; var q := Surface.ground(en.global_position + v * dt + Vector3.UP * 1.0, 4.0); en.global_position = (q.position if q else en.global_position + v * dt); en.rig.stroll(v, dt, float(g[3]), q.normal if q else Vector3.UP)
			var a := deg_to_rad(float(c[0])); var f := en.global_position + Vector3(0, s.get("h", 0.95), 0); var e := deg_to_rad(float(c[1])); cam.fov = 40.0; cam.global_position = f + Vector3(-sin(a) * cos(e), sin(e), -cos(a) * cos(e)) * float(c[2]); cam.look_at(f); G.player.flash.e = 0.3; G.player.flash_tick(dt, cam)
			for b in P: # опора — низшая точка стопы у земли; скорость в мире должна быть около нуля
				var T: Transform3D = P[b][0].global_transform; var p: Vector3 = T.origin + T.basis.y.normalized() * (({"spitter": 0.585}.get(s.k, 0.13)) if b.begins_with("foot") else ({"fR_c": 0.215, "fL_c": 0.215, "bR_c": 0.282, "bL_c": 0.282}.get(b, 0.225))); var o := Surface.ground(p + Vector3.UP * 0.5, 3.0); var hz: float = p.y - (o.position.y if o else 0.0); P[b][3] = minf(P[b][3], hz) if t > 0.55 else 9.0
				if hz < P[b][3] + (0.018 if s.k != "mite" else 0.012) and t > 0.6: slip.append(Vector2(p.x - P[b][1].x, p.z - P[b][1].z).length() / dt)
				P[b][1] = p
			if t >= nxt: nxt += float(s.get("fi", 0.1)); await grab("%s/%s_%02d.jpg" % [od, s.n, fr]); fr += 1
	slip.sort(); print("ПРОХОД ", s.n, " опорных замеров ", slip.size(), " проскальзывание м/с: медиана ", snappedf(slip[slip.size() / 2], 0.01) if slip.size() else -1.0, " 80%% ", snappedf(slip[int(slip.size() * 0.8)], 0.01) if slip.size() else -1.0)

func slope() -> Array:
	var best := [800, 0, 0]; var bd := 1e9
	for i in 60: for j in 60:
		var p := Vector3(740 + i * 2.0, 0, -60 + j * 2.0); var ok := true; var N := Vector3.ZERO; var y := 0.0
		for q in [Vector3.ZERO, Vector3(1.5, 0, 0), Vector3(-1.5, 0, 0), Vector3(0, 0, 1.5), Vector3(0, 0, -1.5), Vector3(0, 0, -3)]: var r := Surface.ground(p + q, 30.0); ok = ok and not r.is_empty() and r.normal.y < 0.975 and r.normal.y > 0.93; N += r.normal if ok else Vector3.ZERO; y = r.position.y if ok and q == Vector3.ZERO else y
		if ok and p.distance_to(Vector3(800, 0, 0)) < bd: bd = p.distance_to(Vector3(800, 0, 0)); best = [p.x, y, p.z]; print("УКЛОН ", best, " ", N.normalized())
	return best
