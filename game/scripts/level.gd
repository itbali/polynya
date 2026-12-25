extends Node3D
# Собирает уровень из зон Blender: материалы, свет, коллизии, сущности.
const ZN := ["Z0", "Z1", "Z2", "Z3", "Z4", "Z5", "Z6", "Z7", "Z8", "Z9", "ZS", "ZX", "ZA", "ZB", "ZC", "ZD", "ZE", "ZT", "ZU", "ZV", "ZO", "ZG", "ZI", "ZH"]
const ACTS := ["Z9", "ZS", "ZA", "ZT", "ZG"] # главы после портала: грузятся к своему началу
const GROUP := {"Z9": ["Z9"], "ZS": ["ZS"], "ZA": ["ZA", "ZB", "ZC", "ZD", "ZE"], "ZT": ["ZT", "ZU", "ZV", "ZO"], "ZG": ["ZG", "ZI", "ZH"]} # зоны каждой главы
static func grp(n: String) -> String: # какой главе принадлежит зона; "" — станция
	for k in GROUP: if n in GROUP[k]: return k
	return "ZX" if n == "ZX" else ""
static func band(x: float) -> String: # главы разнесены по оси X
	return "Z9" if x < -200.0 else ("" if x < 200.0 else ("ZX" if x < 600.0 else ("ZS" if x < 1000.0 else ("ZA" if x < 1450.0 else ("ZT" if x < 1950.0 else "ZG")))))
const LINK := {"d0": ["Z0", "Z1"], "d1": ["Z1", "Z2"], "d2": ["Z2", "Z3"], "d3": ["Z3", "Z4"], "d4": ["Z4", "Z5"], "d5": ["Z5", "Z6"], "d6": ["Z6", "Z7"], "d7": ["Z7", "Z8"], "da": ["ZA", "ZB"], "db": ["ZB", "ZC"], "dd": ["ZD", "ZE"]}
var zones := {}
var cur := "Z0":
	set(v): cur = v; G.set_grav(0.42 if v == "Z9" else 1.0)
var marks := {}
var doors := {}
var spawns := {}
var ents := []
var lights := []
var blinks := []
var force_vis := []
var start := Transform3D()
var checkpoint := Vector3(0, 0.1, 0)
var check_rot := 0.0
var progress := 0.0
var nav_map: RID
func zcur() -> Dictionary: return zones[cur]
func load_zone(n: String) -> void:
	var J: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://level/%s.json" % n))
	var z := {"name": n, "j": J, "c": v3(J.pano.c), "mn": Vector3(J.pano.mn[0], J.pano.mn[1], J.pano.mx[2]), "mx": Vector3(J.pano.mx[0], J.pano.mx[1], J.pano.mn[2]), "rooms": J.get("rooms", []).map(func(r): return AABB(v3(r), Vector3(r[3] - r[0], r[4] - r[1], r[5] - r[2])))}
	z.pano = Mats.tex("res://level/%s_pano.exr" % n); z.lm = Mats.tex("res://level/%s_lm.exr" % n); z.mats = []
	if z.pano == null: z.pano = Mats.tex("res://tex/noise.png")
	z.dark = J.get("dark", []); var d0 := PackedVector4Array(); var d1 := PackedVector4Array(); var d2 := PackedVector4Array()
	for d in z.dark: # жёсткие края сдвигаем на 10 см внутрь стен: иначе в углах остаются светлые полоски
		var ex: Array = d.s.map(func(q): return 0.1 if q <= 0.11 else 0.0); var ux: float = (ex[1] - ex[0]) / 2.0; var uz: float = (ex[3] - ex[2]) / 2.0; var sn := sqrt(maxf(0.0, 1.0 - d.cy * d.cy))
		d.h = [d.h[0] + (ex[0] + ex[1]) / 2.0, d.h[1] + 0.05, d.h[2] + (ex[2] + ex[3]) / 2.0]; d.c = [d.c[0] + ux * d.cy + uz * sn, d.c[1], d.c[2] - ux * sn + uz * d.cy]
	for d in z.dark: d0.append(Vector4(d.c[0], d.c[1], d.c[2], d.k)); d1.append(Vector4(d.h[0], d.h[1], d.h[2], d.cy)); d2.append(Vector4(d.s[0], d.s[1], d.s[2], d.s[3]))
	z.dk0 = d0; z.dk1 = d1; z.dk2 = d2
	var root := Node3D.new(); root.name = n; add_child(root); z.root = root; zones[n] = z
	var sc: Node3D = load("res://level/%s.glb" % n).instantiate(); root.add_child(sc)
	for mi in sc.find_children("*", "MeshInstance3D", true, false):
		var me: Mesh = mi.mesh; var nm: String = mi.name; mi.layers = 1; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if nm.ends_with("_lm") else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for i in me.get_surface_count():
			var mn := me.surface_get_material(i).resource_name if me.surface_get_material(i) else ""
			var m: Material
			if nm.ends_with("_dc"): m = Mats.decal_mat(mn.trim_prefix("D_"), z)
			elif nm.ends_with("_gl"): m = Mats.glass_mat(mn, z)
			else: m = Mats.static_mat(mn, z, nm.ends_with("_lm") and z.lm != null)
			mi.set_surface_override_material(i, m); z.mats.append(m)
	# коллизии по типам поверхности
	var bodies := {}
	for c in J.cols:
		if not bodies.has(c.surf):
			var b := StaticBody3D.new(); b.collision_layer = 16 if c.surf == "clip" else 1; b.collision_mask = 0; b.set_meta("surf", c.surf); b.add_to_group("navsrc" if grp(n) == "" else "nav_" + grp(n)); root.add_child(b); bodies[c.surf] = b
		var cs := CollisionShape3D.new(); var sh := BoxShape3D.new(); sh.size = v3(c.s).max(Vector3.ONE * 0.04); cs.shape = sh; cs.transform = Transform3D(Basis(Quaternion(c.q[0], c.q[1], c.q[2], c.q[3])), v3(c.c)); bodies[c.surf].add_child(cs)
	if J.has("cave"):
		var f := PackedVector3Array(); var a: Array = J.cave
		for i in range(0, a.size(), 3): f.append(Vector3(a[i], a[i + 1], a[i + 2]))
		var sh := ConcavePolygonShape3D.new(); sh.set_faces(f); sh.backface_collision = true; var cs := CollisionShape3D.new(); cs.shape = sh; var b := StaticBody3D.new(); b.set_meta("surf", "snow"); b.add_child(cs); root.add_child(b)
	for t in J.get("tri", []): # точные коллизии рельефа: треугольники подряд, float32
		var fa := FileAccess.get_file_as_bytes("res://level/" + t.f).to_vector3_array(); if G.args.has("bakenav"): fa.reverse() # запекание путей ждёт обратный обход граней
		var sh := ConcavePolygonShape3D.new(); sh.set_faces(fa); sh.backface_collision = true; var cs := CollisionShape3D.new(); cs.shape = sh; var b := StaticBody3D.new(); b.collision_layer = 1; b.collision_mask = 0; b.set_meta("surf", t.surf); b.add_child(cs); root.add_child(b); if t.nav: b.add_to_group("nav_" + grp(n))
	# источники для динамики
	for l in J.lights:
		var o := OmniLight3D.new(); o.position = v3(l.p); o.light_color = Color(l.c[0], l.c[1], l.c[2]); o.omni_range = l.rng; o.light_specular = 0.6; o.omni_attenuation = 1.3
		if l.blink > 0:
			o.light_energy = l.w * 0.022; o.light_cull_mask = 11; o.light_specular = 0.613; blinks.append({"l": o, "e": o.light_energy, "k": l.blink, "t": randf() * 5.0, "on": true, "z": n})
		elif l.dyn: o.light_energy = clampf(l.w * (0.0045 if l.get("kind", "") == "spot" else 0.014), 0.15, 5.0); o.light_cull_mask = 10
		else: o.free(); continue
		if dark_in(z, o.position) > 0.5: o.light_cull_mask = (o.light_cull_mask & ~10) | 20 # лампа в тёмном месте светит только тем, кто там же
		root.add_child(o); lights.append(o)
	for e in J.ents: ents.append(e)
	halos(z, J)
func halos(z: Dictionary, J: Dictionary) -> void:
	var L: Array = J.lights.filter(func(l): return l.w < 5000 and l.blink == 0 and l.get("a", 0.0) < 2.0)
	if L.size():
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; var q := QuadMesh.new(); q.size = Vector2.ONE * 2.0; mm.mesh = q; mm.instance_count = L.size()
		for i in L.size():
			var l: Dictionary = L[i]; var s: float = clampf(0.7 + sqrt(l.w * (0.25 if l.get("kind", "") == "spot" else 1.0)) * 0.16, 0.8, 4.0); mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * s), v3(l.p))); var k: float = 0.045 * clampf(l.w / 80.0, 0.5, 1.6); mm.set_instance_color(i, Color(l.c[0] * k, l.c[1] * k, l.c[2] * k))
		var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; var m := ShaderMaterial.new(); m.shader = load("res://shaders/halo.gdshader"); m.render_priority = 3; mi.material_override = m; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.custom_aabb = AABB(z.mn - Vector3.ONE * 5, z.mx - z.mn + Vector3.ONE * 10).abs(); z.root.add_child(mi); z.halo = mi
	for l in J.lights:
		if l.get("kind", "") == "spot" and l.has("d") and l.w < 5000:
			var H := minf(l.rng * 0.75, 5.0); var R: float = tan(deg_to_rad(l.angle * 0.5)) * H * 0.8; var cy := CylinderMesh.new(); cy.top_radius = 0.10; cy.bottom_radius = R; cy.height = H; cy.cap_top = false; cy.cap_bottom = false; cy.radial_segments = 28; cy.rings = 1; var c := MeshInstance3D.new(); c.mesh = cy; var m := ShaderMaterial.new(); m.shader = load("res://shaders/cone.gdshader"); m.set_shader_parameter("noise_tex", Mats.noise); var k: float = 0.035 * clampf(l.w / 120.0, 0.5, 1.5); m.set_shader_parameter("col", Vector3(l.c[0], l.c[1], l.c[2]) * k); m.render_priority = 2; c.material_override = m; c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; var d := v3(l.d).normalized(); z.root.add_child(c); c.position = v3(l.p) + d * H * 0.5; c.quaternion = Quaternion(Vector3.DOWN, d) if d.distance_to(Vector3.UP) > 0.01 else Quaternion(Vector3.RIGHT, PI)
	if z.name == "Z9":
		Abyss.scenery(z); Abyss.levi = Abyss.Levi.new(); z.root.add_child(Abyss.levi)
	if z.name == "ZS": Surface.scenery(z)
	if z.name == "ZE": Ship.scenery(z)
	if z.name == "ZT": Town.scenery(z)
	if z.name == "ZG": Keeper.scenery(z)
	if z.name == "ZX":
		var s := MeshInstance3D.new(); var sm := SphereMesh.new(); sm.radius = 240; sm.height = 480; sm.radial_segments = 48; sm.rings = 24; s.mesh = sm; var m := ShaderMaterial.new(); m.shader = load("res://shaders/sky.gdshader"); m.set_shader_parameter("noise_tex", Mats.noise); s.material_override = m; s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; s.position = Vector3(400, 0, 0); m.set_shader_parameter("line_tex", load("res://tex/skyline.png")); z.root.add_child(s)
		for i in 3:
			var g := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(150, 150); g.mesh = pm; var dm := ShaderMaterial.new(); dm.shader = load("res://shaders/drift.gdshader"); dm.set_shader_parameter("noise_tex", Mats.noise); dm.set_shader_parameter("k", [0.34, 0.24, 0.13][i]); dm.set_shader_parameter("sp", [0.8, 1.15, 1.6][i]); dm.render_priority = 1; g.material_override = dm; g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; g.position = Vector3(400 + i * 7, [0.10, 0.34, 0.8][i], 10); z.root.add_child(g)
func v3(a) -> Vector3: return Vector3(a[0], a[1], a[2])
func setup_ents() -> void:
	for e in ents:
		var p := v3(e.p); var par: Node3D = zones[e.zone].root; var n0 := get_child_count()
		match e.t:
			"start": start = Transform3D(Basis(Vector3.UP, 0.0), p); checkpoint = p
			"spawn":
				if not spawns.has(e.trig): spawns[e.trig] = []
				spawns[e.trig].append(e)
			"den": dens[e.id] = {"p": p, "via": e.get("via", "cave"), "zone": e.zone, "t": 0.0, "id": e.id}
			"burst": var b := Ent.Burst.new(); b.setup(e); add_child(b); bursts.append(b)
			"trigger", "msg", "kill": add_child(Ent.trigger(e, p))
			"door": var d := Ent.Door.new(); d.setup(e); add_child(d); doors[e.id] = d
			"pickup": var k := Ent.Pickup.new(); k.setup(e.kind, p, e.get("respawn", 0)); add_child(k)
			"button": var b := Ent.Button3D.new(); b.setup(e); add_child(b)
			"tape": var b := Ent.Tape.new(); b.setup(e); add_child(b)
			"barrel": var b := Ent.Barrel.new(); b.position = p; b.rotation.y = randf() * 6.0; add_child(b)
			"glass": var g := Ent.Glass.new(); g.setup(e, zones[e.zone]); add_child(g)
			"npc": var n := Npc.new(); n.setup(e); add_child(n)
			"crate": var b := Ent.Crate.new(); b.position = p; b.rotation.y = deg_to_rad(e.rot); b.loot = e.get("loot", ""); add_child(b)
			"barricade": var b := Ent.Barricade.new(); b.setup(e); add_child(b)
			"corpse": Ent.corpse(par, e, p)
			"steam": if not G.args.has("nosteam"): Ent.steam(par, p, v3(e.dir))
			"sparks": var s := Ent.Sparks.new(); s.position = p; par.add_child(s)
			"charger": var c := Ent.Charger.new(); c.position = p; add_child(c)
			"fan": var f := Ent.Fan.new(); f.setup(p, e.r, zones[e.zone]); par.add_child(f)
			"portal": G.main.portal_at(p, e.r, par)
			"gate": Abyss.gate_at(p, e.r, par)
			"vent9": Abyss.vent(p, par)
			"flare": Surface.flare(p, par)
			"lock": var l := Ent.Lock.new(); l.k = int(e.k); l.position = p; par.add_child(l)
			"valve": var vl: Node3D = Town.Valve.new(); vl.setup(e); add_child(vl)
			"mark", "start9": marks[e.get("id", e.t)] = p
			"water": Ship.water(e, p, par)
			"tankbody": Ent.tankbody(par, p, int(e.k))
			"boss": G.flags["boss_pos"] = p
			"coil": G.flags[e.id + "_pos"] = p
		if e.get("up", 0): for i in range(n0, get_child_count()): var c := get_child(i); if c is Node3D: c.basis = Flip.X().basis * c.basis # вещи океанской стороны стоят вверх ногами, пока мир не перевернётся
	for b in bursts:
		if dens.has(b.id): dens[b.id].node = b; dens[b.id].dir = b.out
	bursts.clear(); ents.clear()
func drop_zones(keep: Array, act := "") -> void: # пройденное больше не нужно: освобождаем память
	for c in get_children():
		if c is Node3D and not (String(c.name) in keep) and band(c.global_position.x) != act and not (band(c.global_position.x) == "ZX" and "ZX" in keep): c.queue_free()
	blinks = blinks.filter(func(b): return b.z in keep); lights = lights.filter(func(l): return is_instance_valid(l) and not l.is_queued_for_deletion() and band(l.global_position.x) == act)
	for n in zones.keys(): if not n in keep: zones[n].root.queue_free(); zones.erase(n)
	doors.clear(); spawns.clear(); queue.clear(); dens.clear(); force_vis = []
var bursts: Array = []
func behind(id: String) -> void: # дверь ещё закрыта: всё, что ждёт за ней, встаёт на места
	if id == "" or G.flags.has(id): return
	var L: Array = spawns.get(id, []); spawns.erase(id); G.fire(id)
	for e in L: spawn(e); await get_tree().process_frame
func trigger(id: String) -> void:
	if spawns.has(id):
		for e in spawns[id]: ask(e)
		spawns.erase(id)
	G.fire(id)
# ---- появление врагов: только оттуда, где игрок не видит. Логово: пещера, отсек, комната; двери, люки и вода сверху видны, но выход из них понятен
var dens := {}; var queue: Array = []; var fly: Array = []; var q_t := 0.0; var pops := 0; var out_t := -9.0
func seen(p: Vector3, h := 1.0) -> bool:
	var c: Camera3D = G.cam; if c == null or G.in_cut: return false
	var o := c.global_position; var v := p + Vector3.UP * h * 0.5 - o; var d := v.length(); if d < 3.0: return true
	var ct := v.dot(-c.global_basis.z) / d; if d > 90.0 or ct < 0.52 and d > 17.0: return false # далеко за спиной; вблизи нужна преграда, даже если смотрят в другую сторону
	if d > 9.0 and dark_at(p + Vector3.UP * 0.5) > 0.85 and (G.player.flash.e < 0.05 or ct < 0.80 or d > 26.0): return false # в полной темноте без луча не видно
	var sd := v.cross(Vector3.UP).normalized() * 0.45; var sp := get_world_3d().direct_space_state
	for q in [Vector3.UP * h * 0.25, Vector3.UP * h * 0.95, Vector3.UP * h * 0.6 + sd, Vector3.UP * h * 0.6 - sd]:
		if sp.intersect_ray(PhysicsRayQueryParameters3D.create(o, p + q, 1)).is_empty(): return true
	return false
func ask(e: Dictionary, cb := Callable()) -> void: queue.append({"e": e, "t": 0.0, "cb": cb})
func forget() -> void: queue.clear()
func pick(e: Dictionary, wait := 0.0) -> Dictionary: # откуда выпустить: своё логово, а если оно на виду — другое поблизости
	var h: float = Enemy.D[e.kind].h; var P: Vector3 = G.player.global_position; var L: Array = []
	P = Flip.W(P)
	if e.get("via", "") == "sky": return {"p": v3(e.p), "via": "sky", "t": 0.0}
	for id in e.get("dens", []): if dens.has(id): L.append(dens[id])
	if L.is_empty():
		var p := v3(e.p); L.append({"p": p, "via": "", "t": 0.0}); var near: Array = dens.values().filter(func(q): return q.zone == e.get("zone", "") and q.p.distance_to(p) < 34.0 and not q.via in ["sky"]); near.sort_custom(func(a, b): return a.p.distance_to(p) < b.p.distance_to(p)); L.append_array(near)
	var now := Time.get_ticks_msec() * 0.001
	for q in L:
		if now - q.t < 0.7 or P.distance_to(q.p) < (4.5 if wait > 5.0 or q.via in ["vent", "drop"] or q.has("node") else (12.0 if q.get("zone", "") in ["Z9", "ZS"] else 6.0)): continue # совсем рядом — только из люка или двери, их слышно заранее
		if q.via in ["vent", "drop"] or q.has("node") and is_instance_valid(q.node) and not q.node.done: return q # короб и дыра в потолке: видно, откуда выскочил
		if not seen(Flip.W(q.p), h): return q
	return {}
func feed_queue(dt: float) -> void:
	q_t -= dt
	for i in queue.size(): queue[i].t += dt
	if q_t > 0 or queue.is_empty() or G.in_cut: return
	q_t = 0.12
	for i in queue.size():
		var it: Dictionary = queue[i]; if Flip.live and (dens[it.e.dens[0]].p if it.e.has("dens") else v3(it.e.p)).y > Flip.N != Flip.on: continue # другая сторона мира подождёт
		var q := pick(it.e, it.t)
		if q.is_empty():
			if it.t < 14.0: continue
			q = {"p": v3(it.e.p), "via": "", "t": 0.0} # укрытия так и не нашлось
			if seen(Flip.W(q.p)): pops += 1; print("ПОЯВЛЕНИЕ НА ВИДУ ", it.e.kind, " ", it.e.get("trig", ""), " ", q.p)
		queue.remove_at(i); q.t = Time.get_ticks_msec() * 0.001; release(it, q); return
func release(it: Dictionary, q: Dictionary) -> void:
	var e: Dictionary = it.e.duplicate(); var p: Vector3 = q.p; e.p = [p.x, p.y, p.z]
	if q.has("node") and is_instance_valid(q.node): fly.append(e.kind); await q.node.burst(); fly.erase(e.kind)
	if not is_inside_tree(): return
	if G.main.mode != "play": queue.append(it); return
	if q.has("node") or q.via == "vent": out_t = Time.get_ticks_msec() * 0.001
	if G.args.has("spw"): print("ВЫХОД ", e.kind, " ", e.get("trig", "?"), " ", q.get("id", "—"), " ", q.via if q.via != "" else "точка", " ждал %.1f" % it.t, " до игрока %.0f м" % p.distance_to(G.player.global_position), " НА ВИДУ" if q.via in ["", "cave", "door"] and not q.has("node") and seen(p, Enemy.D[e.kind].h) else "")
	var hs := 17.0 if not Flip.live else (Flip.N + 9.0 - p.y if G.main.act is Town else (11.0 if p.y < Flip.N else -11.0))
	if q.via == "sky": e.p = [p.x, p.y + hs, p.z]
	var n := spawn(e); p = Flip.W(p); hs = absf(hs); n.set_meta("via", q.via)
	if q.via == "sky": n.velocity = Vector3(0, -13.0, 0); n.stt = -1.2; Fx.ring(Vector3(p.x, p.y + hs - 1.0, p.z), 3.2, Color(0.45, 0.65, 0.95), 0.8); Fx.parts(Vector3(p.x, p.y + hs, p.z), Vector3.DOWN, {"n": 40, "life": 1.3, "v0": 4.0, "v1": 13.0, "spread": 16.0, "size": 0.09, "stretch": 4.0, "gc": [Color(0.7, 0.85, 1, 0.9), Color(0.6, 0.75, 1, 0)]}); Sfx.at("splash", Vector3(p.x, p.y + 8.0, p.z), 4, 0.1, 90)
	elif n.global_position.distance_to(G.player.global_position) < 40.0: Sfx.at(String(e.kind) + "_idle", n.global_position, 5, 0.12, 60)
	if q.via == "vent":
		n.global_position.y = q.p.y; n.kb = q.dir * 7.0
		if e.kind == "mite": n.leap_now()
	elif q.via == "drop": n.global_position = q.p; Fx.parts(q.p + Vector3.UP * 0.3, Vector3.DOWN, {"n": 26, "life": 1.0, "v0": 0.5, "v1": 3.0, "spread": 40.0, "r": 0.5, "size": 0.35, "smoke": true, "gc": [Color(0.5, 0.48, 0.44, 0.4), Color(0.5, 0.48, 0.44, 0)]}); Sfx.at("hit_concrete", q.p, 4, 0.2, 40)
	if it.cb.is_valid(): it.cb.call(n)
func spawn(e: Dictionary) -> Node3D:
	var en := Enemy.make(e.kind); en.skin = e.get("skin", e.kind); var wp := Flip.W(v3(e.p)) + Vector3(0, 0.05, 0); en.position = wp; en.rotation.y = deg_to_rad(e.get("rot", 0.0)); en.set_meta("trig", e.get("trig", "")); en.set_meta("home", wp); (G.main if Flip.on else self).add_child(en); en.alert = true; if e.has("calm"): en.post(e)
	if e.has("jump"): en.call_deferred("leap_now")
	return en
func spawn_at(kind: String, p: Vector3) -> Node3D: return spawn({"kind": kind, "p": [p.x, p.y, p.z]})
func noise(p: Vector3, r: float, loud := true) -> void: # шум слышат часовые
	for e in get_tree().get_nodes_in_group("enemy"): if e.calm and not e.alert and not e.dead and e.global_position.distance_to(p) < r: e.hear(p, loud)
func alive(kind := "") -> int:
	var n := 0
	for e in get_tree().get_nodes_in_group("enemy"):
		if not e.dead and (kind == "" or e.kind == kind) and e.process_mode != PROCESS_MODE_DISABLED: n += 1
	return n
func pending(kind: String) -> int:
	var n := 0
	for t in spawns:
		for e in spawns[t]:
			if e.kind == kind: n += 1
	for it in queue: if it.e.kind == kind: n += 1
	return n + fly.count(kind)
func zone_of(p: Vector3) -> String:
	var best := cur; var bd := 1e9; var bd0 := band(p.x); p = Flip.W(p)
	for n in zones: # боковые комнаты вынесены за границы зала
		for r in zones[n].rooms: if r.has_point(p): return n
	for n in zones:
		if grp(n) != bd0: continue
		var z: Dictionary = zones[n]; var c := p.clamp(z.mn, z.mx); var d := c.distance_to(p)
		if n == cur: d -= 0.6
		if d < bd: bd = d; best = n
	return best
func update_vis(p: Vector3, force := false) -> void:
	var z := zone_of(p)
	if z != cur or force:
		cur = z
		for m in get_tree().get_nodes_in_group("dynmat"): retint(m)
	var vis := {cur: true}
	for n in force_vis: vis[n] = true
	for d in LINK:
		if doors.has(d) and doors[d].open_amt > 0.01 and cur in LINK[d]:
			for n in LINK[d]:
				vis[n] = true
			for d2 in LINK:
				if doors.has(d2) and doors[d2].open_amt > 0.01 and d2 != d and (LINK[d][0] in LINK[d2] or LINK[d][1] in LINK[d2]):
					for n in LINK[d2]: vis[n] = true
	for n in zones: zones[n].root.visible = vis.has(n)
func dark_in(z: Dictionary, w: Vector3) -> float: # та же темнота, что в шейдере
	var k := 0.0
	for i in z.dark.size():
		var a: Vector4 = z.dk0[i]; var b: Vector4 = z.dk1[i]; var s: Vector4 = z.dk2[i]; var d := w - Vector3(a.x, a.y, a.z); if absf(d.y) > b.y: continue
		var sy := sqrt(maxf(0.0, 1.0 - b.w * b.w)); var q := Vector2(d.x * b.w - d.z * sy, d.x * sy + d.z * b.w)
		k = maxf(k, a.w * smoothstep(0, s.x, b.x + q.x) * smoothstep(0, s.y, b.x - q.x) * smoothstep(0, s.z, b.z + q.y) * smoothstep(0, s.w, b.z - q.y))
	return k
func dark_at(w: Vector3) -> float:
	var k := 0.0; w = Flip.W(w)
	for n in zones:
		if zones[n].dark.size(): k = maxf(k, dark_in(zones[n], w))
	return k
func glow_at(w: Vector3) -> float: # освещённость точки лампами зоны, 0…1: по ней часовые замечают игрока
	var k := 0.0; var sp := get_world_3d().direct_space_state; var z: Dictionary = zones[zone_of(w)]
	for l in z.j.lights:
		var p := v3(l.p); var d := p.distance_to(w); if d > 14.0 or l.w <= 0: continue
		var e: float = l.w / (d * d + 0.6) * (0.012 if l.get("kind", "") == "spot" else 0.05)
		if l.get("kind", "") == "spot" and l.has("d") and (w - p).normalized().dot(v3(l.d)) < cos(deg_to_rad(l.angle * 0.5)): continue
		if e < 0.03 or not sp.intersect_ray(PhysicsRayQueryParameters3D.create(p.move_toward(w, 0.4), w, 1)).is_empty(): continue
		k += e
	return clampf(k, 0.0, 1.0)
# слои: 1 — архитектура, 2 — живое и подвижное на свету, 4 — оно же в темноте, 8 и 16 — оружие в руках (на свету, в темноте): фонарик бьёт мимо него
static func relayer(n: Node, dark: bool) -> void: # лампы без теней не должны доставать сквозь стены до тех, кто в темноте
	for mi in n.find_children("*", "VisualInstance3D", true, false): if mi is GeometryInstance3D: if mi.layers in [2, 4]: mi.layers = 4 if dark else 2
func lm_fog(z: String, k: float) -> void: # сгустить дымку зоны
	for m in zones[z].mats: if m is ShaderMaterial: m.set_shader_parameter("fog_d", Mats.FOG[z] * k)
func retint(n: Node) -> void:
	if n.has_meta("mats"):
		for m in n.get_meta("mats"): Mats.zone_params(m, zcur())
func _process(dt: float) -> void:
	if G.main and G.main.mode == "play" and not queue.is_empty(): feed_queue(dt)
	for b in blinks:
		b.t -= dt
		if b.t <= 0:
			b.on = not b.on
			if b.k == 1: b.t = randf_range(0.03, 0.12) if randf() < 0.75 else randf_range(0.6, 3.0)
			else: b.t = randf_range(0.04, 0.3) if not b.on else randf_range(0.05, 0.7)
			b.l.light_energy = b.e * (1.0 if b.on else 0.08)
