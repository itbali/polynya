class_name Ship extends Node
# Глава «Ледокол»: из карцера без костюма через трюм, лабораторию и машинное отделение на бак, к хозяину полыньи.
static var sky: ShaderMaterial; static var dome: MeshInstance3D; static var drifts: Array = []; static var water_n: Water; static var town: Node3D
var st := "cell"; var t := 0.0; var stt := 0.0; var waves := {}; var stand: Ent.SuitStand; var obs: Node3D; var kr: Kraken; var snow: CPUParticles3D; var pets := {}; var once := {}; var roll := 0.0; var tilt := 0.0; var vera: Node3D; var knock := 6.0; var alarmed := false; var red_t := 0.0; var beat := 0; var crane := false; var strip_done := false
const Z := Vector3(1200, 0, 0)
static func scenery(z: Dictionary) -> void:
	dome = MeshInstance3D.new(); var sm := SphereMesh.new(); sm.radius = 235; sm.height = 470; sm.radial_segments = 48; sm.rings = 24; dome.mesh = sm; sky = ShaderMaterial.new(); sky.shader = load("res://shaders/sky.gdshader"); sky.set_shader_parameter("noise_tex", Mats.noise); sky.set_shader_parameter("line_tex", load("res://tex/skyline.png")); sky.set_shader_parameter("noon", 0.0); sky.set_shader_parameter("storm", 0.12); dome.material_override = sky; dome.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; dome.position = Vector3(1200, 0, -130); z.root.add_child(dome); drifts.clear()
	for i in 3:
		var g := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(190, 190); g.mesh = pm; var dm := ShaderMaterial.new(); dm.shader = load("res://shaders/drift.gdshader"); Mats.zone_params(dm, z); dm.set_shader_parameter("noise_tex", Mats.noise); dm.set_shader_parameter("k", [0.30, 0.22, 0.13][i]); dm.set_shader_parameter("sp", [0.8, 1.15, 1.6][i]); dm.set_shader_parameter("col", Vector3(0.22, 0.34, 0.50)); dm.render_priority = 1; g.material_override = dm; g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; g.position = Vector3(1200 + i * 7, 1.55 + [0.05, 0.4, 0.9][i], -140); z.root.add_child(g); drifts.append(dm)
static func water(e: Dictionary, p: Vector3, par: Node3D) -> void: water_n = Water.new(); water_n.position = p; water_n.sz = Vector3(e.s[0], e.s[1], e.s[2]); par.add_child(water_n)
static func make_town() -> void: # берег с огнями и океан, повисший над ним
	town = Node3D.new(); G.level.zones["ZE"].root.add_child(town); var m := ShaderMaterial.new(); m.shader = load("res://shaders/glowwin.gdshader"); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = BoxMesh.new(); var r := RandomNumberGenerator.new(); r.seed = 11; mm.instance_count = 46
	for i in 46: var w := r.randf_range(9, 24); var h: float = [14.5, 14.5, 26.0, 8.7].pick_random() if i % 7 else 40.0; mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, r.randf_range(-0.3, 0.3)) * Basis.from_scale(Vector3(w, h, 9.0) if i % 7 else Vector3(3.4, h, 3.4)), Vector3(1200 + (i - 22.5) * 7.2 + r.randf_range(-4, 4), 1.5 + h * 0.5, -290 + r.randf_range(-22, 24))))
	var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = m; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; town.add_child(mi)
	var sea := MeshInstance3D.new(); var sp := SphereMesh.new(); sp.radius = 225; sp.height = 450; sp.radial_segments = 64; sp.rings = 32; sea.mesh = sp; var sm := ShaderMaterial.new(); sm.shader = load("res://shaders/hangsea.gdshader"); sm.set_shader_parameter("noise_tex", Mats.noise); sm.render_priority = 0; sea.material_override = sm; sea.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; sea.position = Vector3(1200, 0, -130); town.add_child(sea)
class Water extends Node3D: # затопленный отсек: кабель в воде бьёт током, пока не обесточат
	var sz := Vector3.ONE; var on := true; var m: ShaderMaterial; var t := 0.0; var z := 1.0; var hit := 0.0; var gl: OmniLight3D; var arc := 0.0
	func _ready() -> void:
		var mi := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(sz.x, sz.z); pm.subdivide_width = 40; pm.subdivide_depth = 20; mi.mesh = pm; m = ShaderMaterial.new(); m.shader = load("res://shaders/water.gdshader"); Mats.zone_params(m, G.level.zones["ZC"]); m.render_priority = 1; mi.material_override = m; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.position.y = 0.0; add_child(mi); gl = OmniLight3D.new(); gl.light_color = Color(0.45, 0.8, 1.0); gl.omni_range = 11.0; gl.light_energy = 0.0; gl.light_cull_mask = 11; add_child(gl)
	func inside(p: Vector3) -> bool: var q := p - global_position; return absf(q.x) < sz.x * 0.5 and absf(q.z) < sz.z * 0.5 and q.y < -0.10 and q.y > -2.0
	func _process(dt: float) -> void:
		if not is_visible_in_tree() or G.paused: return
		t += dt; z = move_toward(z, 1.0 if on else 0.0, dt * 1.4); m.set_shader_parameter("zap", z * (0.55 + 0.45 * sin(t * 31.0) * sin(t * 7.3))); gl.light_energy = z * (0.8 + 0.9 * randf()); arc -= dt
		if on and arc < 0:
			arc = randf_range(0.12, 0.7); var M: Dictionary = G.level.marks; var a: Vector3 = M[["zc_arc1", "zc_arc2"].pick_random()]; var b := a + Vector3(randf_range(-4, 4), 0.05, randf_range(-3, 3)); gl.position = a - global_position + Vector3.UP * 0.8; Fx.arc(a + Vector3.UP * randf_range(0.6, 2.4), b, Color(0.5, 0.85, 1), 0.03, 0.10, 0.5); Fx.parts(b, Vector3.UP, {"n": 8, "life": 0.5, "v0": 1.0, "v1": 4.0, "spread": 60.0, "size": 0.05, "stretch": 3.0}); if randf() < 0.45: Sfx.at("spark", a, 0, 0.2, 30)
	func _physics_process(dt: float) -> void:
		hit -= dt; if G.player == null or G.in_cut: return
		var w := inside(G.player.global_position); G.player.wade = 1.0 if w else 0.0
		if not on or hit > 0: return
		hit = 0.45
		if w and not G.player.dead: G.player.hurt(17.0 * G.dmg_mul(), G.player.global_position, Vector3.UP * 0.1, "shock"); Sfx.ui("spark", 2); G.hud.flash = 0.12; Fx.arc(G.player.global_position, G.player.global_position + Vector3(randf_range(-1, 1), 0.9, randf_range(-1, 1)), Color(0.5, 0.85, 1), 0.02, 0.12, 0.3)
		for e in get_tree().get_nodes_in_group("enemy"): if not e.dead and inside(e.global_position): e.hurt(30.0, e.global_position + Vector3.UP * 0.4, Vector3.UP * 0.1, "arc")
# ---- ход главы ----
func M(k: String) -> Vector3: return G.level.marks[k]
func ready_up() -> void: # костюм сняли, оружие отобрали
	var P: Player = G.player; P.have = {}; for k in P.ammo: P.ammo[k] = 0
	for k in P.mag: P.mag[k] = 0
	P.armor = 0.0; P.hp = maxf(P.hp, 80.0); P.stripped = true; P.lamp = false; P.cur = ""; P.want = ""; for k in P.guns: P.guns[k].visible = false
	P.set_suit(false); P.flash.visible = false; strip_done = true; for k in ["watch", "zb_w1", "zb_w2", "zd_br"]: if G.level.spawns.has(k): waves[k] = G.level.spawns[k]; G.level.spawns.erase(k)
	stand = Ent.SuitStand.new(); stand.zone = "ZB"; stand.W = -1.0; stand.base = 4.0; stand.position = M("zb_suit"); G.level.add_child(stand); G.level.marks["pad"] = Vector3(1200, 8, -121); G.event.connect(_ev)
func start() -> void:
	if not strip_done: ready_up()
	for e in waves.watch: G.level.spawn(e)
	snow = Surface.blizzard(520, "ZE"); add_child(snow); snow.emitting = false; var s: String = (G.args.get("st", "") if G.args.get("cp", "") == "ZA" else "")
	if s != "": jump(s)
	else: later(2.2, func(): G.radio.emit("r_brig")); later(11.0, func(): open_cell())
func later(d: float, f: Callable) -> void: get_tree().create_timer(d, false).timeout.connect(func(): if is_inside_tree() and is_instance_valid(self): f.call())
func open_cell() -> void: if st == "cell": Sfx.at("cage_open", G.level.doors.da0.global_position, 4); G.level.trigger("cell"); go("hold"); G.hud.tip("C — красться. В тени и со спины вас не заметят")
func arm_all() -> void: # проверка с середины главы: костюм и оружие на месте
	var P: Player = G.player; stand.take(); P.set_suit(true); P.stripped = false; P.lamp = true; for k in ["crowbar", "pistol", "shotgun", "grenade", "mine", "arcgun", "rifle", "zev"]: P.give(k)
	G.main.supply(); for e in get_tree().get_nodes_in_group("enemy"): if e.calm: e.queue_free()
func jump(s: String) -> void:
	if s == "hold": open_cell(); return
	arm_all(); var D: Dictionary = G.level.doors; for k in {"lab": ["da0"], "engine": ["da0", "dba", "db"], "flood": ["db"], "deck": ["dl1"], "bow": ["dd"], "boss": ["dd"], "arms2": ["dd"], "head": ["dd"], "crane": ["dd"], "end": ["dd"]}.get(s, []): D[k].unlock()
	match s:
		"lab": st = "lab"; G.main.place(M("zb_mid"), PI)
		"cells": cage(); st = "lab"; G.main.place(M("zb_mid"), 0.0); once["zev"] = true; beat = 1; go("cells")
		"engine": go("engine_go"); G.main.place(Vector3(1189.6, 4.05, -58.4), 0.0)
		"flood": go("flood"); G.main.place(Vector3(1189.5, 0.1, -83.0), 0.0)
		"deck": go("deck"); G.main.place(M("lift1") + Vector3(0, 0.1, 0), -PI / 2)
		"bridge": go("deck"); G.main.place(Vector3(1200, 8.05, -101.5), 0.0)
		"bow": go("bow"); G.main.place(Vector3(1201.8, 8.05, -110.0), 0.0)
		"vera": G.main.place(Vector3(1200.8, 11.65, -107.6), 0.0); bridge_free()
		"meet": G.main.place(Vector3(1201.8, 8.05, -114.0), 0.0); meet()
		"town": go("over"); G.main.place(M("ze_mid"), 0.0); later(0.2, func(): G.main.act_done("ZA"))
		"boss", "arms2", "head", "crane", "end":
			G.main.place(M("ze_mid") + Vector3(0, -0.95, -4), 0.0); boss_on(); kr.begin(); go("boss")
			if s != "boss": for i in 2: kr.tents[i].cut = true
			if s == "arms2": kr.phase = 2; kr.go("arms"); kr.tents[2].wake(0.2); kr.tents[3].wake(0.8)
			if s == "head": kr.go("rise")
			if s in ["crane", "end"]: kr.phase = 3; kr.go("clamp"); kr.head.go("clamp"); if s == "end": later(3.0, func(): kr.net.drop())
func objective() -> String:
	match st:
		"cell": return "Дождитесь, пока Вера откроет камеру"
		"hold": return "Проберитесь через трюм в лабораторию на второй палубе"
		"lab": return "Наденьте «Панцирь»: стойка у левой стены" if not G.player.suited else "Возьмите живую железу «Зев» на лабораторном столе"
		"cells": return "Отбейтесь от тварей из клеток"
		"squad": return "Отбейте группу «Полюса»"
		"arm": return "Откройте оружейную: пульт в кабинете за стеклом"
		"arm2": return "Заберите своё снаряжение в оружейной"
		"engine_go": return "Идите через машинное отделение к подъёмнику"
		"engine": return "Пробейтесь через машинное отделение"
		"flood": return "Обесточьте затопленный отсек: рубильник у дальней стены" if water_n and water_n.on else "Поднимитесь на подъёмнике: дверь в дальнем углу"
		"ride": return ""
		"deck": return "Доберитесь до рубки: там Вера"
		"bridge": return "Освободите рубку"
		"bow": return "Выйдите на бак"
		"boss": return "Сбросьте груз с крана на голову: пульт у левого борта" if kr and kr.st == "clamp" else ("Бейте хозяина полыньи в пасть" if kr and kr.st in ["head", "rise"] else "Перебейте щупальца")
	return ""
func go(s: String) -> void: st = s; stt = 0.0; G.hud.objective(objective())
func save(p: Vector3, r := 0.0) -> void: G.level.checkpoint = p + Vector3.UP * 0.05; G.level.check_rot = r; G.hud.saved()
func say(id: String, d := 0.0) -> void:
	if d > 0.0: later(d, func(): G.radio.emit(id))
	else: G.radio.emit(id)
func did(k: String) -> bool: # true только первый раз
	if once.has(k): return false
	once[k] = true; return true
func left(k: String) -> int: # сколько врагов отряда ещё в деле, считая тех, кто на подходе
	var n: int = G.level.fly.size(); for e in get_tree().get_nodes_in_group("enemy"): if not e.dead and e.get_meta("trig", "") == k: n += 1
	for q in G.level.queue: if q.e.get("trig", "") == k: n += 1
	return n
func squad(k: String, L: Array) -> void: # [вид, логова, задержка]
	for q in L:
		var e := {"kind": q[0], "p": [M("zc_hole").x + 8, 0.0, -70.0], "zone": q[3] if q.size() > 3 else "ZC", "trig": k, "dens": q[1]}
		if q[2] <= 0.0: G.level.ask(e); continue
		pend_n[k] = pend_n.get(k, 0) + 1; later(q[2], func(): pend_n[k] -= 1; G.level.ask(e))
var pend_n := {}
func clear(k: String) -> bool: return left(k) == 0 and pend_n.get(k, 0) <= 0
func wave(k: String) -> void:
	for e in waves.get(k, []): G.level.ask(e)
	waves.erase(k)
func _ev(id: String) -> void:
	match id:
		"za_hold": if st in ["cell", "hold"]: say("r_hold")
		"za_top": cage(); if st in ["cell", "hold"]: say("r_lab4")
		"suit": say("r_suit1"); check_lab()
		"got_zev": check_lab()
		"sw_arm": if st in ["squad", "arm"]: go("arm2"); save(M("zb_obs") + Vector3(1.5, 0, 1.0), 0.0)
		"got_rifle": if st == "arm2": armed()
		"sw_water": water_n.on = false; Sfx.at(Sfx.alt("turbine_stop", "switch"), water_n.global_position, 6, 0.0, 60); say("r_lift"); go("flood")
		"sw_lift": ride()
		"zd_in": say("r_cabins")
		"zd_mid": if did("br"): post_bridge()
		"zd_top": storm_bridge()
		"sw_crane": if kr and kr.net and not kr.net.off: kr.net.drop()
func check_lab() -> void:
	G.hud.objective(objective()); if st == "lab" and G.player.suited and G.player.have.has("zev") and did("zev"): later(1.6, func(): beat = 1; go("cells"))
func armed() -> void: G.player.stripped = false; G.player.armor = maxf(G.player.armor, 60.0); go("engine_go"); say("r_engine"); save(Vector3(1208.5, 4.0, -37.5), PI / 2); G.level.trigger("zb_clear")
# ---- лаборатория: клетки ----
func cage() -> void: # твари уже сидят за стеклом и ждут
	if not pets.is_empty(): return
	for k in ["carrier", "spitter", "hound"]: var p: Vector3 = G.level.dens["cl_" + k].p; var n: Enemy = G.level.spawn({"kind": k, "p": [p.x, p.y, p.z], "trig": "pets", "rot": 180.0}); n.alert = false; pets[k] = n; n.rig.play("idle")
func glass(k: String) -> Node:
	for g in get_tree().get_nodes_in_group("hurt"): if g is Ent.Glass and g.id == "cg_" + k: return g
	return null
func release(k: String) -> void:
	var g := glass(k); if g: var c: Vector3 = g.global_position; Sfx.at("glass_break", c, 7, 0.05, 60); g.hurt(99999.0, c, Vector3(0, 0, 1)); Fx.flash(c, Color(1, 0.3, 0.2), 3, 8, 0.2); G.shake(0.3, c)
	if pets.has(k) and is_instance_valid(pets[k]) and not pets[k].dead: pets[k].alert = true; Sfx.at(k + "_idle", pets[k].global_position, 6, 0.1, 60)
func lab(dt: float) -> void:
	match beat:
		1: # за стеклом кабинета зажигается свет: человек в сером костюме
			beat = 2; obs = Rig.human("observer", M("zb_obs")); add_child(obs); obs.global_position = M("zb_obs"); obs.play("tie"); say("o_lab1"); Sfx.at("switch", M("zb_obs"), 4); save(M("zb_mid"), PI)
		2: if stt > 7.4: beat = 3; red_t = 9.0; obs.play("reach"); Sfx.ui("unlock", 2); release("carrier")
		3: if stt > 11.0: beat = 4; release("spitter")
		4: if stt > 15.5: beat = 5; release("hound")
		5: if stt > 17.0 and clear("pets"): beat = 6; wave("zb_w1"); stt = 0.0
		6: if stt > 3.0 and clear("zb_w1"): beat = 7; go("squad"); say("o_lab2"); save(M("zb_mid"), PI)
		7: if stt > 5.0: beat = 8; vanish(); wave("zb_w2"); G.level.trigger("zb_office") # отряд выходит из кабинета сам — дверь больше не заперта
		8: if stt > 8.0 and clear("zb_w2"): beat = 9; go("arm"); say("r_suit2"); save(M("zb_mid"), PI)
	if obs: var p := G.player.global_position; obs.look_at(Vector3(p.x, obs.global_position.y, p.z))
func vanish() -> void:
	if obs == null: return
	var o := obs.global_position; Fx.flash(o + Vector3.UP * 1.2, Color(0.4, 0.8, 1), 9, 12, 0.4); Fx.ring(o + Vector3.UP * 0.1, 2.2, Color(0.4, 0.85, 1), 0.5); Sfx.at("coil", o, -2, 0.0, 50); obs.queue_free(); obs = null
# ---- подъёмник ----
func ride() -> void:
	if st == "ride": return
	go("ride"); var D: Dictionary = G.level.doors; D.dcw.want = false; D.dcw.sealed = true; Sfx.ui("turbine_start", -4); var P: Player = G.player
	var cab := func(m: Vector3, q: Vector3) -> Vector3: return Vector3(clampf(q.x, m.x - 0.78, m.x + 0.78), q.y, clampf(q.z, m.z - 0.78, m.z + 0.78)) # кнопку можно нажать и с порога: герой всё равно едет внутри кабины
	var c0: Vector3 = cab.call(M("lift0"), P.global_position); if c0.distance_to(P.global_position) > 0.02: P.velocity = Vector3.ZERO; create_tween().tween_property(P, "global_position", c0, 0.25)
	later(1.5, func(): G.shake(0.4); Sfx.ui("groan", -2)); later(3.2, func(): G.shake(1.3); Sfx.ui("tent_slam_1", 6); Sfx.ui("groan", 4); G.hud.flash = 0.10; say("r_hit"))
	later(4.6, func():
		var o := M("lift1") - M("lift0"); P.global_position = cab.call(M("lift1"), P.global_position + o + Vector3.UP * 0.06); P.velocity = Vector3.ZERO; P.reset_physics_interpolation(); G.level.update_vis(P.global_position, true); Sfx.ui("land", -4); save(M("lift1"), -PI / 2); go("deck"); later(0.7, func(): G.level.trigger("lift_up"); Sfx.ui("door_open", -4)))
# ---- рубка ----
var crew: Array = []
func post_bridge() -> void: # захватчики стоят в рубке ещё до того, как поднимешься
	say("r_door"); save(Vector3(1200, 8.0, -102.0), 0.0); for e in waves.get("zd_br", []): var n: Enemy = G.level.spawn(e); n.alert = false; n.rig.play("idle"); crew.append(n)
	waves.erase("zd_br")
func storm_bridge() -> void:
	if not did("top"): return
	go("bridge"); for n in crew: if is_instance_valid(n) and not n.dead: n.alert = true; n.cd = randf_range(0.6, 1.4)
	Sfx.bark("contact", M("zd_br"))
func bridge_free() -> void:
	go("bow"); await G.main.scene("vera"); if not is_inside_tree(): return
	G.level.trigger("zd_clear"); save(Vector3(1200.8, 11.65, -107.6), 0.0); say("r_bow"); G.hud.objective(objective())
# ---- бак ----
func boss_on() -> void: if kr == null: kr = Kraken.new(); add_child(kr)
func meet() -> void:
	go("boss"); G.level.doors.dd.want = false; G.level.doors.dd.sealed = true; boss_on(); await G.main.scene("kraken"); if not is_inside_tree(): return
	G.main.place(M("ze_mid") + Vector3(0, 0.05, 0), -PI / 2); save(M("ze_mid") + Vector3(0, 0.05, 0), -PI / 2); G.hud.show_boss(kr); kr.begin(); G.hud.objective(objective()); say("r_boss4", 5.0)
func save_mid() -> void: save(M("ze_mid") + Vector3(0, -0.95, 0), 0.0); G.hud.objective(objective())
func head_up() -> void: G.hud.objective(objective()); if did("head"): say("r_head")
func clamped() -> void: crane = true; tilt = 1.0; save_mid(); say("r_crane"); G.hud.objective(objective())
func crane_ok() -> bool: return kr != null and kr.st == "clamp" and kr.stt > 1.4 and not kr.net.off
func brood(k: int) -> void: # клещи и гончие лезут через борт
	var n := [1, 2, 3][G.diff] as int + k; if G.main.foes_near(60.0) > 4: return
	for i in n: var s := -1.0 if randf() < 0.5 else 1.0; var z := randf_range(-140, -120); var e: Enemy = G.level.spawn_at("hound" if k == 1 and i == 0 else "mite", Vector3(1200 + s * 11.6, 9.4, z)); e.set_meta("trig", "brood"); e.velocity = Vector3(-s * 5.0, 5.0, 0); e.vy = 5.0; Kraken.splash(Vector3(1200 + s * 13.0, 1.6, z), 0.5)
func kraken_dead() -> void:
	st = "over"; tilt = 0.0; G.hud.show_boss(null); G.hud.objective(""); G.radio.emit("r_krdead"); for e in get_tree().get_nodes_in_group("enemy"): if not e.dead: e.hurt(9999, e.global_position, Vector3.UP, "blast")
	later(6.4, func(): if not G.player.dead: G.main.act_done("ZA"))
# ---- каждый кадр ----
func tick(dt: float) -> void:
	t += dt; stt += dt; var P: Player = G.player; var p := P.global_position; var z: String = G.level.cur; sway(dt, z)
	match st:
		"hold": if z == "ZB" and p.z < -35.6: enter_lab()
		"cells", "squad": lab(dt)
		"arm2": if stt > 40.0 and P.have.size() > 3: armed()
		"engine_go": if z == "ZC": go("engine"); save(Vector3(1189.6, 4.0, -61.4), 0.0); squad("zc1", [["soldier", ["kc1"], 0.0], ["soldier", ["kc1", "kc2"], 1.2]])
		"engine": engine(p)
		"flood": if water_n.on and p.z < -86.0 and did("fl"): say("r_flood"); save(Vector3(1189.5, 0.0, -83.4), 0.0)
		"bridge": if stt > 1.0 and crew.all(func(n): return not is_instance_valid(n) or n.dead) and not P.dead: bridge_free()
		"bow": if z == "ZE" and p.z < -114.6: meet()
		"boss": if p.y < 4.6 and not P.dead: P.hurt(9999.0, p, Vector3.UP, "fall")
	if z == "ZD" and p.y > 10.8:
		if G.level.force_vis.is_empty(): G.level.force_vis = ["ZE"]; G.level.update_vis(p, true)
	elif not G.level.force_vis.is_empty(): G.level.force_vis = []; G.level.update_vis(p, true)
	var out := z == "ZE"; snow.emitting = out; if out: snow.global_position = P.cam.global_position + Vector3(-7.0, 2.0, -2.0)
	knock -= dt; if knock < 0: knock = randf_range(14, 30); if z in ["ZA", "ZB", "ZC", "ZD"] and st != "ride": Sfx.at("groan", p + Vector3(randf_range(-14, 14), randf_range(-3, 6), randf_range(-14, 14)), -8, 0.2, 60)
func enter_lab() -> void:
	go("lab"); save(Vector3(1193.0, 4.0, -36.4), 0.0); cage(); for e in get_tree().get_nodes_in_group("enemy"): if e.calm and not e.alert: e.queue_free()
func engine(p: Vector3) -> void:
	if p.z < -70.0 and p.y < 3.2 and did("hv") or stt > 6.0 and clear("zc1") and did("hv"): squad("zc2", [["heavy", ["kc1", "kc2"], 0.0], ["soldier", ["kc1", "kc2"], 1.4]]); say("r_heavy", 2.0)
	if once.has("hv") and stt > 8.0 and clear("zc1") and clear("zc2") and did("mt"): squad("zc3", [["mite", ["vc1", "vc2"], 0.0], ["mite", ["vc2", "vc1"], 0.8], ["mite", ["vc1", "vc2"], 1.6], ["carrier", ["kc2", "kc1"], 1.0], ["spitter", ["kc2", "kc1"], 3.0]]); stt = 0.0
	if once.has("mt") and stt > 3.0 and clear("zc3") or p.z < -86.0: go("flood")
func sway(dt: float, z: String) -> void: # качка: медленный крен камеры, небо кренится навстречу
	roll = sin(t * 0.42) * 0.010 + sin(t * 0.27 + 1.0) * 0.006; tilt_v = lerpf(tilt_v, tilt, dt * 0.8); G.player.roll = roll * (1.0 if z == "ZE" else 0.75) + tilt_v * 0.012; if dome: dome.rotation = Vector3(-tilt_v * 0.05 + sin(t * 0.33) * 0.006, 0, -roll * 1.8)
	if red_t > 0.0: red_t -= dt; if int(red_t * 2.0) != int((red_t + dt) * 2.0) and int(red_t * 2.0) % 2 == 0: Sfx.at(Sfx.alt("alarm", "horn"), M("zb_table") + Vector3.UP * 3.0, -6, 0.0, 40); Fx.flash(M("zb_table") + Vector3.UP * 2.6, Color(1, 0.12, 0.06), 4.5, 16, 0.4)
var tilt_v := 0.0
func alarm(_e) -> void:
	if alarmed: return
	alarmed = true; say("r_spotted"); Sfx.ui("horn", -8)
func revived() -> void: # новая попытка этапа
	match st:
		"cell", "hold", "lab":
			alarmed = false
			for e in get_tree().get_nodes_in_group("enemy"): if e.calm: e.stand_down(); e.sus = 0.0; e.inv = Vector3.INF; if e.route.size(): e.global_position = e.route[0]; e.ri = 0
		"cells", "squad": retry_lab()
		"engine":
			for e in get_tree().get_nodes_in_group("enemy"): if e.global_position.distance_to(G.player.global_position) < 14.0: e.global_position = e.get_meta("home")
		"bridge":
			for n in crew: if is_instance_valid(n) and not n.dead: n.global_position = n.get_meta("home"); n.alert = false
			once.erase("top"); G.level.add_child(Ent.trigger({"t": "trigger", "id": "zd_top", "s": [2, 1.6, 2.2]}, Vector3(1196.4, 12.4, -107.6))); st = "deck"
		"boss":
			for e in get_tree().get_nodes_in_group("enemy"): if not e.dead: Fx.ring(e.global_position, 1.2, Color(0.5, 0.8, 1)); e.queue_free()
			kr.reset()
	G.hud.objective(objective())
func retry_lab() -> void: # лаборатория заново с того же удара часов
	for e in get_tree().get_nodes_in_group("enemy"): if not e.dead and e.alert and e.has_meta("home"): e.global_position = e.get_meta("home"); e.cd = 2.5
func music() -> Array:
	match st:
		"cell", "hold": return ["combat", -10] if G.main.fight > 0 else [Sfx.alt("mus_stealth", "mus_tension").trim_prefix("mus_"), -13]
		"cells", "squad", "bridge": return ["combat", -8]
		"bow": return ["tension", -10]
		"boss": return [Sfx.alt("mus_kraken", "mus_boss").trim_prefix("mus_"), -6]
		"over": return ["", 0]
	return ["combat", -9] if G.main.fight > 0 else ["ambient", -12]
func _exit_tree() -> void: if G.player: G.player.roll = 0.0; G.player.wade = 0.0; if G.event.is_connected(_ev): G.event.disconnect(_ev)
