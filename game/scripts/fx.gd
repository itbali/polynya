extends Node
# Эффекты: искры, кровь, взрывы, трассеры, молнии, следы пуль.
var root: Node3D
var decals: Array = []
var add_mat: StandardMaterial3D
var soft: Texture2D
var smoke_tex: Texture2D
var hole_tex: Texture2D
var chip_tex: Texture2D
var flash_pool: Array = []
var held := {}
func hold(m: BaseMaterial3D) -> BaseMaterial3D: # Godot выбрасывает шейдер, когда исчез последний материал такого вида; держим по одному каждого
	var k := m.transparency | m.blend_mode << 4 | m.shading_mode << 8 | m.billboard_mode << 12 | m.cull_mode << 16 | m.distance_fade_mode << 20 | int(m.vertex_color_use_as_albedo) << 24 | int(m.proximity_fade_enabled) << 25 | int(m.albedo_texture != null) << 26
	if not held.has(k): held[k] = m
	return m
func _ready() -> void:
	soft = _radial(64, func(r, _a): return pow(maxf(0.0, 1.0 - r), 2.2)); smoke_tex = _smoke(); hole_tex = _hole(); chip_tex = _chip()
	add_mat = StandardMaterial3D.new(); add_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; add_mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; add_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; add_mat.vertex_color_use_as_albedo = true; add_mat.albedo_texture = soft; add_mat.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES; add_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
func setup(r: Node3D) -> void:
	root = r; decals.clear(); flash_pool.clear()
	for i in 6: var l := OmniLight3D.new(); l.visible = false; l.omni_range = 8; root.add_child(l); flash_pool.append(l)
func clear_fx() -> void: # убрать следы и осколки (для съёмки)
	for d in decals: if is_instance_valid(d): d.queue_free()
	for b in bits: if is_instance_valid(b): b.queue_free()
	decals.clear(); bits.clear()
func _radial(n: int, f: Callable) -> ImageTexture:
	var im := Image.create(n, n, false, Image.FORMAT_RGBA8)
	for y in n: for x in n: var p := Vector2(x + 0.5, y + 0.5) / n * 2.0 - Vector2.ONE; im.set_pixel(x, y, Color(1, 1, 1, f.call(p.length(), p.angle())))
	im.generate_mipmaps(); return ImageTexture.create_from_image(im)
func _smoke() -> ImageTexture:
	var ns := FastNoiseLite.new(); ns.frequency = 0.035; ns.fractal_octaves = 4; var n := 128; var im := Image.create(n, n, false, Image.FORMAT_RGBA8)
	for y in n: for x in n: var r := (Vector2(x, y) / n * 2.0 - Vector2.ONE).length(); var v := clampf((1.0 - r) * 1.5 + ns.get_noise_2d(x, y) * 0.9 - 0.15, 0, 1) * clampf((1.0 - r) * 3.0, 0, 1); var s := 0.75 + ns.get_noise_2d(x + 300, y) * 0.5; im.set_pixel(x, y, Color(s, s, s, v))
	im.generate_mipmaps(); return ImageTexture.create_from_image(im)
func _hole() -> ImageTexture:
	var n := 64; var im := Image.create(n, n, false, Image.FORMAT_RGBA8); var ns := FastNoiseLite.new(); ns.frequency = 0.12
	for y in n: for x in n: var p := Vector2(x + 0.5, y + 0.5) / n * 2.0 - Vector2.ONE; var r := p.length() + ns.get_noise_2d(x, y) * 0.25; var a := smoothstep(0.95, 0.35, r); var c := 0.02 if r < 0.32 else lerpf(0.10, 0.34, clampf((r - 0.32) * 1.6, 0, 1)); im.set_pixel(x, y, Color(c, c, c * 0.95, a * (1.0 if r < 0.4 else 0.6)))
	im.generate_mipmaps(); return ImageTexture.create_from_image(im)
func flash(p: Vector3, col: Color, e := 4.0, rng := 8.0, t := 0.07) -> void:
	for l in flash_pool:
		if not l.visible:
			l.visible = true; l.global_position = p; l.light_color = col; l.light_energy = e; l.omni_range = rng
			var tw: Tween = l.create_tween(); tw.tween_property(l, "light_energy", 0.0, t); tw.tween_callback(func(): l.visible = false); return
func _chip() -> Texture2D: # щепка: вытянутый неровный обломок
	var im := Image.create(32, 32, false, Image.FORMAT_RGBA8)
	for y in 32:
		for x in 32:
			var u := (x - 15.5) / 15.5; var v := (y - 15.5) / 15.5; var w := 0.30 * (1.0 - absf(v) ** 1.6) + 0.05 * sin(v * 19.0); var a := clampf((w - absf(u + 0.12 * sin(v * 4.0))) * 14.0, 0.0, 1.0); var l := 0.72 + 0.28 * sin(u * 34.0 + v * 3.0); im.set_pixel(x, y, Color(l, l, l, a if absf(v) < 0.96 else 0.0))
	im.generate_mipmaps(); return ImageTexture.create_from_image(im)
func parts(p: Vector3, dir: Vector3, o: Dictionary) -> CPUParticles3D:
	var c := CPUParticles3D.new(); c.emitting = false; c.one_shot = true; c.explosiveness = o.get("ex", 1.0); c.amount = o.get("n", 12); c.lifetime = o.get("life", 0.4); c.local_coords = false
	c.direction = dir; c.spread = o.get("spread", 45.0); c.flatness = o.get("flat", 0.0); c.initial_velocity_min = o.get("v0", 2.0); c.initial_velocity_max = o.get("v1", 6.0); c.gravity = Vector3(0, o.get("g", -12.0), 0); c.damping_min = o.get("damp", 0.0); c.damping_max = o.get("damp", 0.0)
	c.scale_amount_min = o.get("s0", 0.5); c.scale_amount_max = o.get("s1", 1.0); c.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE; c.emission_sphere_radius = o.get("r", 0.03); c.angle_min = 0; c.angle_max = 360
	var g := Gradient.new(); g.offsets = PackedFloat32Array(o.get("go", [0.0, 1.0])); g.colors = PackedColorArray(o.get("gc", [Color(1, 0.8, 0.4, 1), Color(1, 0.3, 0.05, 0)])); c.color_ramp = g
	if o.has("sc"): var cv := Curve.new(); cv.max_value = 8.0; cv.add_point(Vector2(0, o.sc[0])); cv.add_point(Vector2(1, o.sc[1])); c.scale_amount_curve = cv
	var q := QuadMesh.new(); q.size = Vector2.ONE * o.get("size", 0.06); var m := add_mat
	if o.get("smoke", false) or o.has("tex"):
		m = add_mat.duplicate(); m.albedo_texture = o.get("tex", smoke_tex); m.blend_mode = BaseMaterial3D.BLEND_MODE_MIX if not o.get("add", false) else BaseMaterial3D.BLEND_MODE_ADD
	if o.get("stretch", 0.0) > 0: q.size = Vector2(o.size * 0.35, o.size * o.stretch); m = m.duplicate(); m.billboard_mode = BaseMaterial3D.BILLBOARD_DISABLED; c.particle_flag_align_y = true
	q.material = hold(m); c.mesh = q; c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; root.add_child(c); c.global_position = p; c.emitting = true
	get_tree().create_timer(c.lifetime * 2.0 + 0.2).timeout.connect(c.queue_free)
	return c
func impact(p: Vector3, n: Vector3, surf: String, par: Node = null) -> void:
	match surf:
		"flesh": blood(p, n); return
		"metal":
			parts(p, n, {"n": 14, "life": 0.35, "v0": 3.0, "v1": 9.0, "spread": 50.0, "size": 0.05, "stretch": 3.5}); flash(p + n * 0.1, Color(1, 0.7, 0.35), 0.8, 2.5)
		"glass", "snow": parts(p, n, {"n": 14, "life": 0.6, "v0": 1.0, "v1": 5.0, "size": 0.05, "tex": smoke_tex, "gc": [Color(0.85, 0.95, 1, 0.9), Color(0.8, 0.9, 1, 0)]})
		"wood": parts(p, n, {"n": 9, "life": 0.7, "v0": 1.0, "v1": 4.5, "spread": 55.0, "size": 0.045, "tex": chip_tex, "gc": [Color(0.75, 0.55, 0.34, 1), Color(0.5, 0.36, 0.22, 0)], "go": [0.6, 1.0]})
		_: parts(p, n, {"n": 5, "life": 0.3, "v0": 2.0, "v1": 6.0, "size": 0.035})
	parts(p, n, {"n": 5, "life": 0.9, "v0": 0.3, "v1": 1.4, "g": 0.4, "damp": 1.0, "size": 0.35, "smoke": true, "sc": [0.4, 1.3], "gc": [Color(0.5, 0.48, 0.45, 0.35), Color(0.45, 0.44, 0.42, 0)]})
	if surf != "glass" and flat_at(p, n, 0.045): decal(p, n, hole_tex, 0.11 if surf != "wood" else 0.08, par)
	Sfx.at("ric" if surf == "metal" and randf() < 0.35 else "hit_" + (surf if surf in ["metal", "glass", "snow", "wood"] else "concrete"), p, -6)
func flat_at(p: Vector3, n: Vector3, r: float) -> bool: # хватает ли поверхности под след
	var a := n.cross(Vector3.UP if absf(n.y) < 0.95 else Vector3.RIGHT).normalized(); var b := n.cross(a); var sp := root.get_world_3d().direct_space_state
	for o in [a, -a, b, -b]:
		if sp.intersect_ray(PhysicsRayQueryParameters3D.create(p + o * r + n * 0.05, p + o * r - n * 0.05, 1)).is_empty(): return false
	return true
func decal(p: Vector3, n: Vector3, t: Texture2D, s: float, par: Node = null, col := Color.WHITE, keep := 90) -> MeshInstance3D:
	var mi := MeshInstance3D.new(); var q := QuadMesh.new(); q.size = Vector2.ONE * s; var m := StandardMaterial3D.new(); m.albedo_texture = t; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.albedo_color = col; m.roughness = 0.9; m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.render_priority = 1; q.material = hold(m); mi.mesh = q; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	(par if par and is_instance_valid(par) else root).add_child(mi); mi.global_position = p + n * 0.012
	var up := Vector3.UP if absf(n.y) < 0.95 else Vector3.RIGHT; mi.look_at(p - n, up); mi.rotate_object_local(Vector3.BACK, randf() * TAU)
	decals.append(mi)
	if decals.size() > keep: var o = decals.pop_front(); if is_instance_valid(o): o.queue_free()
	return mi
const POOLT := ["res://tex/decals/blood_pool.png", "res://tex/decals/blood_pool_g.png"]; const WALLT := ["res://tex/decals/blood_wall.png", "res://tex/decals/blood_wall_g.png"]; const ICHOR := Color(0.115, 0.13, 0.012)
func blood(p: Vector3, n: Vector3, green := true, k := 1.0) -> void:
	var c0 := Color(0.24, 0.27, 0.03, 0.95) if green else Color(0.26, 0.012, 0.008, 0.95)
	parts(p, n, {"n": int(12 * k), "life": 0.55, "v0": 1.5, "v1": 5.0 * k, "spread": 55.0, "size": 0.09, "tex": smoke_tex, "gc": [c0, Color(c0.r * 0.5, c0.g * 0.5, c0.b * 0.5, 0)]}); parts(p, n, {"n": 4, "life": 0.35, "v0": 0.2, "v1": 1.2, "g": -2.0, "size": 0.32 * k, "smoke": true, "gc": [Color(c0.r, c0.g, c0.b, 0.38), Color(c0.r, c0.g, c0.b, 0)]})
	var q := PhysicsRayQueryParameters3D.create(p, p + Vector3(randf_range(-0.6, 0.6), -2.4, randf_range(-0.6, 0.6)), 1); var r := root.get_world_3d().direct_space_state.intersect_ray(q)
	if r: decal(r.position, r.normal, Mats.tex(POOLT[int(green)]), randf_range(0.3, 0.7) * k, null, ICHOR if green else Color(1, 1, 1))
func pool(p: Vector3, green: bool, k := 1.0) -> MeshInstance3D: # лужа растёт под телом
	var r := root.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3.UP * 0.2, p + Vector3.DOWN * 1.6, 1)); if r.is_empty() or r.normal.y < 0.8: return null
	var mi := decal(r.position, r.normal, Mats.tex(POOLT[int(green)]), randf_range(1.15, 1.5) * k, null, ICHOR if green else Color(0.85, 0.8, 0.8)); var s := mi.scale; mi.scale = s * 0.12; mi.create_tween().tween_property(mi, "scale", s, 7.0).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC); return mi
func splat(p: Vector3, dir: Vector3, green: bool, k := 1.0) -> void: # брызги на стене позади
	for i in 2:
		var d := (dir + Vector3(randf_range(-0.25, 0.25), randf_range(-0.25, 0.15), randf_range(-0.25, 0.25))).normalized(); var r := root.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p, p + d * 3.4, 1))
		if r and flat_at(r.position, r.normal, 0.3 * k): var sz := randf_range(0.6, 1.0) * k; decal(r.position, r.normal, Mats.tex(WALLT[int(green)]) if absf(r.normal.y) < 0.5 else Mats.tex(POOLT[int(green)]), sz, null, ICHOR if green else Color(1, 0.9, 0.9)); return
var meat_mesh: Array = []; var meat_mat := {}
func meat(p: Vector3, v: Vector3, green: bool, s := 0.09) -> void: # ошмёток: неровный комок с мокрым блеском
	if meat_mesh.is_empty():
		var ns := FastNoiseLite.new(); ns.frequency = 1.1
		for i in 4:
			var sp := SphereMesh.new(); sp.radius = 0.5; sp.height = 1.0; sp.radial_segments = 14; sp.rings = 8; var a := sp.get_mesh_arrays(); var vs: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			for q in vs.size(): var w := vs[q]; vs[q] = Vector3(w.x * 1.25, w.y * 0.7, w.z) * (1.0 + ns.get_noise_3d(w.x * 2.0 + i * 9.0, w.y * 2.0, w.z * 2.0) * 1.0)
			var st := SurfaceTool.new(); a[Mesh.ARRAY_VERTEX] = vs; var am := ArrayMesh.new(); am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); st.create_from(am, 0); st.generate_normals(); meat_mesh.append(st.commit())
	var z: String = G.level.cur; var k := "%s%s" % [green, z]; if not meat_mat.has(k): meat_mat[k] = Rig.m(Color(0.12, 0.055, 0.03) if green else Color(0.17, 0.012, 0.010), 0.24, 0.0, p)
	var mi := Bit.new(); mi.mesh = meat_mesh.pick_random(); mi.material_override = meat_mat[k]; mi.r = s * 0.35; mi.snd = "flesh_hit" if randf() < 0.3 else ""; mi.set_meta("s", Vector3.ONE * s * randf_range(0.6, 1.4)); bit(mi, p, v, randf_range(9.0, 14.0)); mi.scale = mi.get_meta("s"); mi.set_meta("goo", green)
func gore(p: Vector3, dir: Vector3, green: bool, n := 8, f := 4.0) -> void:
	for i in n: meat(p + Vector3(randf_range(-0.15, 0.15), randf_range(-0.15, 0.2), randf_range(-0.15, 0.15)), dir * f * randf_range(0.4, 1.0) + Vector3(randf_range(-1, 1), randf_range(0.2, 1.3), randf_range(-1, 1)) * f * 0.6, green, randf_range(0.05, 0.13))
	var c0 := Color(0.22, 0.25, 0.03, 0.9) if green else Color(0.24, 0.012, 0.008, 0.9); parts(p, dir + Vector3.UP * 0.5, {"n": 26, "life": 0.8, "v0": 1.0, "v1": 6.5, "spread": 80.0, "size": 0.13, "r": 0.15, "tex": smoke_tex, "gc": [c0, Color(c0.r * 0.4, c0.g * 0.4, c0.b * 0.4, 0)]}); parts(p, Vector3.UP, {"n": 9, "life": 0.7, "v0": 0.4, "v1": 2.4, "spread": 90.0, "g": -1.5, "damp": 2.0, "size": 0.75, "smoke": true, "sc": [0.4, 1.5], "gc": [Color(c0.r, c0.g, c0.b, 0.55), Color(c0.r, c0.g, c0.b, 0)]})
func tracer(a: Vector3, b: Vector3, col := Color(1, 0.8, 0.4), w := 0.02, t := 0.07) -> void:
	var cm := get_viewport().get_camera_3d() # пуля у самого лица не должна превращаться в широкую ленту
	if cm:
		var c := cm.global_position; if b.distance_to(c) < 1.6 and a.distance_to(b) > 3.0: b = b + (a - b).normalized() * 1.6
		if a.distance_to(c) > 1.5: w *= clampf(Geometry3D.get_closest_point_to_segment(c, a, b).distance_to(c) / 3.0, 0.12, 1.0)
	var mi := beam_mesh([a, b], w, col); root.add_child(mi); var tw := mi.create_tween(); tw.tween_property(mi, "transparency", 1.0, t); tw.tween_callback(mi.queue_free)
func beam_mesh(pts: Array, w: float, col: Color) -> MeshInstance3D:
	var im := ImmediateMesh.new(); var m := add_mat.duplicate(); m.billboard_mode = BaseMaterial3D.BILLBOARD_DISABLED; m.albedo_texture = null; hold(m); im.surface_begin(Mesh.PRIMITIVE_TRIANGLES, m); var cp := G.cam.global_position if G.cam else Vector3.ZERO
	for i in pts.size() - 1:
		var a: Vector3 = pts[i]; var b: Vector3 = pts[i + 1]; var s := (b - a).cross(cp - a).normalized() * w
		for q in [[a - s, a + s, b + s], [a - s, b + s, b - s]]:
			for v in q: im.surface_set_color(col); im.surface_add_vertex(v)
	im.surface_end(); var mi := MeshInstance3D.new(); mi.mesh = im; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; return mi
func arc(a: Vector3, b: Vector3, col := Color(0.45, 0.8, 1.0), w := 0.03, t := 0.09, jag := 0.35) -> void:
	for k in 2:
		var pts := [a]; var n := maxi(4, int(a.distance_to(b) * 2.0))
		for i in range(1, n): var f := float(i) / n; pts.append(a.lerp(b, f) + Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * jag * sin(f * PI))
		pts.append(b)
		for q in [[w * 3.0, Color(col.r * 0.35, col.g * 0.35, col.b * 0.4, 0.5)], [w * 0.6, Color(1.5, 2, 2.4)]]: var mi := beam_mesh(pts, q[0], q[1]); root.add_child(mi); var tw := mi.create_tween(); tw.tween_property(mi, "transparency", 1.0, t); tw.tween_callback(mi.queue_free)
func ring(p: Vector3, r: float, col: Color, t := 0.45, h := 0.15, w := 0.14) -> void:
	var mi := MeshInstance3D.new(); var tm := TorusMesh.new(); tm.inner_radius = 1.0 - w; tm.outer_radius = 1.0; tm.rings = 48; tm.ring_segments = 6; var m := add_mat.duplicate(); m.billboard_mode = BaseMaterial3D.BILLBOARD_DISABLED; m.albedo_texture = null; m.albedo_color = col; tm.material = hold(m); mi.mesh = tm; root.add_child(mi); mi.global_position = p; mi.scale = Vector3(0.2, h, 0.2)
	var tw := mi.create_tween(); tw.set_parallel(); tw.tween_property(mi, "scale", Vector3(r, h, r), t).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD); tw.tween_property(mi, "transparency", 1.0, t); tw.chain().tween_callback(mi.queue_free)
func explode(p: Vector3, dmg := 100.0, rad := 5.0, src: Node = null) -> void:
	flash(p + Vector3.UP * 0.5, Color(1, 0.6, 0.25), 14.0, 16.0, 0.35)
	parts(p, Vector3.UP, {"n": 16, "life": 0.55, "v0": 1.0, "v1": 6.0, "spread": 90.0, "g": 1.0, "damp": 6.0, "size": 1.5, "r": 0.4, "tex": smoke_tex, "add": true, "sc": [0.6, 1.8], "go": [0.0, 0.3, 1.0], "gc": [Color(1, 0.9, 0.6, 1), Color(1, 0.42, 0.08, 0.8), Color(0.3, 0.05, 0.0, 0)]})
	parts(p, Vector3.UP, {"n": 14, "life": 1.9, "v0": 0.8, "v1": 3.4, "spread": 90.0, "g": 1.2, "damp": 1.5, "size": 1.7, "r": 0.5, "smoke": true, "sc": [0.5, 2.2], "gc": [Color(0.10, 0.09, 0.085, 0.75), Color(0.16, 0.15, 0.15, 0)]})
	parts(p, Vector3.UP, {"n": 34, "life": 0.9, "v0": 5.0, "v1": 16.0, "spread": 85.0, "size": 0.07, "stretch": 4.0}); ring(p + Vector3.UP * 0.15, rad * 0.9, Color(1, 0.7, 0.4, 0.5), 0.3)
	Sfx.at("explode", p, 4, 0.1, 60.0); G.shake(1.4, p); decal_floor(p)
	var hitset := {}
	for n in get_tree().get_nodes_in_group("hurt"):
		if hitset.has(n) or not is_instance_valid(n) or not n.is_inside_tree(): continue
		var c: Vector3 = n.global_position + Vector3.UP * n.get_meta("h", 0.8); var d := c.distance_to(p)
		if d > rad: continue
		var q := PhysicsRayQueryParameters3D.create(p + Vector3.UP * 0.25, c, 1); var hit := root.get_world_3d().direct_space_state.intersect_ray(q)
		var k := 1.0 if hit.is_empty() else 0.3
		var am := dmg * (1.0 - d / rad * 0.75) * k; if n == G.player: am *= 0.45
		n.hurt(am, c, (c - p).normalized(), "blast"); hitset[n] = true
func decal_floor(p: Vector3) -> void:
	var r := root.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3.UP * 0.4, p + Vector3.DOWN * 2.0, 1))
	if r: decal(r.position, r.normal, Mats.tex("res://tex/decals/scorch.png"), 2.8)

class Bit extends MeshInstance3D: # лёгкая физика без тел: доски ящика и гильзы
	var v := Vector3.ZERO; var w := Vector3.ZERO; var life := 6.0; var snd := ""; var r := 0.02; var rest := false
	func _process(dt: float) -> void:
		if G.paused: return
		life -= dt; if life < 0: queue_free(); return
		if life < 0.6: scale = get_meta("s", Vector3.ONE) * maxf(life / 0.6, 0.01)
		if rest: return
		v.y -= 14.0 * dt; var a := global_position; var b := a + v * dt; var q := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a, b + v.normalized() * r, 1))
		if q:
			b = q.position + q.normal * r; if snd != "" and v.length() > 1.2: Sfx.at(snd, b, -11, 0.12, 12); 
			v = v.bounce(q.normal) * 0.36; v.x *= 0.8; v.z *= 0.8; w *= 0.55
			if v.length() < 0.55 and q.normal.y > 0.6: rest = true; global_position = b; var f := -global_basis.z; f.y = 0; if f.length() > 0.1: look_at(b + f, q.normal); scale = get_meta("s", Vector3.ONE)
			if rest: return
		global_position = b; if w.length() > 0.01: rotate(w.normalized(), w.length() * dt)
var bits: Array = []
func bit(mi: Bit, p: Vector3, v: Vector3, life: float) -> void:
	mi.v = v; mi.w = Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * 14.0; mi.life = life; mi.layers = 2; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; root.add_child(mi); mi.global_position = p; mi.rotation = Vector3(randf(), randf(), randf()) * TAU
	bits = bits.filter(func(x): return is_instance_valid(x)); bits.append(mi); if bits.size() > 90: bits.pop_front().queue_free()
func chunk(p: Vector3, v: Vector3, s: Vector3, m: Material) -> void:
	var mi := Bit.new(); var b := BoxMesh.new(); b.size = s; mi.mesh = b; mi.material_override = m; mi.r = 0.015; bit(mi, p, v, randf_range(5.0, 8.0))
var shard_mat: ShaderMaterial; var shard_mesh: Array = []
func shard(p: Vector3, v: Vector3, s: float) -> void: # осколок стекла: неправильный треугольник
	if shard_mesh.is_empty():
		shard_mat = ShaderMaterial.new(); shard_mat.shader = load("res://shaders/shard.gdshader")
		for i in 5:
			var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var a := []; var n := 3 + i % 3
			for k in n: var an := TAU * (k + randf_range(-0.28, 0.28)) / n; a.append(Vector3(cos(an), 0, sin(an)) * randf_range(0.35, 0.62))
			for k in range(1, n - 1): for q in [a[0], a[k], a[k + 1]]: st.set_normal(Vector3.UP); st.add_vertex(q)
			shard_mesh.append(st.commit())
	var mi := Bit.new(); mi.mesh = shard_mesh[randi() % 5]; mi.material_override = shard_mat; mi.r = 0.006; bit(mi, p, v, randf_range(5.0, 9.0)); mi.scale = Vector3(s, s, s * randf_range(0.6, 1.3)); mi.set_meta("s", mi.scale)
var shell_mesh := {}
func casing(p: Vector3, v: Vector3, big := false) -> void:
	if not shell_mesh.has(big):
		var c := CylinderMesh.new(); c.radial_segments = 8; c.rings = 0; c.top_radius = 0.0105 if big else 0.0058; c.bottom_radius = c.top_radius; c.height = 0.06 if big else 0.021; var st := SurfaceTool.new(); st.append_from(c, 0, Transform3D(Basis(Vector3.RIGHT, PI / 2), Vector3.ZERO)); shell_mesh[big] = st.commit()
	var mi := Bit.new(); mi.mesh = shell_mesh[big]; var z: String = G.level.cur; var k := "m%s%s" % [big, z]
	if not shell_mesh.has(k): shell_mesh[k] = Ent.mat_in("redsheet" if big else "copper", p); shell_mesh[k].set_shader_parameter("emit", Vector3(0.11, 0.012, 0.006) if big else Vector3(0.16, 0.10, 0.03))
	mi.material_override = shell_mesh[k]; mi.snd = "shell" if big else "casing"; mi.r = 0.011 if big else 0.007; bit(mi, p, v, 7.0)
