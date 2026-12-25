extends Node3D
# Собирает уровень из зон Blender: материалы, свет, коллизии, сущности.
const ZN := ["Z0", "Z1", "Z2", "Z3", "Z4", "Z5", "Z6", "Z7", "Z8", "ZX"]
const LINK := {"d0": ["Z0", "Z1"], "d1": ["Z1", "Z2"], "d2": ["Z2", "Z3"], "d3": ["Z3", "Z4"], "d4": ["Z4", "Z5"], "d5": ["Z5", "Z6"], "d6": ["Z6", "Z7"], "d7": ["Z7", "Z8"]}
var zones := {}
var cur := "Z0"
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
	var z := {"name": n, "j": J, "c": v3(J.pano.c), "mn": Vector3(J.pano.mn[0], J.pano.mn[1], J.pano.mx[2]), "mx": Vector3(J.pano.mx[0], J.pano.mx[1], J.pano.mn[2])}
	z.pano = Mats.tex("res://level/%s_pano.exr" % n); z.lm = Mats.tex("res://level/%s_lm.exr" % n); z.mats = []
	if z.pano == null: z.pano = Mats.tex("res://tex/noise.png")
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
			var b := StaticBody3D.new(); b.collision_layer = 1; b.collision_mask = 0; b.set_meta("surf", c.surf); b.add_to_group("navsrc"); root.add_child(b); bodies[c.surf] = b
		var cs := CollisionShape3D.new(); var sh := BoxShape3D.new(); sh.size = v3(c.s).max(Vector3.ONE * 0.04); cs.shape = sh; cs.transform = Transform3D(Basis(Quaternion(c.q[0], c.q[1], c.q[2], c.q[3])), v3(c.c)); bodies[c.surf].add_child(cs)
	if J.has("cave"):
		var f := PackedVector3Array(); var a: Array = J.cave
		for i in range(0, a.size(), 3): f.append(Vector3(a[i], a[i + 1], a[i + 2]))
		var sh := ConcavePolygonShape3D.new(); sh.set_faces(f); sh.backface_collision = true; var cs := CollisionShape3D.new(); cs.shape = sh; var b := StaticBody3D.new(); b.set_meta("surf", "snow"); b.add_child(cs); root.add_child(b)
	# источники для динамики
	for l in J.lights:
		var o := OmniLight3D.new(); o.position = v3(l.p); o.light_color = Color(l.c[0], l.c[1], l.c[2]); o.omni_range = l.rng; o.light_specular = 0.6; o.omni_attenuation = 1.3
		if l.blink > 0:
			o.light_energy = l.w * 0.03; o.light_cull_mask = 3; blinks.append({"l": o, "e": o.light_energy, "k": l.blink, "t": randf() * 5.0, "on": true, "z": n})
		elif l.dyn: o.light_energy = clampf(l.w * 0.014, 0.15, 5.0); o.light_cull_mask = 2
		else: o.free(); continue
		root.add_child(o); lights.append(o)
	for e in J.ents: ents.append(e)
func v3(a) -> Vector3: return Vector3(a[0], a[1], a[2])
func setup_ents() -> void:
	for e in ents:
		var p := v3(e.p); var par: Node3D = zones[e.zone].root
		match e.t:
			"start": start = Transform3D(Basis(Vector3.UP, 0.0), p); checkpoint = p
			"spawn":
				if not spawns.has(e.trig): spawns[e.trig] = []
				spawns[e.trig].append(e)
			"trigger", "msg", "kill": add_child(Ent.trigger(e, p))
			"door": var d := Ent.Door.new(); d.setup(e); add_child(d); doors[e.id] = d
			"pickup": var k := Ent.Pickup.new(); k.setup(e.kind, p, e.get("respawn", 0)); add_child(k)
			"button": var b := Ent.Button3D.new(); b.setup(e); add_child(b)
			"barrel": var b := Ent.Barrel.new(); b.position = p; b.rotation.y = randf() * 6.0; add_child(b)
			"glass": var g := Ent.Glass.new(); g.setup(e, zones[e.zone]); add_child(g)
			"barricade": var b := Ent.Barricade.new(); b.setup(e); add_child(b)
			"corpse": Ent.corpse(par, e, p)
			"steam": Ent.steam(par, p, v3(e.dir))
			"sparks": var s := Ent.Sparks.new(); s.position = p; par.add_child(s)
			"charger": var c := Ent.Charger.new(); c.position = p; add_child(c)
			"fan": var f := Ent.Fan.new(); f.setup(p, e.r, zones[e.zone]); par.add_child(f)
			"portal": G.main.portal_at(p, e.r, par)
			"tankbody": Ent.tankbody(par, p, int(e.k))
			"boss": G.flags["boss_pos"] = p
			"coil": G.flags[e.id + "_pos"] = p
func trigger(id: String) -> void:
	if spawns.has(id):
		for e in spawns[id]: spawn(e)
		spawns.erase(id)
	G.fire(id)
func spawn(e: Dictionary) -> Node3D:
	var en := Enemy.make(e.kind); en.position = v3(e.p) + Vector3(0, 0.05, 0); en.rotation.y = deg_to_rad(e.get("rot", 0.0)); en.set_meta("trig", e.get("trig", "")); en.set_meta("home", v3(e.p) + Vector3(0, 0.05, 0)); add_child(en); en.alert = true
	if e.has("jump"): en.call_deferred("leap_now")
	return en
func spawn_at(kind: String, p: Vector3) -> Node3D: return spawn({"kind": kind, "p": [p.x, p.y, p.z]})
func alive(kind := "") -> int:
	var n := 0
	for e in get_tree().get_nodes_in_group("enemy"):
		if not e.dead and (kind == "" or e.kind == kind): n += 1
	return n
func pending(kind: String) -> int:
	var n := 0
	for t in spawns:
		for e in spawns[t]:
			if e.kind == kind: n += 1
	return n
func zone_of(p: Vector3) -> String:
	var best := cur; var bd := 1e9
	for n in zones:
		if n == "ZX" and p.x < 200: continue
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
func retint(n: Node) -> void:
	if n.has_meta("mats"):
		for m in n.get_meta("mats"): Mats.zone_params(m, zcur())
func _process(dt: float) -> void:
	for b in blinks:
		b.t -= dt
		if b.t <= 0:
			b.on = not b.on
			if b.k == 1: b.t = randf_range(0.03, 0.12) if randf() < 0.75 else randf_range(0.6, 3.0)
			else: b.t = randf_range(0.04, 0.3) if not b.on else randf_range(0.05, 0.7)
			b.l.light_energy = b.e * (1.0 if b.on else 0.08)
