class_name Npc extends StaticBody3D
# Лаборант за стеклом камеры: зовёт на помощь, благодарит — и на него прыгает клещ. Через несколько секунд он встаёт носителем.
const HAT := Vector3(0, -0.01, -0.05) # место клеща относительно кости головы
const NEST := Vector3(24.0, 1.12, -25.6) # нарост на постаменте
var rig: Rig.R; var st := "wait"; var t := 0.0; var bang := 0.0; var mite: Rig.R; var m0 := Vector3.ZERO; var shot_cd := 0.0; var called := false; var done := {}; var blood_t := 0.0; var ry := 0.0
func setup(e: Dictionary) -> void:
	position = Vector3(e.p[0], e.p[1], e.p[2]); ry = deg_to_rad(e.rot); collision_layer = 4; collision_mask = 0; set_meta("surf", "wood"); set_meta("h", 1.0); add_to_group("hurt")
	var cs := CollisionShape3D.new(); var c := CapsuleShape3D.new(); c.radius = 0.28; c.height = 1.75; cs.shape = c; cs.position.y = 0.88; add_child(cs)
	rig = Rig.human("sci", position); add_child(rig); rig.rotation.y = ry; rig.play("idle")
func hurt(_a: float, _p: Vector3, _d: Vector3, _s := "") -> void:
	if shot_cd > 0 or not st in ["wait", "call", "talk", "calm"]: return
	shot_cd = 6.0; say("n_shot", "Не стреляйте! Я свой!")
func say(id: String, txt: String) -> float:
	var l := Sfx.say3(id, global_position + Vector3.UP * 1.5); if G.player.global_position.distance_to(global_position) < 17.0: G.main.radio_t = maxf(G.main.radio_t, l + 0.5); G.hud.sub("ЛАБОРАНТ", txt, l + 0.5)
	return l
func free_air() -> bool: return G.main.radio_t <= 0 and G.main.radio_q.is_empty()
func go(s: String) -> void: st = s; t = 0.0
func once(k: String) -> bool:
	if done.has(k): return false
	done[k] = true; return true
func look(p: Vector3, dt: float, k := 5.0) -> void: var v := p - global_position; rig.rotation.y = lerp_angle(rig.rotation.y, atan2(-v.x, -v.z), clampf(dt * k, 0, 1))
func foes() -> int:
	var n := 0
	for e in get_tree().get_nodes_in_group("enemy"): if not e.dead and e.global_position.distance_to(global_position) < 14.0: n += 1
	return n
func watched() -> bool: # игрок рядом и смотрит в нашу сторону
	var c: Vector3 = G.player.cam.global_position; var v := global_position + Vector3.UP * 1.2 - c
	return v.length() < 15.0 and v.normalized().dot(-G.player.cam.global_basis.z) > 0.72
func _process(dt: float) -> void:
	if G.paused or G.in_cut or G.main.mode != "play": return
	t += dt; shot_cd -= dt; var pp: Vector3 = G.player.global_position; var d := pp.distance_to(global_position)
	match st:
		"wait": if G.flags.has("t2a"): go("call")
		"call":
			look(pp, dt); rig.play("pound"); bang -= dt
			if bang <= 0 and d < 22: bang = 0.5; Sfx.at("thump", global_position + Vector3(-0.5, 1.4, 0), -3, 0.12, 24)
			if t > 1.0 and free_air() and not called: called = true; say("n_help", "Сюда! Я здесь, за стеклом! Осторожно, они встают!")
			if t > 3.0 and foes() == 0 and free_air() and d < 7.5: go("talk"); t = -say("n_talk", "Живой человек! Слава богу. Пульт блокировки у дальней стены. Идите, а я пережду здесь. Стекло толстое, тут безопасно.")
			elif G.flags.has("sw_lab"): go("calm")
		"talk":
			look(pp, dt); rig.play("talk")
			if t > 0.4: go("calm")
		"calm":
			look(pp, dt, 3.0); rig.play("idle")
			if t > 1.2 and (watched() or t > 14.0 or d > 16.0): go("nest"); Sfx.at("mite_idle", NEST, 2, 0.05, 30)
		"nest": # нарост раскрывается
			if once("nest"): mite = Rig.creature("mite", NEST); get_parent().add_child(mite); mite.global_position = NEST; mite.scale = Vector3.ONE * 0.2; mite.play("idle"); Fx.parts(NEST, Vector3.UP, {"n": 26, "life": 0.8, "v0": 1.0, "v1": 3.6, "spread": 50.0, "size": 0.12, "tex": Fx.smoke_tex, "gc": [Color(0.5, 0.75, 0.1, 0.9), Color(0.3, 0.4, 0.05, 0)]}); Fx.flash(NEST, Color(0.4, 1.0, 0.7), 3.0, 5.0, 0.5); Sfx.at("flesh_hit", NEST, 0)
			mite.scale = Vector3.ONE * lerpf(0.2, 1.0, smoothstep(0.0, 0.7, t)); var v := global_position - mite.global_position; mite.rotation.y = atan2(-v.x, -v.z)
			if t > 0.5: look(NEST, dt, 4.5)
			if t > 0.7 and once("what"): say("n_what", "Что это? Там что-то шевелится!")
			if t > 2.9: go("leap"); m0 = mite.global_position; mite.play("leap", 1.0, true); Sfx.at("mite_leap", m0, 4)
		"leap":
			var k := clampf(t / 0.38, 0, 1); var h := head_pos(); mite.global_position = m0.lerp(h, k) + Vector3.UP * sin(k * PI) * 0.35; look(NEST, dt)
			if k >= 1.0:
				go("grab"); rig.play("grab", 1.0, true); Sfx.at("flesh_hit", h, 4); Fx.blood(h, Vector3.UP, false, 1.3); say("n_grab", "Нет! Нет-нет-нет! Снимите его! Снимите!")
				var at := BoneAttachment3D.new(); at.bone_name = "head"; rig.skel.add_child(at); mite.reparent(at); mite.transform = Transform3D(Basis(Vector3.RIGHT, -0.6).scaled(Vector3.ONE * 0.85), HAT); mite.play("attack")
		"grab":
			blood_t -= dt; if blood_t <= 0 and t < 2.8: blood_t = randf_range(0.25, 0.6); mite.play("attack", 1.4, true); Fx.blood(head_pos(), Vector3(randf_range(-1, 1), 0.6, randf_range(-1, 1)).normalized(), false, 0.8); Sfx.at("flesh_hit", head_pos(), -5)
			if t > 3.9 and once("fall"): Sfx.at("land", global_position, 2)
			if t > 5.0 and once("radio"): G.do_radio("r_misha")
			if t > 9.5: rise()
func head_pos() -> Vector3:
	var i := rig.skel.find_bone("head"); return rig.skel.global_transform * rig.skel.get_bone_global_pose(i).origin + Vector3.UP * 0.12 if i >= 0 else global_position + Vector3.UP * 1.65
func rise() -> void:
	go("gone"); var p := global_position + rig.global_basis.z * 0.42; var en: Enemy = G.level.spawn({"kind": "carrier", "skin": "misha", "p": [p.x, p.y - 0.05, p.z]}); var at := BoneAttachment3D.new(); at.bone_name = "head"; en.rig.skel.add_child(at); mite.reparent(at); mite.transform = Transform3D(Basis(Vector3.RIGHT, -0.6).scaled(Vector3.ONE * 0.85), HAT); mite.play("idle"); en.set_meta("hat", mite); en.rotation.y = rig.rotation.y; en.alert = false; en.rig.ap.play("death"); en.rig.ap.seek(en.rig.ap.get_animation("death").length, true); en.rig.ap.play_backwards("death", 0.0); en.rig.cur = "death"
	rig.queue_free(); remove_from_group("hurt"); collision_layer = 0; Sfx.at("carrier_idle", p, 3)
	await get_tree().create_timer(1.7, false).timeout
	if is_instance_valid(en) and not en.dead: en.alert = true
	await get_tree().create_timer(1.1, false).timeout
	if not is_instance_valid(en) or en.dead: queue_free(); return
	var b: Node3D = null; var bd := 4.0 # разбивает ближайшее к игроку стекло
	for g in get_tree().get_nodes_in_group("hurt"):
		if g is Ent.Glass and g.global_position.distance_to(en.global_position) < bd: bd = g.global_position.distance_to(en.global_position); b = g
	if b: b.hurt(999.0, b.global_position, (b.global_position - en.global_position).normalized())
	queue_free()
