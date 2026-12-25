class_name Rig
# Внешний вид существ. Есть en_<вид>.glb → скелетная модель с анимациями, иначе — сборка из примитивов с процедурной анимацией.
class R extends Node3D:
	var kind := ""; var mats: Array = []; var ap: AnimationPlayer; var parts := {}; var cur := ""; var hitv := 0.0; var spd := 0.0; var t := 0.0; var act := ""; var act_t := 0.0; var dead_t := -1.0; var skel: Skeleton3D
	func play(a: String, sp := 1.0, restart := false) -> void:
		act = a
		if restart: act_t = 0.0
		if ap:
			if ap.has_animation(a):
				if restart: ap.stop(); 
				if cur != a or restart: ap.play(a, 0.15, sp); cur = a
				ap.speed_scale = 1.0
	func hit() -> void: hitv = 1.0
	func set_all(k: String, v) -> void:
		for m in mats: m.set_shader_parameter(k, v)
	func _process(dt: float) -> void:
		t += dt; act_t += dt
		if hitv > 0: hitv = maxf(0, hitv - dt * 7.0); set_all("hit", hitv * 0.5)
		if ap == null: anim(dt)
	func anim(dt: float) -> void:
		var w: float = clampf(spd, 0, 8); var ph := t * (4.0 + w * 1.6); var am := clampf(w / 3.0, 0, 1)
		var at := sin(clampf(act_t / 0.6, 0, 1) * PI) if act == "attack" else 0.0
		if dead_t >= 0:
			dead_t += dt; var k := smoothstep(0, 1, dead_t * 2.2); rotation.z = k * 1.45; position.y = -k * 0.05 + k * (0.25 if kind in ["carrier", "soldier", "sci", "guard"] else 0.3); return
		for i in 8:
			if parts.has("l%d" % i): var l: Node3D = parts["l%d" % i]; var s := 1.0 if i % 2 == 0 else -1.0; l.rotation.x = l.get_meta("rx") + sin(ph + i * PI * (1.0 if i % 2 else 0.0) + (i / 2) * 1.7) * 0.6 * am; l.rotation.z = l.get_meta("rz") + (maxf(0, cos(ph + i * 2.4)) * 0.25 * am) * s
		if parts.has("body"): var b: Node3D = parts.body; b.position.y = b.get_meta("y") + sin(ph * 2.0) * 0.03 * am + sin(t * 2.0) * 0.015; b.rotation.x = b.get_meta("rx") - at * 0.5
		if parts.has("armL"):
			var z := kind == "carrier"; parts.armL.rotation.x = (1.35 if z else 0.0) + sin(ph) * 0.4 * am + at * 0.9; parts.armR.rotation.x = (1.2 if z else 0.0) - sin(ph) * 0.4 * am + at * 0.7
			if kind == "soldier": parts.armL.rotation.x = 1.35; parts.armR.rotation.x = 1.15
		if parts.has("jaw"): parts.jaw.rotation.x = 0.15 + at * 0.7 + sin(t * 3.0) * 0.05
		if parts.has("rot"): parts.rot.rotation.y += dt * 14.0
static func m(c: Color, rough := 0.5, metal := 0.0, pos := Vector3.ZERO, emit := Vector3.ZERO, tex := "", sat := 1.0) -> ShaderMaterial:
	var q := Mats.dyn_mat(tex, c, rough, metal)
	if tex != "": q.set_shader_parameter("tint", Vector3(c.r, c.g, c.b)); q.set_shader_parameter("sat", sat); q.set_shader_parameter("rough_mul", rough)
	q.set_shader_parameter("emit", emit); Mats.zone_params(q, G.level.zones[G.level.zone_of(pos)]); return q
static func sph(par: Node3D, p: Vector3, s: Vector3, mt: Material, rot := Vector3.ZERO) -> MeshInstance3D:
	var mi := MeshInstance3D.new(); var sm := SphereMesh.new(); sm.radius = 0.5; sm.height = 1.0; sm.radial_segments = 20; sm.rings = 12; mi.mesh = sm; mi.scale = s; mi.position = p; mi.rotation = rot; mi.material_override = mt; mi.layers = 2; par.add_child(mi); return mi
static func cap(par: Node3D, a: Vector3, b: Vector3, r0: float, r1: float, mt: Material) -> MeshInstance3D:
	var mi := MeshInstance3D.new(); var c := CylinderMesh.new(); c.bottom_radius = r0; c.top_radius = r1; c.height = a.distance_to(b); c.radial_segments = 12; mi.mesh = c; mi.material_override = mt; mi.layers = 2; par.add_child(mi); mi.position = (a + b) / 2; var d := (b - a).normalized(); var ax := Vector3.UP.cross(d)
	if ax.length() > 0.001: mi.rotate(ax.normalized(), Vector3.UP.angle_to(d))
	elif d.y < 0: mi.rotation.x = PI
	return mi
static func piv(par: Node3D, p: Vector3, rx := 0.0, rz := 0.0) -> Node3D: var n := Node3D.new(); n.position = p; n.rotation = Vector3(rx, 0, rz); n.set_meta("rx", rx); n.set_meta("rz", rz); n.set_meta("y", p.y); par.add_child(n); return n
static func from_glb(kind: String, pos: Vector3) -> R:
	var path := "res://models/en_%s.glb" % kind
	if not ResourceLoader.exists(path): return null
	var r := R.new(); r.kind = kind; var n: Node3D = load(path).instantiate(); r.add_child(n)
	for mi in n.find_children("*", "MeshInstance3D", true, false):
		mi.layers = 2; mi.extra_cull_margin = 2.0
		for i in mi.mesh.get_surface_count():
			var sm: Material = mi.mesh.surface_get_material(i); var mn: String = sm.resource_name if sm else ""; var q := ShaderMaterial.new(); q.shader = Mats.sh.dyn_lit; Mats.zone_params(q, G.level.zones[G.level.zone_of(pos)])
			var base := "res://models/tex/%s" % mn
			if ResourceLoader.exists(base + "_diff.jpg"):
				q.set_shader_parameter("albedo_tex", load(base + "_diff.jpg"))
				if ResourceLoader.exists(base + "_nor.jpg"): q.set_shader_parameter("normal_tex", load(base + "_nor.jpg"))
				if ResourceLoader.exists(base + "_arm.jpg"): q.set_shader_parameter("arm_tex", load(base + "_arm.jpg"))
				else: q.set_shader_parameter("has_arm", false); q.set_shader_parameter("rough_mul", 0.6)
				if ResourceLoader.exists(base + "_emit.jpg"): q.set_shader_parameter("emit_tex", load(base + "_emit.jpg")); q.set_shader_parameter("emit_e", 3.0)
			else: Mats.fill(q, mn)
			mi.set_surface_override_material(i, q); r.mats.append(q)
	var aps := n.find_children("*", "AnimationPlayer", true, false); if aps.size(): r.ap = aps[0]
	var sk := n.find_children("*", "Skeleton3D", true, false); if sk.size(): r.skel = sk[0]
	r.set_meta("mats", r.mats); r.add_to_group("dynmat"); return r
static func creature(kind: String, pos: Vector3) -> R:
	var g := from_glb(kind, pos)
	if g: return g
	var r := R.new(); r.kind = kind; var skin := m(Color(0.75, 0.62, 0.5), 0.55, 0, pos, Vector3.ZERO, "fabric_leather_x"); var ms := []
	skin = m(Color(0.42, 0.33, 0.27), 0.42, 0, pos); var dark := m(Color(0.09, 0.07, 0.08), 0.3, 0, pos); var glow := m(Color(0.1, 0.3, 0.3), 0.3, 0, pos, Vector3(0.2, 2.2, 2.6)); var eye := m(Color(0.3, 0.1, 0.0), 0.2, 0, pos, Vector3(3.5, 1.1, 0.1)); var bone := m(Color(0.62, 0.56, 0.42), 0.5, 0, pos)
	match kind:
		"mite":
			var b := piv(r, Vector3(0, 0.2, 0)); r.parts.body = b; sph(b, Vector3.ZERO, Vector3(0.36, 0.22, 0.44), skin); sph(b, Vector3(0, 0.06, 0.1), Vector3(0.28, 0.2, 0.3), dark); sph(b, Vector3(0, 0.0, -0.2), Vector3(0.16, 0.12, 0.14), bone)
			for i in 6: var s := 1.0 if i % 2 == 0 else -1.0; var l := piv(b, Vector3(0.14 * s, 0, -0.12 + (i / 2) * 0.13), 0, 0.9 * s); r.parts["l%d" % i] = l; cap(l, Vector3.ZERO, Vector3(0.2 * s, 0.12, 0), 0.028, 0.02, skin); cap(l, Vector3(0.2 * s, 0.12, 0), Vector3(0.3 * s, -0.24, 0), 0.02, 0.004, bone)
			for s in [-1, 1]: sph(b, Vector3(0.07 * s, 0.05, -0.22), Vector3.ONE * 0.045, eye)
		"hound":
			skin = m(Color(0.24, 0.27, 0.33), 0.4, 0, pos); var b := piv(r, Vector3(0, 0.72, 0)); r.parts.body = b; sph(b, Vector3(0, 0, -0.2), Vector3(0.46, 0.5, 0.7), skin); sph(b, Vector3(0, -0.02, 0.32), Vector3(0.36, 0.38, 0.6), skin); var h := piv(b, Vector3(0, 0.08, -0.6)); sph(h, Vector3(0, 0, -0.1), Vector3(0.3, 0.26, 0.44), dark); r.parts.jaw = piv(h, Vector3(0, -0.08, 0)); cap(r.parts.jaw, Vector3(0, 0, 0), Vector3(0, -0.04, -0.36), 0.09, 0.03, bone); sph(h, Vector3(0, 0.07, -0.26), Vector3(0.24, 0.05, 0.06), eye)
			for i in 6: sph(b, Vector3(0, 0.24 - absf(i - 2.5) * 0.02, -0.4 + i * 0.17), Vector3(0.07, 0.16, 0.1), glow, Vector3(-0.5, 0, 0))
			for i in 4: var s := 1.0 if i % 2 == 0 else -1.0; var l := piv(b, Vector3(0.19 * s, -0.08, -0.36 if i < 2 else 0.42)); r.parts["l%d" % i] = l; var k := -0.12 if i < 2 else 0.16; cap(l, Vector3.ZERO, Vector3(0, -0.32, k), 0.1, 0.055, skin); cap(l, Vector3(0, -0.32, k), Vector3(0, -0.64, 0), 0.05, 0.03, dark); sph(l, Vector3(0, -0.64, -0.05), Vector3(0.11, 0.06, 0.18), bone)
			cap(b, Vector3(0, 0.05, 0.58), Vector3(0, 0.22, 1.05), 0.08, 0.01, skin)
		"spitter":
			skin = m(Color(0.36, 0.40, 0.18), 0.35, 0, pos); var b := piv(r, Vector3(0, 1.0, 0), 0.12); r.parts.body = b; sph(b, Vector3(0, 0, 0.05), Vector3(0.78, 0.72, 0.9), skin); sph(b, Vector3(0, 0.22, 0.12), Vector3(0.62, 0.6, 0.66), m(Color(0.16, 0.18, 0.08), 0.3, 0, pos)); var h := piv(b, Vector3(0, 0.18, -0.42)); sph(h, Vector3(0, 0, -0.12), Vector3(0.44, 0.36, 0.5), skin); r.parts.jaw = piv(h, Vector3(0, -0.12, 0)); sph(r.parts.jaw, Vector3(0, -0.02, -0.16), Vector3(0.36, 0.14, 0.42), bone); sph(h, Vector3(0, -0.06, -0.3), Vector3(0.24, 0.16, 0.12), m(Color(0.2, 0.5, 0.05), 0.2, 0, pos, Vector3(0.7, 2.4, 0.1)))
			for s in [-1, 1]: sph(h, Vector3(0.15 * s, 0.12, -0.24), Vector3.ONE * 0.075, eye); sph(b, Vector3(0.3 * s, 0.1, 0.25), Vector3(0.24, 0.3, 0.3), m(Color(0.3, 0.55, 0.08), 0.15, 0, pos, Vector3(0.25, 0.8, 0.04)))
			for i in 2: var s := 1.0 if i % 2 == 0 else -1.0; var l := piv(b, Vector3(0.28 * s, -0.2, 0.05)); r.parts["l%d" % i] = l; cap(l, Vector3.ZERO, Vector3(0.05 * s, -0.4, -0.12), 0.17, 0.09, skin); cap(l, Vector3(0.05 * s, -0.4, -0.12), Vector3(0.05 * s, -0.78, 0.05), 0.085, 0.06, skin); sph(l, Vector3(0.05 * s, -0.79, -0.06), Vector3(0.22, 0.08, 0.34), bone)
		"drone":
			skin = m(Color(0.7, 0.68, 0.6), 0.4, 0.2, pos); var b := piv(r, Vector3(0, 0, 0)); r.parts.body = b; sph(b, Vector3.ZERO, Vector3(0.62, 0.3, 0.62), skin); sph(b, Vector3(0, -0.07, 0), Vector3(0.44, 0.3, 0.44), m(Color(0.05, 0.05, 0.06), 0.3, 0.6, pos)); sph(b, Vector3(0, -0.02, -0.26), Vector3(0.17, 0.17, 0.1), m(Color(0.3, 0, 0), 0.1, 0, pos, Vector3(5, 0.3, 0.1))); var ro := piv(b, Vector3(0, 0.2, 0)); r.parts.rot = ro
			for i in 3: var a := Node3D.new(); a.rotation.y = TAU * i / 3; ro.add_child(a); a.add_child(Ent.box_mesh(Vector3(0.09, 0.012, 0.55), dark, Vector3(0, 0, 0.3)))
			for s in [-1, 1]: cap(b, Vector3(0.24 * s, -0.1, 0.1), Vector3(0.24 * s, -0.12, -0.4), 0.035, 0.03, dark)
		_: return human(kind, pos)
	for c in r.find_children("*", "MeshInstance3D", true, false):
		if not c.material_override in ms: ms.append(c.material_override)
	r.mats = ms; r.set_meta("mats", ms); r.add_to_group("dynmat"); return r
static func human(kind: String, pos: Vector3) -> R:
	var g := from_glb(kind, pos)
	if g: return g
	var r := R.new(); r.kind = kind; var col: Dictionary = {"sci": [Color(0.72, 0.72, 0.68), Color(0.12, 0.13, 0.16)], "carrier": [Color(0.6, 0.57, 0.48), Color(0.14, 0.13, 0.13)], "soldier": [Color(0.10, 0.12, 0.10), Color(0.06, 0.065, 0.06)], "guard": [Color(0.10, 0.17, 0.27), Color(0.06, 0.07, 0.09)]}; var cc: Array = col.get(kind, col.sci); var coat := m(cc[0], 0.8, 0, pos); var pants := m(cc[1], 0.8, 0, pos); var skin := m(Color(0.62, 0.42, 0.33) if kind != "carrier" else Color(0.44, 0.38, 0.30), 0.55, 0, pos); var dark := m(Color(0.03, 0.03, 0.035), 0.5, 0, pos)
	var b := piv(r, Vector3(0, 0.95, 0), 0.0 if kind != "carrier" else -0.15); r.parts.body = b
	sph(b, Vector3(0, 0.34, 0), Vector3(0.42, 0.62, 0.27), coat); sph(b, Vector3(0, 0.02, 0), Vector3(0.36, 0.34, 0.25), coat if kind in ["sci", "carrier"] else pants); cap(b, Vector3(0, 0.6, 0), Vector3(0, 0.7, 0), 0.06, 0.055, skin); sph(b, Vector3(0, 0.8, -0.01), Vector3(0.2, 0.26, 0.23), skin)
	for i in 2:
		var s := 1.0 if i == 0 else -1.0; var l := piv(b, Vector3(0.1 * s, -0.06, 0)); r.parts["l%d" % i] = l; cap(l, Vector3.ZERO, Vector3(0, -0.44, 0), 0.09, 0.065, pants); cap(l, Vector3(0, -0.44, 0), Vector3(0, -0.86, 0.02), 0.062, 0.045, pants); sph(l, Vector3(0, -0.89, -0.05), Vector3(0.1, 0.09, 0.27), dark)
		var a := piv(b, Vector3(0.22 * s, 0.54, 0), 0, 0.12 * s); r.parts["armL" if i == 0 else "armR"] = a; sph(a, Vector3.ZERO, Vector3(0.15, 0.15, 0.15), coat); cap(a, Vector3.ZERO, Vector3(0.02 * s, -0.28, 0), 0.06, 0.05, coat); cap(a, Vector3(0.02 * s, -0.28, 0), Vector3(0.0, -0.54, -0.04), 0.048, 0.036, coat); sph(a, Vector3(0, -0.59, -0.05), Vector3(0.075, 0.12, 0.09), skin)
	if kind == "carrier":
		var mt := m(Color(0.42, 0.33, 0.27), 0.35, 0, pos); sph(b, Vector3(0, 0.88, -0.03), Vector3(0.36, 0.26, 0.4), mt); sph(b, Vector3(0, 0.84, -0.2), Vector3(0.14, 0.12, 0.1), m(Color(0.3, 0.1, 0), 0.2, 0, pos, Vector3(2.6, 0.8, 0.1)))
		for i in 4: var s := 1.0 if i % 2 == 0 else -1.0; cap(b, Vector3(0.14 * s, 0.9, -0.05 + 0.1 * (i / 2)), Vector3(0.2 * s, 0.6, -0.12 + 0.18 * (i / 2)), 0.025, 0.006, mt)
		sph(b, Vector3(0.05, 0.35, -0.12), Vector3(0.2, 0.28, 0.08), m(Color(0.25, 0.02, 0.01), 0.25, 0, pos))
	elif kind == "soldier":
		sph(b, Vector3(0, 0.36, 0), Vector3(0.47, 0.5, 0.36), dark); sph(b, Vector3(0, 0.86, 0), Vector3(0.27, 0.25, 0.3), coat); sph(b, Vector3(0, 0.8, -0.11), Vector3(0.18, 0.09, 0.07), m(Color(0.3, 0.05, 0), 0.1, 0, pos, Vector3(2.2, 0.5, 0.05))); var gun := piv(b, Vector3(0.1, 0.36, -0.42)); r.parts.gun = gun; gun.add_child(Ent.box_mesh(Vector3(0.06, 0.1, 0.7), dark)); gun.add_child(Ent.box_mesh(Vector3(0.045, 0.2, 0.07), dark, Vector3(0, -0.12, 0.0)))
	elif kind == "guard": sph(b, Vector3(0, 0.36, 0), Vector3(0.46, 0.48, 0.34), dark); sph(b, Vector3(0, 0.9, 0), Vector3(0.24, 0.14, 0.28), coat)
	var ms := []
	for c in r.find_children("*", "MeshInstance3D", true, false):
		if not c.material_override in ms: ms.append(c.material_override)
	r.mats = ms; r.set_meta("mats", ms); r.add_to_group("dynmat"); return r
static func lay(r: R) -> void:
	if r.ap:
		for a in ["corpse", "death"]:
			if r.ap.has_animation(a): r.ap.play(a); r.ap.seek(r.ap.get_animation(a).length, true); r.ap.pause(); r.set_process(false); return
	r.set_process(false); r.rotation.x = -PI / 2; r.position.y += 0.16
	for k in ["l0", "l1", "armL", "armR"]: if r.parts.has(k): r.parts[k].rotation = Vector3(randf_range(-0.3, 0.3), 0, randf_range(-0.5, 0.5) + (0.5 if k in ["l0", "armL"] else -0.5) * 0.7)
