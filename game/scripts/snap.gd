extends Node
# Съёмка контрольных кадров: snap=<json>, out=<папка>
func _ready() -> void:
	var L: Array = JSON.parse_string(FileAccess.get_file_as_string(G.args.snap)); var pl: Player = G.player; var od: String = G.args.get("out", "/tmp"); G.main.mode = "snap"; G.in_cut = false; pl.set_physics_process(false); pl.god = true; pl.collision_layer = 0; pl.cam.current = true
	var fl: Flip = null
	if G.args.get("act", "") in ["ZT", "ZG"]: Flip.open(24.0 if G.args.act == "ZT" else 14.0, 0.0); fl = Flip.new(); add_child(fl); fl.set_physics_process(false); fl.set_process(false); if G.args.act == "ZT": G.level.add_child(Town.Way.new())
	if G.args.has("walk"): await walkto(pl); get_tree().quit(); return
	if G.args.has("bscan"): await bscan(pl, fl, od); get_tree().quit(); return
	for s in L:
		if fl and s.get("flip", false) != Flip.on: fl.turn(true)
		if G.args.has("backs"): backs(get_tree().root)
		pl.global_position = Vector3(s.p[0], s.p[1], s.p[2]); pl.yaw = deg_to_rad(s.get("yaw", 0.0)); pl.rotation.y = pl.yaw; pl.pitch = deg_to_rad(s.get("pitch", 0.0)); pl.reset_physics_interpolation(); var bz: String = G.level.band(s.p[0]); G.level.cur = s.get("zone", bz if bz != "" else "Z0"); G.level.update_vis(pl.global_position, true)
		if G.main.act is Town: G.main.act.weather(0.0, pl, G.level.cur)
		if s.has("force"): G.level.force_vis = s.force; G.level.update_vis(pl.global_position, true)
		if s.has("give"):
			if s.give in ["grenade", "mine"]: pl.ammo[s.give] = 3; pl.have[s.give] = true
			else: pl.give(s.give)
			pl.select(s.give); pl._process(0.3); pl._process(0.1)
		if s.has("spawn"):
			for e in s.spawn: var en = G.level.spawn_at(e[0], Vector3(e[1], e[2], e[3])); en.rotation.y = deg_to_rad(e[4]); en.alert = false
		if s.has("boss"):
			if G.main.get("boss") == null or not is_instance_valid(G.main.boss): G.main.boss = Boss.new(); G.main.add_child(G.main.boss)
			var b = G.main.boss; b.global_position = Vector3(s.boss[1], s.boss[2], s.boss[3]); b.rotation.y = deg_to_rad(s.boss[4]); b.shield = s.get("sh", 0.0); b.g.play(s.boss[0], 1.0, true); b.g.ap.seek(s.boss[5], true); b.reset_physics_interpolation()
		pl.flash.visible = s.get("flash", false); G.main.hud.hud_on(s.get("hud", false))
		for i in int(s.get("f", 14)): await get_tree().process_frame
		if s.has("rmb"): pl.auto["f2"] = true; await get_tree().create_timer(s.rmb).timeout
		if s.has("fire"): pl.auto["f1"] = true; await get_tree().create_timer(s.fire).timeout
		if s.has("swing"): pl.swing_s = s.get("ss", 1.0); for i in 3: pl.swing = s.swing; pl.pose(0.0, 0.0, 0.0); await get_tree().process_frame
		if s.has("seq"): await seq(pl, s, od); continue
		await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image(); im.save_png("%s/%s.png" % [od, s.n]); pl.auto.erase("f1"); pl.auto.erase("f2")
	get_tree().quit()

func walkto(pl: Player) -> void: # walk=x,y,z,x2,y2,z2 — дойдёт ли тело игрока от точки до точки (капсула, шаг 0,1 м, ступеньки до 0,4)
	var a: PackedStringArray = String(G.args.walk).split(","); var p := Vector3(float(a[0]), float(a[1]), float(a[2])); var g := Vector3(float(a[3]), float(a[4]), float(a[5])); for i in 20: await get_tree().physics_frame
	var map: RID = G.level.nav_map; var path := NavigationServer3D.map_get_path(map, p, g, true); print("WALK путь ", path.size(), " точек, конец ", path[-1].snapped(Vector3.ONE * 0.1) if path.size() else Vector3.ZERO)
	var cs := CapsuleShape3D.new(); cs.radius = 0.36; cs.height = 1.75; var q := PhysicsShapeQueryParameters3D.new(); q.shape = cs; q.collision_mask = 1 | 16; var sp := pl.get_world_3d().direct_space_state
	for i in path.size() - 1:
		var n := int(path[i].distance_to(path[i + 1]) / 0.1) + 1
		for k in n:
			var c: Vector3 = path[i].lerp(path[i + 1], float(k) / n); q.transform = Transform3D(Basis.IDENTITY, c + Vector3.UP * 1.32); var h := sp.intersect_shape(q, 4)
			if not h.is_empty(): print("WALK упор у ", c.snapped(Vector3.ONE * 0.1), " в ", h[0].collider.get_meta("surf", h[0].collider.name)); return
	print("WALK проходит")
var bm: ShaderMaterial; var bm1: ShaderMaterial
func backs(n: Node) -> void: # проверка стен: лицо серое, изнанка (игра её не рисует) красная
	if bm == null: bm = ShaderMaterial.new(); bm.shader = Shader.new(); bm.shader.code = "shader_type spatial; render_mode unshaded, cull_disabled; void fragment() { vec3 w = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz; ALBEDO = FRONT_FACING ? vec3(0.16 + 0.10 * w.y + 0.06 * w.x) : vec3(1.0, 0.0, 0.0); }"
	if bm1 == null: bm1 = bm.duplicate(); bm1.shader = Shader.new(); bm1.shader.code = bm.shader.code.replace("cull_disabled", "cull_back")
	var only: String = G.args.get("only", "") # only=имя материала: красным только его изнанка — что вылезет, если сделать его двусторонним
	if n is MeshInstance3D and n.mesh and not G.player.is_ancestor_of(n):
		for i in n.mesh.get_surface_count():
			var m: Material = n.get_active_material(i); var ok := true
			if m is BaseMaterial3D: ok = m.cull_mode == BaseMaterial3D.CULL_BACK and m.transparency == BaseMaterial3D.TRANSPARENCY_DISABLED
			elif m is ShaderMaterial and m.shader: ok = not (m.shader.code.contains("cull_disabled") or m.shader.code.contains("cull_front") or m.shader.code.contains("blend_"))
			if ok: n.set_surface_override_material(i, bm if only == "" or (m and m.get_meta("mn", "") == only) else bm1); n.material_override = null
	for c in n.get_children(): backs(c)

func bscan(pl: Player, fl: Flip, od: String) -> void: # обход всех мест, где можно ходить: где в кадре больше всего изнанки (bscan=nav_ZG;nav_ZG_b, step=шаг сетки)
	backs(get_tree().root); var st := float(G.args.get("step", "2.5")); var R: Array = []; var done := {}; var n := 0
	for f in String(G.args.bscan).split(";"):
		var nm: NavigationMesh = load("res://level/%s.res" % f); var up := f.ends_with("_b"); var vs := nm.get_vertices()
		if fl and up != Flip.on: fl.turn(true)
		var ok := reach(nm, up)
		for i in nm.get_polygon_count():
			if not ok.has(i): continue
			var P: Array = []; for k in nm.get_polygon(i): P.append(Vector3(vs[k].x, 2.0 * Flip.N - vs[k].y, -vs[k].z) if up else vs[k])
			var c := Vector3.ZERO; for v in P: c += v / P.size()
			var T: Array = [c]; for v in P: for q in [0.35, 0.7]: T.append(c.lerp(v, q))
			for t: Vector3 in T:
				var key := [f, roundi(t.x / st), roundi(t.y / 1.5), roundi(t.z / st)]
				if done.has(key): continue
				done[key] = 1; var up_v := Vector3.DOWN if up else Vector3.UP; var sq := PhysicsShapeQueryParameters3D.new(); var sp := SphereShape3D.new(); sp.radius = 0.28; sq.shape = sp; sq.transform.origin = t + up_v * 1.5; sq.collision_mask = 1
				if not pl.get_world_3d().direct_space_state.intersect_shape(sq, 1).is_empty(): continue
				await stand(pl, t, up); var R0 := R.size(); var full := 0
				for y in 5:
					var pi_ := 0.0 if y < 4 else 0.9; await look(pl, y * 90.0 if y < 4 else 45.0 * (n % 8), rad_to_deg(pi_)); var a := red(); n += 1
					if a > 0.004: R.append([a, t, y * 90.0 if y < 4 else 45.0 * ((n - 1) % 8), rad_to_deg(pi_), up]); full += int(a > 0.8)
				if full > 2: R.resize(R0) # глаз внутри предмета
	R.sort_custom(func(a, b): return a[0] > b[0]); var K: Array = []; print("BSCAN кадров ", n, ", с изнанкой ", R.size())
	for r in R:
		if K.size() >= int(G.args.get("top", "24")): break
		if K.any(func(k): return k[1].distance_to(r[1]) < 7.0 and absf(angle_difference(deg_to_rad(k[2]), deg_to_rad(r[2]))) < 1.0): continue
		K.append(r)
	var i := 0; var js: Array = []
	for k in K:
		if fl and k[4] != Flip.on: fl.turn(true)
		await stand(pl, k[1], k[4]); await look(pl, k[2], k[3]); get_viewport().get_texture().get_image().save_png("%s/%02d.png" % [od, i]); print("BSCAN %02d %.3f %s yaw %.0f pitch %.0f %s" % [i, k[0], str(k[1]), k[2], k[3], G.level.cur]); js.append({"n": "%02d" % i, "p": [k[1].x, k[1].y, k[1].z], "yaw": k[2], "pitch": k[3], "flip": k[4], "zone": G.level.cur, "force": G.level.force_vis, "f": 8}); i += 1
	var fo := FileAccess.open(od + "/list.json", FileAccess.WRITE); fo.store_string(JSON.stringify(js)); fo.close()
func reach(nm: NavigationMesh, up: bool) -> Dictionary: # участки навигации, где лежит хоть одна вещь, метка или враг: внутрь скал игрок не попадёт
	var vs := nm.get_vertices(); var E := {}; var own: Array = []; var par: Array = []; var root := func(i: int) -> int:
		while par[i] != i: i = par[i]
		return i
	for i in nm.get_polygon_count(): par.append(i)
	for i in nm.get_polygon_count():
		for k in nm.get_polygon(i):
			var q := Vector3i((vs[k] * 20.0).round())
			if E.has(q): par[root.call(i)] = root.call(E[q])
			else: E[q] = i
	var pts: Array = []; for f in DirAccess.get_files_at("res://level"):
		if f.ends_with(".json") and G.level.zones.has(f.get_basename()):
			for e in JSON.parse_string(FileAccess.get_file_as_string("res://level/" + f)).get("ents", []):
				if e.t in ["mark", "pickup", "spawn", "enemy", "crate"] and bool(e.get("up", 0)) == up: pts.append(Vector3(e.p[0], 2.0 * Flip.N - e.p[1], -e.p[2]) if up else Vector3(e.p[0], e.p[1], e.p[2]))
	var good := {}; var out := {}
	for i in par.size():
		var P := PackedVector2Array(); var y := 0.0; for k in nm.get_polygon(i): P.append(Vector2(vs[k].x, vs[k].z)); y += vs[k].y / nm.get_polygon(i).size()
		for q in pts:
			if absf(q.y - y) < 1.6 and Geometry2D.is_point_in_polygon(Vector2(q.x, q.z), P): good[root.call(i)] = 1; break
	for i in par.size(): if good.has(root.call(i)): out[i] = 1
	print("BSCAN участков ", out.size(), " из ", par.size(), ", вещей ", pts.size()); return out
func stand(pl: Player, t: Vector3, _up: bool) -> void:
	pl.global_position = t; G.level.force_vis = []; G.level.cur = ""; G.level.update_vis(t, true)
	var a: String = G.args.get("act", ""); var L: Array = [] # те же правила, что Town.vis() и Keeper.vis(): сама глава в режиме снимков не запущена
	if a == "ZT": L = ["ZT", "ZO", "ZU", "ZV"]
	elif a == "ZG":
		var v := -Flip.W(t).z; if v < Keeper.V_MID[0]: L.append("ZG")
		if v > Keeper.V_MID[1]: L.append("ZI")
		if v > Keeper.V_MID[2]: L.append("ZH")
	L.erase(G.args.get("hide", ""))
	if L.size(): G.level.force_vis = L; G.level.update_vis(t, true)
func look(pl: Player, y: float, p: float) -> void:
	pl.yaw = deg_to_rad(y); pl.rotation.y = pl.yaw; pl.pitch = deg_to_rad(p); pl.reset_physics_interpolation(); await get_tree().process_frame; await RenderingServer.frame_post_draw
func red() -> float:
	var im := get_viewport().get_texture().get_image(); im.resize(96, 54, Image.INTERPOLATE_NEAREST); var c := 0
	for y in 54: for x in 96:
		var q := im.get_pixel(x, y); if q.r > 0.72 and q.r - q.g > 0.28 and q.r - q.b > 0.28: c += 1
	return c / 5184.0

func seq(pl: Player, s: Dictionary, od: String) -> void: # раскадровка движения: act + моменты времени at, шаг 1/60 вручную
	pl.set_process(false); var t := 0.0; var i := 0; G.main.hud.visible = false
	match s.seq:
		"swing": pl.swing = 1.0; pl.swing_s = s.get("ss", 1.0)
		"reload": pl.ammo.pistol = 60; pl.ammo.shotgun = 30; pl.mag[pl.cur] = s.get("mag", 0); pl.reloading = Player.W[pl.cur].rel
		"pump": pl.pump = 0.35
		"fire": pl.arms.fire(pl.cur); pl.recoil(0.018, 0.06, 0.22)
		"throw": pl.arms.throw(pl.cur if pl.cur in ["grenade", "mine"] else "")
		"press": pl.arms.gesture("press", 0.55)
		"switch": pl.have[s.to] = true; pl.select(s.to)
		"suitup", "wake": await live(pl, s, od); pl.set_process(true); G.main.hud.visible = true; return
	for at in s.at:
		while t < at: pl._process(1.0 / 60.0); t += 1.0 / 60.0
		await get_tree().process_frame; await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_jpg("%s/%s_%d.jpg" % [od, s.n, i], 0.9); i += 1
	pl.reloading = 0; pl.pump = 0; pl.swing = 0; pl.arms.thr = 0; pl.arms.ges = ""; G.main.hud.visible = true; pl.set_process(true)

func live(pl: Player, s: Dictionary, od: String) -> void: # сцены в реальном времени: кадр в каждый момент at
	G.main.hud.visible = true; G.main.mode = "play"; pl.set_suit(false); G.main.stand.gone = false; pl.set_process(true); var t := 0.0; var i := 0
	if s.seq == "suitup": G.main.suit_up(G.main.stand)
	else: G.in_cut = true; G.main.hud.on = false; G.main.cut.wake(G.level.start.origin)
	while i < s.at.size():
		await get_tree().process_frame; t += minf(get_process_delta_time(), 0.05)
		if t >= s.at[i]: await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_jpg("%s/%s_%d.jpg" % [od, s.n, i], 0.9); i += 1
	G.main.mode = "snap"
