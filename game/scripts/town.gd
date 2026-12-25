class_name Town extends Node
# Глава 5 «Посёлок»: двор под висящим океаном, школа, дом, котельная, крыши, переворот мира, льдины, вертолёт.
const SEA := 36.0; const LOW := 12.0 # поверхность воды: в осях главы и в мировых, когда мир перевёрнут
var st := "yard"; var stt := 0.0; var t := 0.0; var once := {}; var pend_n := {}; var flip: Flip; var home := 0; var valves := 0; var bird: Bird; var res := {}; var lad: Ladder; var dry := {}; var dry_t := 0.0; var cp_up := false; var quiet := false; var rain: CPUParticles3D; var knock := 5.0; var amb := ""; var dunk_t := 0.0; var ice_t := 6.0; var floe := 0; var edge := Vector3.ZERO; var vera: Node3D; var way: Way; var was_lost := false; var remind := 0.0
static var sea_m: ShaderMaterial; static var sky_m: ShaderMaterial
static func scenery(z: Dictionary) -> void:
	var s := MeshInstance3D.new(); var sm := SphereMesh.new(); sm.radius = 330; sm.height = 660; sm.radial_segments = 64; sm.rings = 48; s.mesh = sm; sky_m = ShaderMaterial.new(); sky_m.shader = load("res://shaders/sky5.gdshader"); sky_m.set_shader_parameter("noise_tex", Mats.noise); sky_m.set_shader_parameter("line_tex", load("res://tex/skyline.png")); s.material_override = sky_m; s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; s.position = Vector3(1700, Flip.N, 0); z.root.add_child(s)
	var w := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(620, 620); pm.subdivide_width = 124; pm.subdivide_depth = 124; w.mesh = pm; sea_m = ShaderMaterial.new(); sea_m.shader = load("res://shaders/sea5.gdshader"); Mats.zone_params(sea_m, z); sea_m.set_shader_parameter("noise_tex", Mats.noise); sea_m.set_shader_parameter("floes", load("res://tex/floes.png")); w.material_override = sea_m; w.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; w.position = Vector3(1700, SEA, 0); w.rotation.x = PI; z.root.add_child(w)
func M(k: String) -> Vector3: return G.level.marks[k]
func W(k: String) -> Vector3: return Flip.W(M(k))
func ready_up() -> void:
	Flip.open(24.0, 0.0); flip = Flip.new(); add_child(flip); flip.flipped.connect(_flipped); G.level.marks["pad"] = Vector3(1704, 0, 0); G.event.connect(_ev); vis()
	var P: Player = G.player; for k in ["crowbar", "pistol", "shotgun", "grenade", "mine", "arcgun", "rifle", "zev"]: if G.args.get("cp", "") == "ZT" and not P.have.has(k): P.give(k)
	G.main.supply(); lad = Ladder.new(); G.level.add_child(lad); lad.setup(M("ladtop"), M("ladbot")); way = Way.new(); G.level.add_child(way)
	for q in [["zina", "woman5", "zina", Vector3.ONE, "ТЁТЯ ЗИНА"], ["petr", "man5", "petr", Vector3.ONE, "ПЕТРОВИЧ"], ["dad", "man5", "rez1", Vector3(0.62, 0.78, 1.15), "СЕРГЕЙ"], ["gran", "woman5", "rez2", Vector3(0.85, 0.9, 1.25), "БАБУШКА"]]:
		var n := Res.new(); n.id = q[0]; n.kind = q[1]; n.tint = q[3]; n.nm = q[4]; G.level.add_child(n); n.position = M(q[2]); n.rotation.y = {"zina": PI, "petr": 0.0}.get(q[0], PI * 0.8); res[q[0]] = n
	rain = drops(); add_child(rain)
func start() -> void:
	vis(); var s: String = G.args.get("st", "") # вступительная сцена в конце сбрасывает список видимых частей
	if s != "": jump(s)
	else: go("yard"); later(1.4, func(): say("r5_sky")); later(2.4, func(): shower("r1", ["mite", "mite", "mite"], 11.0))
func vis() -> void: G.level.force_vis = ["ZT", "ZO", "ZU", "ZV"]; G.level.update_vis(G.player.global_position, true)
func later(d: float, f: Callable) -> void: get_tree().create_timer(d, false).timeout.connect(func(): if is_inside_tree() and is_instance_valid(self): f.call())
func go(s: String) -> void: st = s; stt = 0.0; G.hud.objective(objective())
func save(p: Vector3, r := 0.0) -> void: G.level.checkpoint = p + Vector3.UP * 0.05; G.level.check_rot = r; cp_up = Flip.on; G.hud.saved() # p — мировая точка на текущей стороне
func here() -> void: save(G.player.global_position, G.player.yaw)
func say(id: String, d := 0.0) -> void:
	if d > 0.0: later(d, func(): G.radio.emit(id))
	else: G.radio.emit(id)
func did(k: String) -> bool:
	if once.has(k): return false
	once[k] = true; return true
func left(k: String) -> int:
	var n: int = G.level.fly.size(); for e in get_tree().get_nodes_in_group("enemy"): if not e.dead and e.get_meta("trig", "") == k: n += 1
	for q in G.level.queue: if q.e.get("trig", "") == k: n += 1
	return n
func clear(k: String) -> bool: return left(k) == 0 and pend_n.get(k, 0) <= 0
func squad(k: String, L: Array) -> void: # [вид, логова, задержка]
	for q in L:
		var e := {"kind": q[0], "p": a3(G.level.dens[q[1][0]].p), "zone": G.level.dens[q[1][0]].zone, "trig": k, "dens": q[1]}
		if q[2] <= 0.0: G.level.ask(e); continue
		pend_n[k] = pend_n.get(k, 0) + 1; later(q[2], func(): pend_n[k] -= 1; G.level.ask(e))
func a3(p: Vector3) -> Array: return [p.x, p.y, p.z]
func diff(a: Array) -> int: return a[G.diff]
func shower(k: String, L: Array, r: float) -> void: # твари падают из океана во двор: туда, где над игроком открытая вода
	for i in L.size():
		pend_n[k] = pend_n.get(k, 0) + 1
		later(i * 0.8 + randf() * 0.3, func():
			pend_n[k] -= 1; if Flip.on: return
			var c: Vector3 = G.player.global_position; var p := Vector3.INF
			for j in 24:
				var a := randf() * TAU; var d := r * randf_range(0.8, 1.5); var q := Vector3(clampf(c.x + cos(a) * d, 1657, 1727), 20.0, clampf(c.z + sin(a) * d, -45, 44)); var o := get_parent().get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(q, q + Vector3.DOWN * 22.0, 1)) as Dictionary
				if o and o.position.y < 1.2 and o.normal.y > 0.8: p = o.position; break
			if p != Vector3.INF: G.level.ask({"kind": L[i], "p": a3(p), "zone": "ZT", "trig": k, "via": "sky"}))
func jump(s: String) -> void: # проверка с середины главы
	var P: Player = G.player
	if s in ["school", "zina", "boiler", "roofb", "hut", "ocean", "berg", "roofc", "bird", "bird2", "bird3", "end"]: once["r1"] = true; once["r2"] = true
	match s:
		"at": var a: PackedStringArray = String(G.args.get("at", "")).split(","); go("zina"); if a.size() > 3: G.main.place(Vector3(float(a[0]), float(a[1]), float(a[2])), deg_to_rad(float(a[3]))) # проверка: любая точка
		"school": go("school"); G.main.place(M("hall5"), PI / 2)
		"shelter": go("school"); G.main.place(M("shdoor"), PI / 2)
		"zina": home = 0; go("zina"); G.main.place(M("adoor"), 0.0)
		"storm": go("zina"); G.main.place(M("zland"), -PI / 2)
		"boiler": home = 1; go("boiler"); G.main.place(M("boiler"), 0.0)
		"early": # проверка: заглянул в котельную раньше сюжета, вернулся, когда позвали
			go("zina"); P.god = true; G.main.place(M("boilin"), 0.0); later(2.0, func(): G.main.place(M("boiler"), 0.0)); later(3.0, func(): home = 1; go("boiler")); later(4.0, func(): G.main.place(M("boilin"), 0.0))
			later(6.0, func(): var v: Vector3 = res.petr.aim_at() - P.cam.global_position; P.yaw = atan2(-v.x, -v.z); P.pitch = asin(v.normalized().y))
			later(7.0, early)
		"roofb": home = 2; go("roofb"); G.main.place(M("bdoor"), -PI / 2)
		"hut": home = 2; go("hut"); G.main.place(M("roofb"), 0.0)
		"ocean": home = 2; go("hut"); flip.turn(true); G.main.place(W("fl%s" % G.args.fl) if G.args.has("fl") else W("ice0"), PI); _flipped(true)
		"lost": go("zina"); flip.turn(true); var b := int(G.args.get("berg", "1")); G.main.place(Way.at(b, Way.B[b][4] + [2.36, 2.36, 2.75][b], Way.B[b][2] + 0.6, LOW + 1.2), 0.0) # проверка: попал на лёд раньше сюжета
		"berg": home = 2; go("ocean"); once["ice"] = true; flip.turn(true); G.main.place(W("berg"), 0.0)
		"roofc": home = 2; go("roofc"); G.main.place(M("roofc"), PI)
		"bird", "bird2", "bird3", "end":
			home = 3; go("bird"); lad.drop(true); for k in res: res[k].inside()
			G.main.place(M("roofc"), PI); bird_on(); if s != "bird": bird.stage(2)
			if s == "bird3": bird.hp = 40.0
			if s == "end": later(1.0, func(): bird.fall())
func early() -> void:
	var P: Player = G.player; print("EARLY этап ", st, " можно говорить ", res.petr.usable(), " кнопка ", P.use_t == res.petr)
	if P.use_t: P.use_t.use()
	print("EARLY после E: ", st, " вентили ", get_tree().get_nodes_in_group("valve5").map(func(n): return n.live)); if G.args.has("quit"): get_tree().quit()
func boi(p: Vector3) -> bool: return p.x > 1704.4 and p.x < 1723.6 and p.z < -52.6 and p.z > -65.6 and p.y < 8.0
func held(L: Array) -> bool: # отбились: всех убили или последние застряли далеко и не идут
	if L.all(func(k): return clear(k)): return true
	if stt < 90.0 or L.any(func(k): return pend_n.get(k, 0) > 0): return false
	for e in get_tree().get_nodes_in_group("enemy"): if not e.dead and e.get_meta("trig", "") in L and e.global_position.distance_to(G.player.global_position) < 22.0: return false
	return true
func groups() -> String: return "   В убежище: %d из 3" % home
func fell() -> bool: return st in ["ocean", "berg", "roofc", "ladder"] and not Flip.on and G.player.global_position.y < 12.0 # промахнулся мимо крыши третьего дома или упал с неё
func lost() -> bool: return Flip.on and not st in ["ocean", "berg", "bird", "over", "cut"] # допрыгнул до льдин раньше, чем позвал сюжет, или вернулся на них после
func objective() -> String:
	if lost(): return "Путь домой: по фонарям на айсберг, с вершины — прыжок вверх"
	if st in ["ocean", "berg"] and not Flip.on and G.player.global_position.y > 15.2: return "Залезьте на будку и прыгните обратно на лёд"
	if fell(): return "Дом 3: поднимитесь на крышу по пожарной лестнице"
	match st:
		"yard": return "Пробейтесь через двор к школе"
		"school": return "Найдите убежище: лестница вниз рядом со спортзалом"
		"brief": return "Поговорите с Верой"
		"zina": return "Дом 1: найдите жильцов на четвёртом этаже." + groups()
		"storm": return "Удержите подъезд, пока Зина собирается"
		"boiler": return "Идите в котельную: кирпичное здание с трубой." + groups()
		"petr": return "Поговорите с Петровичем"
		"valves": return "Откройте вентили: %d из 3" % valves
		"heat": return "Отбейте котельную: солдаты идут со двора. Потом Петрович уйдёт в убежище сам"
		"roofb": return "Дом 2: поднимитесь на крышу." + groups()
		"hut": return "Залезьте на будку и прыгните вверх"
		"ocean": return "Идите по льдинам к айсбергу над третьим домом"
		"berg": return "Заберитесь на вершину айсберга и прыгните к крыше"
		"roofc": return "Поговорите с людьми на крыше." + groups()
		"ladder": return "Сбросьте пожарную лестницу"
		"bird": return bird.objective() if bird else ""
	return ""
func talk(id: String) -> void: # подошли и нажали «Говорить»
	match id:
		"zina": go("storm"); var d: float = res.zina.speak([["z_who", "Стой! Ещё шаг, и сковородой огрею! Ты свой? Ну, слава богу."], ["z_go", "Я тридцать лет в этом подъезде убираю, дорогу найду. А ты этих, с автоматами, с лестницы прогони!"]]); here(); later(clampf(d - 2.0, 5.0, 11.0), storm)
		"petr": go("valves"); res.petr.speak([["p_hello", "Живой! Котлы я держу, парень, а на вентили рук не хватает. Три штуки, красные. Открывай!"]]); for v in get_tree().get_nodes_in_group("valve5"): v.live = true
		"dad", "gran":
			go("ladder"); lad.live = true; var L := [["d_hello", "Вы… вы оттуда упали? Маша у вас? Живая? Слава богу!"]]; if lad.down: later(4.5, func(): if st == "ladder": ladder()) # лестницу уже сорвали снизу
			else: L.append(["d_lad", "Лестница примёрзла. Ударьте по замку, и мы спустимся."])
			res.dad.speak(L)
func storm() -> void:
	say("r5_storm"); squad("storm", [["mite", ["a1n", "a1m"], 0.0], ["soldier", ["a0l", "wn"], 1.0], ["soldier", ["a0l", "na"], 4.0], ["soldier", ["na", "nb"], 8.0]] + ([["soldier", ["wn", "nb"], 11.0]] if G.diff > 1 else []) + [["hound", ["a4h"], 12.0]])
func turned(k: int) -> void: # вентиль открыт
	valves += 1; G.hud.objective(objective())
	match valves:
		1: res.petr.speak([["p_more", "Пошла, родимая! Давай следующий!"]]); squad("v1", [["mite", ["bk1", "bk2"], 0.0], ["mite", ["bk3", "bk2"], 0.6], ["mite", ["bk2", "bk1"], 1.2], ["carrier", ["bk1", "bk3"], 1.6]])
		2: squad("v2", [["hound", ["nb", "en"], 0.0], ["hound", ["en", "nb"], 1.0], ["spitter", ["bk1", "bk3"], 1.6], ["mite", ["bk2"], 2.4]])
		3: go("heat"); say("r5_heat"); squad("v3", [["heavy", ["nb", "en"], 0.0], ["soldier", ["en", "nb"], 1.0], ["soldier", ["nb", "na"], 2.2]] + ([["soldier", ["en"], 4.0]] if G.diff > 0 else []))
	here()
func arrived(id: String) -> void: # житель спустился в убежище
	if id in ["zina", "petr", "dad"]: G.hud.tip({"zina": "Тётя Зина в убежище", "petr": "Петрович в убежище", "dad": "Сергей и бабушка в убежище"}[id])
func _ev(id: String) -> void:
	match id:
		"sch_in": if st == "yard": go("school"); say("r5_school"); save(M("hall5"), PI / 2); squad("s1", [["mite", ["k2a", "k2c"], 0.0], ["mite", ["k2b", "k2a"], 0.5], ["carrier", ["ktr", "kcl"], 0.8], ["mite", ["kcn"], 2.0]])
		"gym_in": if did("gym"): squad("gym", [["hound", ["gymh"], 0.0], ["mite", ["gymi"], 0.7], ["mite", ["gymh"], 1.3]] + ([["hound", ["gymi"], 2.2]] if G.diff > 0 else [])); Sfx.at("whale", M("gym") + Vector3.UP * 6.0, 2)
		"sh_in": if st in ["school", "yard"]: brief()
		"a_in": if st in ["zina", "yard", "school"] and did("a_in"): squad("a1", [["mite", ["a1n", "a1m"], 0.0], ["mite", ["a1m", "a1n"], 0.6], ["carrier", ["a1n", "a0l"], 1.0]]); if st == "zina": here()
		"b_in": if st == "roofb" and did("b_in"): here(); squad("b1", [["mite", ["b0h", "b2l"], 0.0], ["hound", ["b2l", "b2m"], 0.8], ["mite", ["b2m", "b3n"], 1.4]])
		"b_mid": if st == "roofb" and did("b_mid"): squad("b2", [["soldier", ["b4o", "b3n"], 0.0], ["soldier", ["b3m", "b4o"], 1.0], ["carrier", ["b3n"], 2.0]])
		"lad5":
			if st == "ladder": ladder()
			elif not st in ["roofc", "wait", "cut", "bird", "over"]: lad.drop()
		"sub_in": G.hud.tip("Лодка «417». Здесь есть припасы")
func brief() -> void:
	go("brief"); await G.main.scene("radio5"); if not is_inside_tree(): return
	go("zina"); save(M("shelter"), -PI / 2); say("r5_pole", 9.0); later(12.0, func(): if st == "zina" and G.level.cur == "ZT": shower("r3", ["mite", "hound", "mite"], 14.0))
	squad("camp", [["soldier", ["wg", "ga1"], 14.0], ["soldier", ["ga2", "sc"], 14.5], ["soldier", ["sc", "eb"], 16.0]])
func ladder() -> void:
	lad.drop(); go("wait"); later(1.6, func(): res.dad.climb(lad); res.gran.climb(lad, 2.6); home = 3; say("r5_ldone")); later(10.5, func(): if st == "wait": heli())
func heli() -> void:
	go("cut"); await G.main.scene("bird5"); if not is_inside_tree(): return
	for k in ["dad", "gran"]: if res.has(k) and res[k].st != "in": res[k].inside() # пока шла сцена, они дошли
	here(); bird_on(); go("bird"); say("r5_heli2")
func bird_on() -> void: bird = Bird.new(); G.level.add_child(bird); G.hud.show_boss(bird); bird.begin()
func bird_dead() -> void:
	st = "over"; G.hud.show_boss(null); G.hud.objective(""); say("r5_dead"); G.level.forget(); for e in get_tree().get_nodes_in_group("enemy"): if not e.dead: e.process_mode = Node.PROCESS_MODE_INHERIT; e.hurt(9999, e.global_position, Vector3.UP, "blast")
	G.player.god = true # победа уже случилась: догорающие осколки её не отнимут
	later(7.0, func():
		while G.player.dead: await get_tree().create_timer(0.5, false).timeout
		if not is_inside_tree(): return
		G.player.god = G.args.get("god", "0") == "1"
		if Flip.on: quiet = true; flip.turn(true); quiet = false
		G.main.act_done("ZT"))
func _flipped(up: bool) -> void:
	rain.gravity = Vector3(0, 9.0 if up else -9.0, 0); rain.restart(); if quiet: return
	if up and st in ["hut", "roofb"] and did("up"): go("ocean"); say("r5_flip", 1.2); say("r5_ice", 1.6); later(3.0, func(): if Flip.on: save(W("ice0"), PI))
	elif not up and st in ["ocean", "berg"]: G.hud.objective(objective())
# ---- каждый кадр ----
func tick(dt: float) -> void:
	if not G.in_cut and G.level.force_vis.size() < 4: vis() # двор, дома, школа и океан видны вместе всегда: из окон, с балконов, через двери
	t += dt; stt += dt; var P: Player = G.player; var p := P.global_position; var z: String = G.level.cur; var q := Flip.W(p); water(dt, P, p); weather(dt, P, z)
	if fell() != was_fell: was_fell = not was_fell; G.hud.objective(objective())
	if lost() != was_lost: was_lost = not was_lost; remind = 24.0; G.hud.objective(objective())
	if Flip.on and (was_lost or st in ["ocean", "berg"]): remind -= dt; if remind < 0.0: remind = 24.0; G.hud.objective(objective()); G.hud.obj_t = 7.0 # на льду цель напоминаем: дорогу отсюда не угадать
	if not lad.live and not lad.down and not Flip.on and q.y > 15.2 and q.x < 1727.0 and q.z > 28.0 and not st in ["ocean", "berg", "hut", "roofc", "ladder", "wait", "cut", "bird", "over"]: lad.live = true; G.hud.tip("С этой крыши можно спуститься по пожарной лестнице") # попал сюда раньше сюжета
	if st == "boiler" and not Flip.on and boi(p): go("petr"); save(M("boilin"), 0.0) # по месту, а не по одноразовой зоне: сюда могли заглянуть раньше, чем позвал сюжет
	match st:
		"yard":
			if stt > 9.0 and clear("r1") and did("r2") and z == "ZT": shower("r2", ["hound", "mite", "mite"] + (["carrier"] if G.diff > 0 else []), 13.0)
			if once.has("r2") and stt > 26.0 and clear("r2") and z == "ZT": stt = 10.0; shower("r2", ["mite", "mite"], 13.0)
		"storm": if stt > 14.0 and held(["storm", "a1"]) and did("zgo"): home = 1; res.zina.walk(M("sres1")); go("boiler"); say("r5_zdone", 3.0); here()
		"heat": if stt > 7.0 and held(["v1", "v2", "v3"]) and did("warm"): home = 2; res.petr.speak([["p_done", "Всё, тепло в посёлке есть! Сорок лет она у меня не глохла. И сегодня не заглохла!"]]); res.petr.walk(M("sres2"), 5.0); go("roofb"); say("r5_roof", 7.0); here()
		"roofb": if q.y > 15.4 and not Flip.on and q.x > 1728.0: go("hut"); here(); say("r5_up")
		"ocean", "berg": ocean(dt, p, q)
		"zina", "boiler": if z == "ZT" and stt > 34.0 and G.main.fight <= 0.0 and G.level.alive() < 2: stt = 0.0; shower("r4", [["mite", "mite"], ["hound"], ["carrier", "mite"]].pick_random(), 15.0)
	if st in ["ocean", "berg", "hut"] and not Flip.on and P.is_on_floor() and q.y > 15.4 and q.x < 1728.0 and q.z > 33.0: go("roofc"); here(); once["ice"] = true; say("r5_down", 0.6)
	var want := "amb_boiler" if z == "ZV" and p.z < -40.0 else ("amb_shelter" if z == "ZV" else ("amb_flip" if Flip.on else "amb_town")); if want != amb: amb = want; Sfx.ambience(Sfx.alt(want, "amb_base"), -13)
func ocean(dt: float, p: Vector3, q: Vector3) -> void: # путь по льдинам
	if not Flip.on: return
	var n := floe
	for i in range(floe + 1, 8): if W("fl%d" % i).distance_to(p) < 4.2: n = i
	if n != floe: floe = n; if n in [2, 5]: save(W("fl%d" % n), G.player.yaw) # середина льдины, а не точка прыжка
	if floe >= 1 and did("i1"): float_up("spitter", 3); float_up("mite", 1, 0.6)
	if floe >= 2 and did("i2"): float_up("skat", 5); float_up("mite", 2, 0.4); float_up("mite", 2, 1.6)
	if floe >= 4 and did("i3"): float_up("spitter", 6); float_up("hound", 5, 0.8)
	if floe >= 6 and did("i4"): float_up("skat", 7); float_up("spitter", 7, 1.0); float_up("mite", 6, 0.4)
	ice_t -= dt; if ice_t < 0.0: ice_t = [13.0, 9.0, 6.5][G.diff]; if G.level.alive() < 4 and floe < 8 and stt > 8.0: float_up("mite", floe, 0.0)
	if st == "ocean" and W("berg").distance_to(p) < 13.0: go("berg"); say("r5_berg"); save(W("fl7"), G.player.yaw)
func float_up(kind: String, i: int, d := 0.0) -> void: # лезет из полыньи на льдину
	later(d, func():
		if not Flip.on or G.in_cut: return
		var c: Vector3 = W("fl%d" % i); var a := randf() * TAU; var r := Vector3(cos(a), 0, sin(a)); if kind == "skat": var s: Enemy = G.level.spawn_at(kind, Flip.F(c + r * 7.0 + Vector3(0, -0.4, 0))); s.velocity = Vector3(0, 9.0, 0); splash(c + r * 7.0); return
		var e := c + r * 2.2; var o := Surface.ground(e, 4.0); if o: e = o.position
		var b := e + r * 3.4; b.y = LOW - 0.5; splash(b); var n: Enemy = G.level.spawn_at(kind, Flip.F(b)); n.set_meta("trig", "ice"); n.velocity = -r * 4.6 + Vector3.UP * 5.6; n.vy = 5.6; n.kb = -r * 3.0; n.set_meta("home", e))
static func splash(p: Vector3, k := 1.0) -> void: p.y = LOW if Flip.on else p.y; Sfx.at("splash", p, 2, 0.12, 70); Fx.parts(p, Vector3.UP, {"n": int(22 * k), "life": 0.9, "v0": 2.0, "v1": 6.5 * k, "spread": 26.0, "size": 0.13, "stretch": 2.0, "gc": [Color(0.75, 0.9, 1, 0.8), Color(0.6, 0.8, 1, 0)]}); Fx.ring(p + Vector3.UP * 0.08, 1.7 * k, Color(0.6, 0.85, 1.0, 0.6), 0.8)
var was_fell := false
func water(dt: float, P: Player, p: Vector3) -> void: # ледяная вода: обжигает и выбрасывает на последнюю льдину
	dunk_t -= dt; dry_t -= dt
	if P.is_on_floor(): edge = p
	if P.is_on_floor() and dry_t < 0.0 and not P.dead and (not Flip.on or p.y > LOW + 0.2) and firm(p): dry_t = 0.25; dry = {"p": p, "up": Flip.on, "r": P.yaw}
	if not Flip.on or P.dead or p.y > LOW - 0.75 or dunk_t > 0.0: return
	if dry.is_empty(): dry = {"p": near_ice(p), "up": true, "r": P.yaw}
	if G.args.has("tm"): print("ПЛЮХ ", p.snapped(Vector3.ONE * 0.1), " скорость ", P.velocity.snapped(Vector3.ONE * 0.1), " прыжок от ", edge.snapped(Vector3.ONE * 0.1), " суша ", dry.p.snapped(Vector3.ONE * 0.1), " льдина ", floe, " врагов ", G.level.alive())
	dunk_t = 0.8; splash(p, 1.6); P.hurt([8.0, 12.0, 18.0][G.diff], p + Vector3.DOWN, Vector3.UP * 0.1, "cold"); G.hud.flash = 0.35; if P.dead: return
	if dry.up != Flip.on: dry = {"p": near_ice(p), "up": true, "r": P.yaw} # упал в воду, не успев встать на лёд: не назад на крышу, а на ближнюю льдину
	P.velocity = Vector3.ZERO; P.global_position = dry.p + Vector3.UP * 0.1; P.reset_physics_interpolation(); G.hud.tip("Вода ледяная. Прыгайте с разбега")
func near_ice(p: Vector3) -> Vector3:
	var b: Vector3 = W("ice0"); for i in range(1, 8): var q: Vector3 = W("fl%d" % i); if (q - p).length_squared() < (b - p).length_squared(): b = q
	return b
func firm(p: Vector3) -> bool: # твёрдо со всех сторон: отсюда есть место для разбега
	var w := G.player.get_world_3d().direct_space_state
	for i in 6: var q := p + Vector3(cos(i * TAU / 6.0), 0.0, sin(i * TAU / 6.0)) * 1.3 + Vector3.UP * 0.6; if w.intersect_ray(PhysicsRayQueryParameters3D.create(q, q + Vector3.DOWN * 1.4, 1)).is_empty(): return false
	return true
func weather(dt: float, P: Player, z: String) -> void:
	var out := z in ["ZT", "ZO"]; rain.emitting = out; if out: rain.global_position = P.cam.global_position + Vector3(0, -7.0 if Flip.on else 9.0, 0) - P.cam.global_basis.z * Vector3(6, 0, 6)
	knock -= dt; if knock < 0.0: knock = randf_range(16, 34); Sfx.at(["whale", "ice_crack", "groan"].pick_random(), P.global_position + Vector3(randf_range(-30, 30), -12.0 if Flip.on else 24.0, randf_range(-30, 30)), 0, 0.12, 140)
static func drops() -> CPUParticles3D: # крупные капли летят от океана к домам
	var c := CPUParticles3D.new(); c.amount = 240; c.lifetime = 1.5; c.preprocess = 1.5; c.local_coords = false; c.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX; c.emission_box_extents = Vector3(15, 2, 15); c.gravity = Vector3(0, -9.0, 0); c.direction = Vector3(0, -1, 0); c.spread = 3.0; c.initial_velocity_min = 3.0; c.initial_velocity_max = 6.0; c.particle_flag_align_y = true; c.scale_amount_min = 0.5; c.scale_amount_max = 1.3; c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; c.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; c.add_to_group("noflip")
	var q := QuadMesh.new(); q.size = Vector2(0.018, 0.42); var m: StandardMaterial3D = Fx.add_mat.duplicate(); m.billboard_mode = BaseMaterial3D.BILLBOARD_FIXED_Y; m.billboard_keep_scale = true; m.albedo_color = Color(0.55, 0.85, 1.0, 0.30); m.proximity_fade_enabled = false; q.material = Fx.hold(m); c.mesh = q; return c
func revived() -> void:
	if Flip.on != cp_up: quiet = true; flip.turn(true); quiet = false; G.level.update_vis(G.player.global_position, true)
	dry = {}; dunk_t = 0.0; vis()
	match st:
		"ocean", "berg":
			for e in get_tree().get_nodes_in_group("enemy"): if not e.dead and Flip.side(e.global_position) == 1: e.queue_free()
			for k in ["i1", "i2", "i3", "i4"]: once.erase(k)
			floe = 0; for i in range(1, 8): if W("fl%d" % i).distance_to(G.player.global_position) < 4.5: floe = i
			for k in range(1, 5): if [1, 2, 4, 6][k - 1] <= floe: once["i%d" % k] = true
		"bird":
			for e in get_tree().get_nodes_in_group("enemy"): if not e.dead: Fx.ring(e.global_position, 1.2, Color(0.5, 0.8, 1)); e.queue_free()
			G.level.forget(); if bird: bird.reset()
		_:
			for e in get_tree().get_nodes_in_group("enemy"): if not e.dead and e.global_position.distance_to(G.player.global_position) < 12.0 and e.has_meta("home"): e.global_position = e.get_meta("home"); e.cd = 2.5
	G.hud.objective(objective())
func music() -> Array:
	match st:
		"storm", "valves", "heat": return ["combat", -8]
		"hut", "ocean", "berg": return [Sfx.alt("mus_flip", "mus_beyond").trim_prefix("mus_"), -8]
		"bird": return ["storm", -6]
		"over", "cut", "brief": return ["", 0]
		"roofc", "ladder", "wait": return ["ending", -13]
	return ["combat", -9] if G.main.fight > 0 else [Sfx.alt("mus_town", "mus_cold").trim_prefix("mus_"), -11]
func _exit_tree() -> void:
	if G.event.is_connected(_ev): G.event.disconnect(_ev)
	Flip.shut(); G.grav = 1.0; if G.level: G.level.force_vis = []
# ---- жители ----
class Res extends Node3D: # стоят, говорят, потом сами идут в убежище; твари их не трогают
	var id := ""; var kind := "man5"; var tint := Vector3.ONE; var nm := ""; var rig: Rig.R; var st := "wait"; var t := 0.0; var path := PackedVector3Array(); var i := 0; var q: Array = []; var say_t := 0.0; var wait_t := 0.0; var goal := Vector3.ZERO; var lad: Ladder; var fear := 0.0
	func _ready() -> void:
		process_mode = Node.PROCESS_MODE_PAUSABLE; rig = Rig.human(body(), position); add_child(rig); rig.play("idle"); add_to_group("use"); if tint != Vector3.ONE: rig.set_all("tint", tint)
	func body() -> String:
		if ResourceLoader.exists("res://models/en_%s.glb" % kind): return kind
		print("FALLBACK en_", kind); return "sci"
	func usable() -> bool:
		if st != "wait" or Flip.on: return false
		var s: String = G.main.act.st if G.main.act is Town else ""; return s == {"zina": "zina", "petr": "petr", "dad": "roofc", "gran": "roofc"}[id]
	func label() -> String: return "ГОВОРИТЬ"
	func aim_at() -> Vector3: return global_position + Vector3.UP * 1.3
	func use() -> void: if usable(): G.main.act.talk(id)
	func speak(L: Array) -> float:
		q = L.duplicate(); say_t = 0.0; var d := 0.0
		for x in L: d += (Sfx.bank["v_" + x[0]].get_length() if Sfx.bank.has("v_" + x[0]) else 1.5 + x[1].length() * 0.055) + 0.4
		return d
	func walk(to: Vector3, d := 0.0) -> void: goal = to; wait_t = d; st = "ready"
	func climb(l: Ladder, d := 0.0) -> void: lad = l; wait_t = d; st = "tolad"
	func inside() -> void: st = "in"; position = G.level.marks["sres%d" % ({"zina": 1, "petr": 2, "dad": 3, "gran": 4}[id])]; rig.play("idle")
	func _process(dt: float) -> void:
		if G.paused or G.main.mode != "play": return
		t += dt; say_t -= dt; var pl: Vector3 = Flip.W(G.player.global_position); var d := pl.distance_to(position)
		var gap := Vector2(position.x - pl.x, position.z - pl.z); var near := gap.length() if absf(pl.y - position.y) < 1.8 else 9.0; rig.visible = near > 0.42 # вплотную камера оказалась бы внутри человека
		if say_t <= 0.0 and q.size() and G.main.radio_t <= 0.0:
			var x: Array = q.pop_front(); var l := Sfx.say3("v_" + x[0], global_position + Vector3.UP * 1.5); if l <= 0.0: l = 1.5 + x[1].length() * 0.055
			say_t = l + 0.4; if d < 24.0: G.main.radio_t = maxf(G.main.radio_t, l + 0.4); G.hud.sub(nm, x[1], l + 0.4)
			rig.play("talk")
		match st:
			"wait", "in":
				if say_t <= 0.0: rig.play("idle")
				if d < 11.0: turn(pl, dt)
			"ready": wait_t -= dt; if wait_t <= 0.0 and say_t <= 0.0 and q.is_empty() and not Flip.on: path = NavigationServer3D.map_get_path(G.level.nav_map, position, goal, true); i = 1; st = "walk"
			"walk": step(dt, pl)
			"tolad":
				wait_t -= dt; if near < 0.85 and wait_t <= 0.0 and wait_t > -4.0: var aw := gap.normalized() * dt * 1.2; position += Vector3(aw.x, 0, aw.y) * float(near < 0.8); turn(pl, dt); rig.play("idle"); return # игрок стоит на дороге
				if wait_t <= 0.0:
					turn(lad.top, dt); var v := lad.top - position; v.y = 0.0
					if v.length() < 0.35: st = "down"; rig.play("reach")
					else: position += v.normalized() * dt * 1.7; rig.pace(1.7)
			"down": position = Vector3(lad.top.x, position.y - dt * 2.2, lad.top.z) + lad.out * 0.45; rig.play("reach"); if position.y <= lad.bot.y: position.y = lad.bot.y; goal = G.level.marks["sres3" if id == "dad" else "sres4"]; wait_t = 0.0; st = "ready"
	func turn(p: Vector3, dt: float) -> void: var v := p - position; rotation.y = lerp_angle(rotation.y, atan2(-v.x, -v.z), clampf(dt * 5.0, 0, 1))
	func step(dt: float, pl: Vector3) -> void:
		if i >= path.size(): inside(); G.main.act.arrived(id); return
		fear -= dt; if fear <= 0.0: fear = 0.4; for e in get_tree().get_nodes_in_group("enemy"): if not e.dead and Flip.W(e.global_position).distance_to(position) < 7.0: fear = 1.2 # переждать, пока рядом опасно
		var v := path[i] - position; if fear > 0.4: rig.play("idle"); return
		var h := Vector2(v.x, v.z).length(); if h < 0.3: i += 1; return
		var sp := 3.3; var k := sp * dt / h; position += Vector3(v.x, 0, v.z) * minf(k, 1.0); position.y = lerpf(position.y, path[i].y if h < 0.6 else position.y + v.y * minf(k, 1.0), 0.9 if h < 0.6 else 1.0); turn(path[i], dt); rig.pace(sp)
		if pl.distance_to(position) > 34.0 and t > 60.0: i = path.size() # далеко и давно: дошёл сам
# ---- дорога с воды домой ----
class Way extends Node3D:
	# Цепочка фонарей на тросе ведёт вокруг айсберга к ступеням и по ним на вершину, над вершиной столб света до крыши дома. Внутри узла — координаты перевёрнутого мира.
	const B := [[9.5, 40.5, 6.2, 17.5, 3.0], [-25.0, -41.0, 7.0, 17.6, 5.0], [43.0, -26.0, 5.2, 17.4, 8.0]] # x, y (Blender), радиус, высота площадки, поворот ступеней: те же числа, что в work/scripts/town.py
	const H := 1.05; const WARM := Color(1.0, 0.62, 0.24)
	var sets: Array = []; var t := 0.0; var wait := 0; var say_t := 0.0
	func _ready() -> void: transform = Flip.X(); visible = false; process_mode = Node.PROCESS_MODE_PAUSABLE
	static func at(i: int, a: float, r: float, y: float) -> Vector3: return Vector3(1700.0 + B[i][0] + cos(a) * r, y, -(B[i][1] + sin(a) * r))
	static func step(i: int, k: int, off := 0.0) -> Vector3: return at(i, B[i][4] + k * 0.54, B[i][2] * 0.9 - k * 0.3 + off, Town.LOW + 0.45 + 1.05 * (k + 1))
	static func top(i: int) -> Vector3: return at(i, 0.0, 0.0, B[i][3])
	func ground(p: Vector3, up: float, dn: float) -> Vector3:
		var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3.UP * up, p + Vector3.DOWN * dn, 1)); return r.position if r and r.normal.y > 0.6 else Vector3.INF
	func lane(i: int, a: float) -> Vector2: # где по льдине можно пройти мимо горы: ближний и дальний радиус
		var c := CapsuleShape3D.new(); c.radius = 0.36; c.height = 1.6; var q := PhysicsShapeQueryParameters3D.new(); q.shape = c; q.collision_mask = 1; var w := get_world_3d().direct_space_state; var best := Vector2.ZERO; var cur := Vector2.ZERO; var r: float = B[i][2] * 0.7
		while r < B[i][2] + 2.4:
			var g := ground(at(i, a, r, Town.LOW + 0.45), 0.5, 0.35); var ok := g != Vector3.INF
			if ok: q.transform = Transform3D(Basis.IDENTITY, g + Vector3.UP * 1.0); ok = w.intersect_shape(q, 1).is_empty()
			cur = Vector2(cur.x if cur.x > 0.0 else r, r) if ok else Vector2.ZERO
			if ok and cur.y - cur.x >= best.y - best.x: best = cur
			r += 0.15
		return best
	func build(i: int) -> void:
		if G.args.has("lanes"): for k in 32: var a: float = B[i][4] + k * TAU / 32.0; print("КОЛЬЦО ", i, " +", snappedf(k * TAU / 32.0, 0.01), " ", lane(i, a).snapped(Vector2.ONE * 0.01))
		var L: Array[Vector3] = []; var sd: float = B[i][4]; var q: float = B[i][2]; var y0: float = Town.LOW + 0.45; var road: Array[Vector3] = []
		for k in 7: # по льдине вокруг горы; последний фонарь — у первой ступени
			var a := sd - 0.62 - (6 - k) * 0.55; var w := lane(i, a); if w.y - w.x < 0.3: continue
			var g := ground(at(i, a, w.y + 0.25, y0), 0.5, 0.6); if g == Vector3.INF: g = ground(at(i, a, w.y, y0), 0.5, 0.6)
			if g != Vector3.INF: L.append(g); road.append(at(i, a, maxf(w.y - 0.45, (w.x + w.y) * 0.5), y0))
		for k in 4: var g := ground(step(i, k, 1.15), 0.6, 0.7); L.append(g if g != Vector3.INF else step(i, k, 0.9))
		for k in 3: var g := ground(at(i, sd + 2.25 + k * 1.15, q * 0.40, B[i][3]), 2.0, 1.2); if g != Vector3.INF: L.append(g)
		var n := Node3D.new(); add_child(n); var o := Flip.F(top(i)); var dk := Ent.mat_in("steel_dark", o); var red := StandardMaterial3D.new(); red.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; red.albedo_color = Color(0.62, 0.07, 0.04); var N := L.size()
		var post := CylinderMesh.new(); post.top_radius = 0.014; post.bottom_radius = 0.02; post.height = H + 0.3; post.radial_segments = 6; post.rings = 1; var P: Array[Transform3D] = []; var F: Array[Transform3D] = []; var K: Array[Transform3D] = []; var R: Array[Transform3D] = []; var A: Array[Transform3D] = []
		for k in N:
			var h := L[k] + Vector3.UP * H; var d := (L[mini(k + 1, N - 1)] - L[maxi(k - 1, 0)]) * Vector3(1, 0, 1); d = d.normalized() if d.length() > 0.1 else Vector3.RIGHT
			P.append(Transform3D(Basis.IDENTITY, L[k] + Vector3.UP * (H * 0.5 - 0.15))); K.append(Transform3D(Basis.IDENTITY, h + Vector3.UP * 0.05)); A.append(Transform3D(Basis.from_scale(Vector3.ONE * 0.85), h + Vector3.UP * 0.05)); F.append(Transform3D(Basis(d, Vector3.UP, d.cross(Vector3.UP)), h + d * 0.17 + Vector3.DOWN * 0.16))
			if k + 1 < N: # трос провисает
				var e := L[k + 1] + Vector3.UP * H; var c := func(u: float) -> Vector3: return h.lerp(e, u) + Vector3.DOWN * 0.95 * u * (1.0 - u) * minf(1.0, h.distance_to(e) * 0.3)
				for j in 8: var u: Vector3 = c.call(j / 8.0); var v: Vector3 = c.call((j + 1) / 8.0); var y := (v - u).normalized(); var x := y.cross(Vector3.FORWARD if absf(y.z) < 0.9 else Vector3.RIGHT).normalized(); R.append(Transform3D(Basis(x, y * u.distance_to(v), x.cross(y)), (u + v) * 0.5))
		var rope := CylinderMesh.new(); rope.top_radius = 0.009; rope.bottom_radius = 0.009; rope.height = 1.02; rope.radial_segments = 5; rope.rings = 0; var fl := BoxMesh.new(); fl.size = Vector3(0.32, 0.21, 0.008); var bulb := SphereMesh.new(); bulb.radius = 0.055; bulb.height = 0.11; bulb.radial_segments = 12; bulb.rings = 6
		var gm := StandardMaterial3D.new(); gm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; gm.albedo_color = Color(1.0, 0.80, 0.50); var hq := QuadMesh.new(); hq.size = Vector2.ONE * 2.0; var hm := ShaderMaterial.new(); hm.shader = load("res://shaders/halo.gdshader"); hm.render_priority = 3
		many(n, post, dk, P); many(n, rope, dk, R); many(n, fl, red, F); many(n, bulb, gm, K); var halo := many(n, hq, hm, A, true); Ent.reg(n, [dk])
		var hi: float = 2.0 * Flip.N - 15.75 - B[i][3] # от вершины до крыши
		var b := Abyss.beam(Vector3(1.8, 0.95, hi), Vector3(WARM.r, WARM.g, WARM.b) * 0.30, 2.8, 0.05, Vector2(0.22, 0.12)); n.add_child(b); b.position = top(i) + Vector3.UP * hi * 0.5
		var c := CPUParticles3D.new(); c.amount = 34; c.lifetime = 4.2; c.preprocess = 4.2; c.local_coords = true; c.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE; c.emission_sphere_radius = 0.7; c.direction = Vector3.UP; c.spread = 3.0; c.gravity = Vector3.ZERO; c.initial_velocity_min = 2.4; c.initial_velocity_max = 3.6; c.scale_amount_min = 0.5; c.scale_amount_max = 1.2; c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; var g := Gradient.new(); g.offsets = PackedFloat32Array([0.0, 0.12, 0.8, 1.0]); g.colors = PackedColorArray([Color(1, 0.7, 0.35, 0), Color(1, 0.7, 0.35, 0.9), Color(1, 0.75, 0.45, 0.6), Color(1, 0.8, 0.5, 0)]); c.color_ramp = g; var pq := QuadMesh.new(); pq.size = Vector2.ONE * 0.085; pq.material = Fx.hold(Fx.add_mat.duplicate()); c.mesh = pq; n.add_child(c); c.position = top(i) + Vector3.UP * 0.4
		sets.append({"n": n, "halo": halo.multimesh, "N": N, "road": road})
	func many(par: Node3D, mesh: Mesh, m: Material, T: Array[Transform3D], col := false) -> MultiMeshInstance3D:
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = col; mm.mesh = mesh; mm.instance_count = T.size(); for i in T.size(): mm.set_instance_transform(i, T[i]); if col: mm.set_instance_color(i, Color.BLACK)
		var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = m; mi.layers = 1 if col else 2; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; if col: mi.extra_cull_margin = 4.0
		par.add_child(mi); return mi
	func _physics_process(_dt: float) -> void: # опоры ищем лучом, а столкновения льда стоят на месте только на его стороне
		if not Flip.on: wait = 0; return
		wait += 1; if wait > 2 and sets.size() < 3: build(sets.size())
	func _process(dt: float) -> void:
		var a: Town = G.main.act as Town; var st: String = a.st if a else "wait"; visible = Flip.on and (a != null or G.main.mode == "snap") and not G.in_cut; if not visible: return
		t += dt; say_t -= dt; var p: Vector3 = G.player.global_position
		for i in sets.size():
			var s: Dictionary = sets[i]; var on: bool = i == 0 if st in ["ocean", "berg"] else (i > 0 or st in ["bird", "roofc", "ladder", "wait"]) # по сюжету — третий дом; если заблудились — первый и второй: с их крыш есть спуск по подъезду
			s.n.visible = on; if not on: continue
			for k in s.N: var w := fposmod(k * 0.9 - t * 3.2, float(s.N) * 0.9 + 1.5); var e := 0.34 + 0.95 * exp(-w * w * 0.9); s.halo.set_instance_color(k, Color(WARM.r * e, WARM.g * e, WARM.b * e, 1)) # огонь бежит к вершине
			var q := top(i); if say_t <= 0.0 and p.y > q.y - 0.5 and Vector2(p.x - q.x, p.z - q.z).length() < 3.4: say_t = 14.0; G.hud.tip("Прыгайте вверх: крыша прямо над вами")
# ---- вентиль котельной ----
class Valve extends Node3D:
	var id := ""; var live := false; var done := false; var a := 0.0; var wheel: Node3D; var gl: OmniLight3D; var t := 0.0
	func setup(e: Dictionary) -> void:
		id = e.id; position = Vector3(e.p[0], e.p[1], e.p[2]); rotation.y = deg_to_rad(e.rot); wheel = Node3D.new(); wheel.position.z = 0.16; add_child(wheel); var red := Ent.mat_in("steel_red", position); var dk := Ent.mat_in("steel_dark", position); var tm := TorusMesh.new(); tm.inner_radius = 0.215; tm.outer_radius = 0.265; tm.rings = 32; tm.ring_segments = 10; var r := MeshInstance3D.new(); r.mesh = tm; r.material_override = red; r.rotation.x = PI / 2; r.layers = 2; wheel.add_child(r)
		for i in 5: var s := Ent.box_mesh(Vector3(0.03, 0.24, 0.022), red); var h := Node3D.new(); h.rotation.z = TAU * i / 5.0; s.position.y = 0.12; h.add_child(s); wheel.add_child(h)
		wheel.add_child(Ent.box_mesh(Vector3(0.09, 0.09, 0.07), dk)); add_child(Ent.box_mesh(Vector3(0.05, 0.05, 0.2), dk, Vector3(0, 0, 0.06))); add_child(Ent.box_mesh(Vector3(0.2, 0.26, 0.12), dk, Vector3(0, 0, -0.06)))
		gl = OmniLight3D.new(); gl.light_color = Color(1, 0.3, 0.15); gl.omni_range = 3.0; gl.light_energy = 0.0; gl.position.z = 0.5; add_child(gl); Ent.reg(self, [red, dk]); add_to_group("use"); add_to_group("valve5")
	func usable() -> bool: return live and not done
	func label() -> String: return "ОТКРЫТЬ ВЕНТИЛЬ"
	func use() -> void:
		if not usable(): return
		done = true; Sfx.at(Sfx.alt("wheel_turn", "door_open"), global_position, 3, 0.05, 30); get_tree().create_timer(1.7, false).timeout.connect(func(): if is_instance_valid(self) and G.main.act is Town: Sfx.at("turbine_start", global_position, 2, 0.05, 70); Fx.parts(global_position + Vector3.UP * 0.9, Vector3.UP + global_basis.z, {"n": 26, "life": 1.6, "v0": 1.0, "v1": 4.0, "spread": 24.0, "size": 0.6, "smoke": true, "gc": [Color(0.8, 0.85, 0.9, 0.35), Color(0.8, 0.85, 0.9, 0)]}); G.main.act.turned(int(id.right(1))))
	func _process(dt: float) -> void:
		t += dt; if done and a < 1.0: a = minf(1.0, a + dt / 1.7); wheel.rotation.z = -a * a * (3.0 - 2.0 * a) * TAU * 1.5
		gl.light_energy = (0.5 + 0.35 * sin(t * 5.0)) if usable() else 0.0
# ---- пожарная лестница ----
class Ladder extends Node3D:
	var top := Vector3.ZERO; var bot := Vector3.ZERO; var out := Vector3.FORWARD; var live := false; var down := false; var body: Node3D; var u := 0.0; var a: Rung; var b: Rung
	func setup(p: Vector3, q: Vector3) -> void:
		top = p; bot = Vector3(p.x, q.y, p.z); out = Vector3(0, 0, -signf(p.z)); bot += out * 0.5; body = Node3D.new(); add_child(body); var L := 15.7; var m := Ent.mat_in("rust", p); for s in [-0.24, 0.24]: body.add_child(Ent.box_mesh(Vector3(0.05, L, 0.05), m, Vector3(s, -L * 0.5, 0)))
		for i in 48: body.add_child(Ent.box_mesh(Vector3(0.48, 0.028, 0.028), m, Vector3(0, -0.2 - i * 0.325, 0)))
		body.position = p + out * 0.16 + Vector3.UP * 6.6; Ent.reg(self, [m]); a = Rung.new(); a.lad = self; a.up = true; add_child(a); a.position = p + Vector3.UP * 0.9 - out * 0.3; b = Rung.new(); b.lad = self; add_child(b); b.position = bot + Vector3.UP * 1.3
	func drop(quick := false) -> void:
		if down: return
		down = true; u = 1.0 if quick else 0.0; body.position.y = top.y + 0.9 if quick else body.position.y; if not quick: Sfx.at(Sfx.alt("clang", "thump"), top, 6, 0.05, 80); Sfx.at("tent_slam_1", top, -4, 0.3, 60)
	func _process(dt: float) -> void: if down and u < 1.0: u = minf(1.0, u + dt / 0.9); body.position.y = top.y + lerpf(6.6, 0.9, u * u); if u >= 1.0: Sfx.at("thump", bot, 8, 0.1, 80); G.shake(0.35, top)
	func ride(up: bool) -> void:
		var P: Player = G.player; G.hud.fade = 1.0; G.hud.fade_w = 0.0; G.hud.fade_k = 1.6; Sfx.ui("land", -6); P.velocity = Vector3.ZERO; P.global_position = (top - out * 1.1 + Vector3.UP * 0.1) if up else (bot + out * 0.6 + Vector3.UP * 0.1); P.yaw = atan2(out.x, out.z) if up else atan2(-out.x, -out.z); P.reset_physics_interpolation(); G.level.update_vis(P.global_position, true)
class Rung extends Node3D: # точка, где лестницу можно сбросить или спуститься
	var lad: Ladder; var up := false
	func _ready() -> void: add_to_group("use")
	func usable() -> bool: return not Flip.on and (lad.down and lad.u >= 1.0 or up and lad.live and not lad.down or not up and not lad.down and G.main.act is Town and G.main.act.fell())
	func label() -> String: return ("СПУСТИТЬСЯ" if up else "ПОДНЯТЬСЯ НА КРЫШУ") if lad.down else "СБРОСИТЬ ЛЕСТНИЦУ" if up else "СДЁРНУТЬ ЛЕСТНИЦУ И ПОДНЯТЬСЯ"
	func use() -> void:
		if lad.down: lad.ride(not up)
		elif up: G.fire("lad5")
		else: lad.drop(true); Sfx.at(Sfx.alt("clang", "thump"), global_position, 6, 0.05, 80); G.shake(0.3); lad.ride(true); G.fire("lad5")
