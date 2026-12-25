extends Node3D
# Сборка игры: загрузка, ход раунда, снаряды, контрольные точки.
const CP := {"Z1": [Vector3(0, 0, -10), 0.0], "Z2": [Vector3(15, 0, -27.6), -90.0], "Z3": [Vector3(30, 0, -35.6), 0.0], "Z4": [Vector3(30, -4, -57), 0.0], "Z5": [Vector3(13, -9, -74), 90.0], "Z6": [Vector3(-4, -9, -87), 0.0], "Z7": [Vector3(-4, -9, -129), 0.0], "Z8": [Vector3(-4, -9, -138), 0.0]}
const EXPO := {"Z0": 3.2, "Z1": 3.4, "Z2": 2.6, "Z3": 2.6, "Z4": 1.5, "Z5": 2.8, "Z6": 3.6, "Z7": 3.0, "Z8": 2.3, "ZX": 3.4}
const OBJ := {"Z0": "Выберитесь из технического поста", "Z1": "Найдите путь к лаборатории", "Z2": "Снимите блокировку с дальней двери", "Z3": "Спуститесь в машинный зал", "Z4": "Запустите три насоса, чтобы открыть склад", "Z5": "Пробейтесь через склад", "Z6": "Перейдите ледяной разлом", "Z7": "Подготовьтесь и войдите в портальный зал", "Z8": "Закройте портал"}
const RADIO := {
	"r_start": ["ВЕРА", "Лёша, ты живой? Датчики костюма ожили… Слушай меня: портал пробило, станция теряет тепло. Возьми монтировку и выбивай дверь."],
	"r_corridor": ["ВЕРА", "Осторожно, в коридоре что-то двигается. Это не наши. Пистолет должен быть у охраны, дальше по коридору."],
	"r_lab": ["ВЕРА", "Лаборатория… Они держали образцы в капсулах. Капсулы пустые. Пульт блокировки у дальней стены."],
	"r_tunnel": ["ВЕРА", "Техническая лестница ведёт к машинному залу. Там крупные твари, они бьют волной — не стой на месте."],
	"r_hall": ["ВЕРА", "Без охлаждения портал не погасить. Запусти все три насоса, тогда откроется склад."],
	"r_pumps": ["ВЕРА", "Давление есть! Склад открыт. Лёш… на внешнем канале кто-то говорит. Это не спасатели."],
	"r_ware": ["НЕИЗВЕСТНЫЙ", "Группа «Полюс», приказ прежний: свидетелей не оставлять. Объект нужен целым."],
	"r_clear": ["ВЕРА", "Они пришли зачищать, а не спасать. Дальше разлом. Мост держится, но не задерживайся."],
	"r_cave": ["ВЕРА", "Под тобой двести метров воды и льда. Ищи разрядник «Ольха» — группа Седова пошла с ним к порталу и не вернулась."],
	"r_airlock": ["ВЕРА", "Это последний шлюз. Заряди костюм, собери всё. За дверью то, ради чего нас сюда прислали."],
	"r_boss": ["ВЕРА", "Его держит поле портала! Разряжай катушки — щит спадёт на несколько секунд. Бей, пока он открыт!"],
	"r_half": ["ВЕРА", "Работает! Он теряет связь с той стороной. Ещё катушку!"],
	"r_out": ["ВЕРА", "Портал схлопывается. Лёша, беги… Лёша?"]}
var env: Environment; var level: Node3D; var player: Player; var hud: Hud; var cut: Cut; var boss: Boss; var mode := "load"; var nav: NavigationRegion3D; var portal: MeshInstance3D; var portal_mat: ShaderMaterial; var portal_light: OmniLight3D; var portal_pow := 0.25; var shots: Array = []; var mines: Array = []; var cp_z := ""; var boss_cp := false; var radio_q: Array = []; var radio_t := 0.0; var cap_t := 0.0; var fight := 0.0; var cur_z := ""; var auto: Node; var played := false
func _ready() -> void:
	G.main = self; process_mode = Node.PROCESS_MODE_ALWAYS; Engine.time_scale = float(G.args.get("ts", "1"))
	hud = Hud.new(); add_child(hud); G.hud = hud; cut = Cut.new(); add_child(cut)
	var we := WorldEnvironment.new(); env = Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color.BLACK; env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color.BLACK
	env.tonemap_mode = Environment.TONE_MAPPER_AGX; env.tonemap_exposure = 2.0; env.tonemap_white = 8.0; env.glow_enabled = true; env.glow_intensity = 0.55; env.glow_bloom = 0.04; env.glow_hdr_threshold = 1.0; env.glow_hdr_scale = 2.0; env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN; we.environment = env; add_child(we)
	G.radio.connect(radio); G.objective.connect(hud.objective); G.event.connect(on_event); hud.start_pressed.connect(begin); hud.resume_pressed.connect(resume); hud.restart_pressed.connect(func(): G.flags.clear(); G.level = null; G.player = null; G.stats = {"kills": 0, "shots": 0, "hits": 0, "deaths": 0, "time": 0.0, "secrets": 0}; get_tree().paused = false; G.paused = false; G.in_cut = false; G.args.erase("cp"); get_tree().reload_current_scene())
	await get_tree().process_frame; await build(); await warm(); hud.loading(-1.0); G.state("ready", true); update_state()
	if G.args.has("snap"): add_child(load("res://scripts/snap.gd").new()); return
	if G.args.has("auto") or G.args.has("cp") or G.args.has("play"): begin()
	else: mode = "menu"; hud.menu(true); cut.menu_cam(true); Sfx.music("menu", -9)
func build() -> void:
	Mats.boot(); Fx.setup(self); level = load("res://scripts/level.gd").new(); level.name = "Level"; G.level = level; add_child(level); level.process_mode = Node.PROCESS_MODE_PAUSABLE
	var i := 0
	for n in level.ZN: hud.loading(0.05 + 0.75 * i / level.ZN.size()); i += 1; await get_tree().process_frame; level.load_zone(n)
	player = Player.new(); player.process_mode = Node.PROCESS_MODE_PAUSABLE; G.player = player; add_child(player); hud.loading(0.86); await get_tree().process_frame
	level.setup_ents(); G.in_cut = true; hud.loading(0.92); await get_tree().process_frame
	nav = NavigationRegion3D.new(); add_child(nav); level.nav_map = get_world_3d().navigation_map; NavigationServer3D.map_set_cell_size(level.nav_map, 0.2); NavigationServer3D.map_set_cell_height(level.nav_map, 0.1)
	if ResourceLoader.exists("res://level/nav.res") and not G.args.has("bakenav"): nav.navigation_mesh = load("res://level/nav.res")
	else:
		var nm := NavigationMesh.new(); nm.cell_size = 0.2; nm.cell_height = 0.1; nm.agent_radius = 0.4; nm.agent_height = 1.6; nm.agent_max_climb = 0.4; nm.agent_max_slope = 48; nm.geometry_parsed_geometry_type = NavigationMesh.PARSED_GEOMETRY_STATIC_COLLIDERS; nm.geometry_source_geometry_mode = NavigationMesh.SOURCE_GEOMETRY_GROUPS_EXPLICIT; nm.geometry_source_group_name = "navsrc"; nm.region_min_size = 6; nm.vertices_per_polygon = 6; nm.filter_baking_aabb = AABB(Vector3(-30, -12, -180), Vector3(80, 14, 182))
		var sg := NavigationMeshSourceGeometryData3D.new(); NavigationServer3D.parse_source_geometry_data(nm, sg, level); NavigationServer3D.bake_from_source_geometry_data(nm, sg); nav.navigation_mesh = nm; print("NAV polys ", nm.get_polygon_count())
		if G.args.has("bakenav"): ResourceSaver.save(nm, "res://level/nav.res"); print("NAV SAVED"); get_tree().quit()
	player.global_position = level.start.origin; level.update_vis(player.global_position, true)
func warm() -> void:
	# прогрев шейдеров: один кадр из центра каждой зоны под экраном загрузки
	hud.loading(0.95); var c := Camera3D.new(); c.far = 400; c.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(c); c.current = true
	for n in level.ZN:
		level.force_vis = [n]; level.cur = n
		for k in level.zones: level.zones[k].root.visible = k == n
		c.global_position = level.zones[n].c; 
		for r in 2: c.rotation.y = r * PI; await get_tree().process_frame
	level.force_vis = []; level.cur = "Z0"; c.queue_free(); level.update_vis(player.global_position, true)
func begin() -> void:
	if G.args.has("film"): film()
	hud.menu(false); cut.menu_cam(false); played = true; capture(); var cp: String = G.args.get("cp", "")
	if cp != "" and (CP.has(cp) or cp == "Z0"):
		loadout(cp); if cp != "Z0": place(CP[cp][0], deg_to_rad(CP[cp][1]))
		else: place(level.start.origin, 0.0)
		start_play()
	elif G.args.has("nointro"): place(level.start.origin, 0.0); start_play()
	else:
		mode = "cut"; await cut.intro(); place(level.start.origin, 0.0); start_play()
	if G.args.has("auto"): auto = load("res://scripts/auto.gd").new(); add_child(auto)
func start_play() -> void:
	mode = "play"; G.in_cut = false; player.cam.current = true; hud.hud_on(true); hud.objective(OBJ.get(level.zone_of(player.global_position), "")); level.update_vis(player.global_position, true)
	if not G.args.has("cp"): radio("r_start"); hud.tip("WASD — движение,  мышь — обзор,  E — действие,  Shift — бег,  C — присесть")
func loadout(z: String) -> void:
	var i: int = level.ZN.find(z); if i >= 1: player.give("crowbar")
	if i >= 2: player.give("pistol"); player.ammo.pistol = 75
	if i >= 4: player.give("grenade")
	if i >= 5: player.give("shotgun"); player.ammo.shotgun = 30
	if i >= 6: player.give("mine")
	if i >= 7: player.give("arcgun"); player.ammo.arcgun = 120
	player.armor = 60
	for j in range(1, i + 1): var d := "d%d" % (j - 1); if level.doors.has(d): level.doors[d].locked = false
	if i >= 1: for b in get_tree().get_nodes_in_group("hurt"): if b is Ent.Barricade: b.queue_free()
	if i >= 5: G.flags["pumps_all"] = true
func place(p: Vector3, r: float) -> void: player.global_position = p + Vector3.UP * 0.05; player.yaw = r; player.rotation.y = r; player.velocity = Vector3.ZERO; player.reset_physics_interpolation(); level.checkpoint = p; level.check_rot = r; level.update_vis(p, true)
func capture() -> void: if not G.args.has("auto") and not G.args.has("nolock"): Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
func release() -> void: Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
func resume() -> void: hud.pause(false); G.paused = false; get_tree().paused = false; cap_t = 0.0; capture()
func pause() -> void:
	if G.paused or mode in ["menu", "load", "end"]: return
	G.paused = true; get_tree().paused = true; release(); hud.pause(true)
func _unhandled_input(ev: InputEvent) -> void:
	if ev is InputEventKey and ev.pressed and not ev.echo:
		if ev.physical_keycode == KEY_ESCAPE or ev.physical_keycode == KEY_P:
			if G.paused: resume()
			else: pause()
		elif G.in_cut and mode == "cut" and ev.physical_keycode in [KEY_SPACE, KEY_ENTER]: cut.skip = true
	elif ev is InputEventMouseButton and ev.pressed and mode in ["play", "cut"] and not G.paused and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED: capture()
func _notification(w: int) -> void:
	if w == NOTIFICATION_APPLICATION_FOCUS_OUT and mode == "play" and not G.args.has("auto") and not G.args.has("nolock"): pause()
func film() -> void:
	var i := 0; var st := float(G.args.get("fi", "1.0"))
	while true:
		await get_tree().create_timer(st, true, false, true).timeout; await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_jpg("%s/f%03d.jpg" % [G.args.film, i], 0.85); i += 1
		if i >= int(G.args.get("fn", "40")): get_tree().quit()
func _process(dt: float) -> void:
	if mode == "load": return
	env.tonemap_exposure = lerpf(env.tonemap_exposure, EXPO[level.cur], clampf(dt * (2.5 if mode != "snap" else 60.0), 0, 1))
	if mode == "play" and not G.paused and not G.args.has("auto") and not G.args.has("nolock"):
		cap_t = 0.0 if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED else cap_t + dt
		if cap_t > 1.6: cap_t = 0.0; pause()
	if G.paused: return
	portal_fx(dt)
	if radio_t > 0: radio_t -= dt
	elif radio_q.size(): var r: Array = RADIO[radio_q[0]]; var id: String = radio_q.pop_front(); var l := Sfx.say("v_" + id); radio_t = maxf(l + 0.6, 2.2 + r[1].length() * 0.052); hud.sub(r[0], r[1], radio_t)
	if mode != "play": return
	G.stats.time += dt; projectiles(dt); level.update_vis(player.global_position)
	var z: String = level.cur
	if z != cur_z: cur_z = z; enter(z)
	var n := 0; for e in get_tree().get_nodes_in_group("enemy"): if not e.dead and e.alert and e.global_position.distance_to(player.global_position) < 26: n += 1
	fight = 5.0 if n > 0 else fight - dt
	if G.flags.has("boss_live"): Sfx.music("boss", -7)
	elif G.flags.has("won"): pass
	else: Sfx.music("combat" if fight > 0 else ("cold" if z in ["Z6", "Z7"] else "ambient"), -9 if fight > 0 else -12)
	if (G.flags.has("t5a") and G.flags.has("t5b") or G.flags.has("t5b")) and not G.flags.has("clear_soldier") and level.alive("soldier") + level.pending("soldier") == 0: level.trigger("clear_soldier"); radio("r_clear"); hud.objective("Склад зачищен. Выход открыт")
	if player.global_position.y < -21 and not player.dead: player.hurt(9999, player.global_position, Vector3.UP, "fall")
	st_t -= dt
	if st_t <= 0: st_t = 0.25; update_state()
var st_t := 0.0
func update_state() -> void: G.state("mode", mode); G.state("zone", cur_z); G.state("hp", player.hp); G.state("kills", G.stats.kills); G.state("deaths", G.stats.deaths); G.state("pos", [snappedf(player.global_position.x, 0.1), snappedf(player.global_position.y, 0.1), snappedf(player.global_position.z, 0.1)]); G.state("alive", level.alive()); G.state("fps", Engine.get_frames_per_second()); G.state("weapon", player.cur); G.state("boss", boss.hp if boss else -1); G.state("flags", G.flags.keys())
func enter(z: String) -> void:
	hud.objective(OBJ.get(z, "")); var i: int = level.ZN.find(z); Sfx.ambience("amb_" + ("cave" if z == "Z6" else ("hall" if z in ["Z4", "Z8"] else "base")), -16)
	if CP.has(z) and i > level.ZN.find(cp_z) and z != "Z8": cp_z = z; level.checkpoint = CP[z][0]; level.check_rot = deg_to_rad(CP[z][1]); hud.saved()
func on_event(id: String) -> void:
	if id == "t_boss" and not G.flags.has("boss_seen"): boss_intro()
	elif id.begins_with("use_coil"): use_coil(id.trim_prefix("use_"))
	elif id == "sw_lab": hud.objective("Блокировка снята. Идите к двери на север")
	elif id == "pumps_all": hud.objective("Все насосы работают. Склад открыт")
func boss_intro() -> void:
	G.flags["boss_seen"] = true; mode = "cut"; G.in_cut = true; hud.hud_on(false); Sfx.music("", 0, 1.0); level.doors.d7.want = false; level.doors.d7.sealed = true; clear_shots()
	for e in get_tree().get_nodes_in_group("enemy"): e.queue_free()
	boss = Boss.new(); boss.position = G.flags.boss_pos; add_child(boss); boss.process_mode = Node.PROCESS_MODE_PAUSABLE; await cut.pre_boss(); G.in_cut = false; mode = "play"; player.cam.current = true; hud.hud_on(true); hud.show_boss(boss); G.flags["boss_live"] = true; boss.live = true; boss_cp = true; level.checkpoint = CP.Z8[0]; level.check_rot = 0.0; hud.objective("Разрядите катушку, чтобы снять щит Привратника"); radio("r_boss"); hud.saved()
func use_coil(id: String) -> void:
	if boss == null or not boss.live: return
	var p: Vector3 = G.flags[id + "_pos"]; Sfx.at("coil", p, 8, 0.02, 90); for i in 7: get_tree().create_timer(i * 0.07).timeout.connect(func(): Fx.arc(p, boss.core(), Color(0.5, 0.85, 1.0), 0.09, 0.16, 1.6); Fx.flash(p, Color(0.5, 0.85, 1.0), 6, 20, 0.12))
	boss.strip(); G.shake(0.5)
func boss_dead() -> void:
	G.flags["won"] = true; G.flags.erase("boss_live"); mode = "cut"; G.in_cut = true; hud.show_boss(null); hud.hud_on(false); clear_shots(); Sfx.music("", 0, 2.0)
	for e in get_tree().get_nodes_in_group("enemy"): if not e.dead: e.die("blast")
	await cut.ending(); mode = "end"; release(); hud.finale(); G.state("mode", "end"); G.state("won", true)
func radio(id: String) -> void: if RADIO.has(id) and not G.flags.has("said_" + id): G.flags["said_" + id] = true; radio_q.append(id)
func player_died() -> void:
	hud.dead(true); await get_tree().create_timer(2.6, false).timeout; clear_shots(); player.revive(level.checkpoint + Vector3.UP * 0.05, level.check_rot); hud.dead(false); level.update_vis(player.global_position, true)
	for e in get_tree().get_nodes_in_group("enemy"):
		if not e.dead and e.has_meta("home") and e.global_position.distance_to(player.global_position) < 14: e.global_position = e.get_meta("home")
	if boss and boss.live: boss.calm()
	player.cam.current = true
func enemy_died(_e) -> void: pass
func drop(kind: String, p: Vector3) -> void: var k := Ent.Pickup.new(); k.setup(kind, p + Vector3(randf_range(-0.4, 0.4), 0.05, randf_range(-0.4, 0.4)), 0); level.call_deferred("add_child", k)
func clear_shots() -> void:
	for s in shots: if is_instance_valid(s.n): s.n.queue_free()
	shots.clear()
func portal_at(p: Vector3, r: float, par: Node3D) -> void:
	portal = MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2.ONE * r * 2; pm.subdivide_width = 40; pm.subdivide_depth = 40; pm.orientation = PlaneMesh.FACE_Z; portal.mesh = pm; portal_mat = ShaderMaterial.new(); portal_mat.shader = load("res://shaders/portal.gdshader"); portal_mat.set_shader_parameter("noise_tex", Mats.noise); portal.material_override = portal_mat; portal.position = p; par.add_child(portal)
	portal_light = OmniLight3D.new(); portal_light.position = p + Vector3(0, 0, 3); portal_light.omni_range = 30; portal_light.light_color = Color(0.35, 0.75, 1.0); portal_light.light_energy = 1.0; portal_light.light_cull_mask = 3; portal_light.shadow_enabled = false; par.add_child(portal_light)
var pp := 0.0
func portal_fx(dt: float) -> void:
	pp = lerpf(pp, portal_pow, clampf(dt * 1.5, 0, 1)); portal_mat.set_shader_parameter("power", pp * (0.96 + 0.04 * sin(Time.get_ticks_msec() * 0.013))); portal_light.light_energy = pp * (2.4 + 0.5 * sin(Time.get_ticks_msec() * 0.021))
# ---- снаряды ----
func ball(col: Color, s: float, hot := 3.0) -> Node3D:
	var n := Node3D.new(); add_child(n); var mi := MeshInstance3D.new(); var sm := SphereMesh.new(); sm.radius = s; sm.height = s * 2; sm.radial_segments = 16; sm.rings = 8; mi.mesh = sm; var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = Color(col.r * hot, col.g * hot, col.b * hot); mi.material_override = m; n.add_child(mi)
	var h := MeshInstance3D.new(); var q := QuadMesh.new(); q.size = Vector2.ONE * s * 9; var hm: StandardMaterial3D = Fx.add_mat.duplicate(); hm.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED; hm.vertex_color_use_as_albedo = false; hm.albedo_color = Color(col.r, col.g, col.b, 0.7); q.material = hm; h.mesh = q; n.add_child(h); return n
func shot(k: String, p: Vector3, v: Vector3, dmg: float, n: Node3D, o := {}) -> void: n.global_position = p; var s := {"k": k, "v": v, "dmg": dmg, "n": n, "t": 0.0, "g": 0.0, "mask": 1 | 2 | 8}; s.merge(o, true); shots.append(s)
func acid(p: Vector3, v: Vector3, dmg: float) -> void: shot("acid", p, v, dmg, ball(Color(0.45, 1.0, 0.15), 0.12, 2.0), {"g": 9.0})
func bolt(p: Vector3, v: Vector3, dmg: float) -> void: shot("bolt", p, v, dmg, ball(Color(1.0, 0.3, 0.15), 0.06, 4.0))
func void_orb(p: Vector3, v: Vector3, dmg: float) -> void: shot("void", p, v, dmg, ball(Color(0.55, 0.3, 1.0), 0.28, 3.0), {"home": 1.1})
func orb(p: Vector3, v: Vector3, dmg: float) -> void: shot("orb", p, v, dmg, ball(Color(0.35, 0.8, 1.0), 0.17, 4.0), {"mask": 1 | 4 | 8})
func throw_grenade(p: Vector3, v: Vector3, fuse: float, by_player: bool) -> void:
	var b := RigidBody3D.new(); b.collision_layer = 0; b.collision_mask = 1 | 8; b.mass = 0.5; b.continuous_cd = true; var cs := CollisionShape3D.new(); var sp := SphereShape3D.new(); sp.radius = 0.07; cs.shape = sp; b.add_child(cs); var pm := PhysicsMaterial.new(); pm.bounce = 0.35; pm.friction = 0.8; b.physics_material_override = pm; b.angular_damp = 2.0; add_child(b); b.global_position = p; b.linear_velocity = v; b.angular_velocity = Vector3(randf(), randf(), randf()) * 12; var m := Ent.model("pk_grenade", p); b.add_child(m); b.process_mode = Node.PROCESS_MODE_PAUSABLE
	get_tree().create_timer(fuse, false).timeout.connect(func(): if is_instance_valid(b): Fx.explode(b.global_position + Vector3.UP * 0.2, 130 if by_player else 38, 5.5, player if by_player else null); b.queue_free())
func place_mine(p: Vector3, nrm: Vector3) -> void:
	var m := Ent.model("pk_mine", p); add_child(m); m.global_position = p; if nrm.y < 0.95: m.quaternion = Quaternion(Vector3.UP, nrm)
	mines.append({"n": m, "t": 1.0, "p": p + nrm * 0.1})
func projectiles(dt: float) -> void:
	var ss := get_world_3d().direct_space_state
	for s in shots.duplicate():
		if not is_instance_valid(s.n): shots.erase(s); continue
		s.t += dt; s.v.y -= s.g * dt; if s.has("home") and not player.dead: var want: Vector3 = (player.global_position + Vector3.UP * 1.2 - s.n.global_position).normalized() * s.v.length(); s.v = s.v.lerp(want, clampf(dt * s.home, 0, 1)).normalized() * s.v.length()
		var a: Vector3 = s.n.global_position; var b: Vector3 = a + s.v * dt; var q := PhysicsRayQueryParameters3D.create(a, b, s.mask); if s.k == "orb": q.exclude = [player.get_rid()]
		var r := ss.intersect_ray(q)
		if s.k in ["bolt", "void", "acid"] and not player.dead and r.is_empty() and Geometry3D.get_closest_point_to_segment(player.global_position + Vector3.UP * 1.0, a, b).distance_to(player.global_position + Vector3.UP * 1.0) < (0.75 if s.k == "void" else 0.5): r = {"position": b, "normal": -s.v.normalized(), "collider": player}
		if r or s.t > 7.0:
			var p: Vector3 = r.position if r else b
			match s.k:
				"acid": Fx.parts(p, Vector3.UP, {"n": 16, "life": 0.6, "size": 0.12, "v0": 1.5, "v1": 5.0, "gc": [Color(0.5, 1.4, 0.15, 1), Color(0.2, 0.6, 0.05, 0)]}); Sfx.at("acid_hit", p); Fx.flash(p, Color(0.4, 1, 0.2), 2, 5, 0.2); splash(p, s.dmg, 1.7)
				"bolt": Fx.impact(p, r.get("normal", Vector3.UP), "metal"); if r and r.collider == player: player.hurt(s.dmg * G.dmg_mul(), a, s.v.normalized())
				"void": Fx.parts(p, Vector3.UP, {"n": 20, "life": 0.5, "size": 0.25, "v0": 1.0, "v1": 6.0, "g": 0.0, "gc": [Color(1.2, 0.7, 2, 1), Color(0.4, 0.1, 1, 0)]}); Fx.flash(p, Color(0.6, 0.3, 1), 5, 9, 0.25); Sfx.at("orb_hit", p); splash(p, s.dmg, 2.2)
				"orb":
					Fx.ring(p, 3.5, Color(0.4, 0.85, 1)); Fx.flash(p, Color(0.4, 0.85, 1), 8, 12, 0.35); Sfx.at("orb_hit", p, 4); G.shake(0.3, p)
					for e in get_tree().get_nodes_in_group("hurt"):
						if e == player: continue
						var c: Vector3 = e.global_position + Vector3.UP * e.get_meta("h", 0.5); var d := c.distance_to(p)
						if d < 4.5: Fx.arc(p, c, Color(0.45, 0.85, 1), 0.03, 0.15, 0.5); e.hurt(s.dmg * (1.0 - d / 7.0), c, (c - p).normalized(), "arc")
			s.n.queue_free(); shots.erase(s)
		else: s.n.global_position = b; if s.k in ["acid", "void"] and randf() < 0.5: Fx.parts(b, Vector3.UP, {"n": 1, "life": 0.4, "size": 0.18, "v0": 0.0, "v1": 0.4, "g": 0.0, "gc": [Color(0.4, 0.9, 0.1, 0.5), Color(0.2, 0.5, 0, 0)] if s.k == "acid" else [Color(0.7, 0.4, 1.4, 0.6), Color(0.3, 0.1, 0.8, 0)]})
	for m in mines.duplicate():
		m.t -= dt
		if m.t < 0:
			for e in get_tree().get_nodes_in_group("enemy") + ([boss] if boss and boss.live else []): if (e is Boss or not e.dead) and e.global_position.distance_to(m.p) < (2.0 if not e is Boss else 4.5): Fx.explode(m.p, 170, 6.0, player); m.n.queue_free(); mines.erase(m); break
func splash(p: Vector3, dmg: float, r: float) -> void:
	var d: float = (player.global_position + Vector3.UP).distance_to(p); if d < r: player.hurt(dmg * G.dmg_mul() * (1.0 - d / r * 0.5), p, (player.global_position - p).normalized())
