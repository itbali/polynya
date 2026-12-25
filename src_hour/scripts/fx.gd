extends Node
# Эффекты: искры, кровь, взрывы, трассеры, молнии, следы пуль.
var root: Node3D
var decals: Array = []
var add_mat: StandardMaterial3D
var soft: Texture2D
var smoke_tex: Texture2D
var hole_tex: Texture2D
var flash_pool: Array = []
func _ready() -> void:
	soft = _radial(64, func(r, _a): return pow(maxf(0.0, 1.0 - r), 2.2)); smoke_tex = _smoke(); hole_tex = _hole()
	add_mat = StandardMaterial3D.new(); add_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; add_mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; add_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; add_mat.vertex_color_use_as_albedo = true; add_mat.albedo_texture = soft; add_mat.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES; add_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
func setup(r: Node3D) -> void:
	root = r; decals.clear(); flash_pool.clear()
	for i in 6: var l := OmniLight3D.new(); l.visible = false; l.omni_range = 8; root.add_child(l); flash_pool.append(l)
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
func parts(p: Vector3, dir: Vector3, o: Dictionary) -> CPUParticles3D:
	var c := CPUParticles3D.new(); c.emitting = false; c.one_shot = true; c.explosiveness = o.get("ex", 1.0); c.amount = o.get("n", 12); c.lifetime = o.get("life", 0.4); c.local_coords = false
	c.direction = dir; c.spread = o.get("spread", 45.0); c.initial_velocity_min = o.get("v0", 2.0); c.initial_velocity_max = o.get("v1", 6.0); c.gravity = Vector3(0, o.get("g", -12.0), 0); c.damping_min = o.get("damp", 0.0); c.damping_max = o.get("damp", 0.0)
	c.scale_amount_min = o.get("s0", 0.5); c.scale_amount_max = o.get("s1", 1.0); c.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE; c.emission_sphere_radius = o.get("r", 0.03); c.angle_min = 0; c.angle_max = 360
	var g := Gradient.new(); g.offsets = PackedFloat32Array(o.get("go", [0.0, 1.0])); g.colors = PackedColorArray(o.get("gc", [Color(1, 0.8, 0.4, 1), Color(1, 0.3, 0.05, 0)])); c.color_ramp = g
	if o.has("sc"): var cv := Curve.new(); cv.max_value = 8.0; cv.add_point(Vector2(0, o.sc[0])); cv.add_point(Vector2(1, o.sc[1])); c.scale_amount_curve = cv
	var q := QuadMesh.new(); q.size = Vector2.ONE * o.get("size", 0.06); var m := add_mat
	if o.get("smoke", false) or o.has("tex"):
		m = add_mat.duplicate(); m.albedo_texture = o.get("tex", smoke_tex); m.blend_mode = BaseMaterial3D.BLEND_MODE_MIX if not o.get("add", false) else BaseMaterial3D.BLEND_MODE_ADD
	if o.get("stretch", 0.0) > 0: q.size = Vector2(o.size * 0.35, o.size * o.stretch); m = m.duplicate(); m.billboard_mode = BaseMaterial3D.BILLBOARD_DISABLED; c.particle_flag_align_y = true
	q.material = m; c.mesh = q; c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; root.add_child(c); c.global_position = p; c.emitting = true
	get_tree().create_timer(c.lifetime * 2.0 + 0.2).timeout.connect(c.queue_free)
	return c
func impact(p: Vector3, n: Vector3, surf: String, par: Node = null) -> void:
	match surf:
		"flesh": blood(p, n); return
		"metal":
			parts(p, n, {"n": 14, "life": 0.35, "v0": 3.0, "v1": 9.0, "spread": 50.0, "size": 0.05, "stretch": 3.5}); flash(p + n * 0.1, Color(1, 0.7, 0.35), 0.8, 2.5)
		"glass", "snow": parts(p, n, {"n": 14, "life": 0.6, "v0": 1.0, "v1": 5.0, "size": 0.05, "tex": smoke_tex, "gc": [Color(0.85, 0.95, 1, 0.9), Color(0.8, 0.9, 1, 0)]})
		_: parts(p, n, {"n": 5, "life": 0.3, "v0": 2.0, "v1": 6.0, "size": 0.035})
	parts(p, n, {"n": 5, "life": 0.9, "v0": 0.3, "v1": 1.4, "g": 0.4, "damp": 1.0, "size": 0.35, "smoke": true, "sc": [0.4, 1.3], "gc": [Color(0.5, 0.48, 0.45, 0.35), Color(0.45, 0.44, 0.42, 0)]})
	if surf != "glass": decal(p, n, hole_tex, 0.11 if surf != "wood" else 0.08, par)
	Sfx.at("ric" if surf == "metal" and randf() < 0.35 else "hit_" + (surf if surf in ["metal", "glass", "snow", "wood"] else "concrete"), p, -6)
func decal(p: Vector3, n: Vector3, t: Texture2D, s: float, par: Node = null, col := Color.WHITE, keep := 90) -> MeshInstance3D:
	var mi := MeshInstance3D.new(); var q := QuadMesh.new(); q.size = Vector2.ONE * s; var m := StandardMaterial3D.new(); m.albedo_texture = t; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.albedo_color = col; m.roughness = 0.9; m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.render_priority = 1; q.material = m; mi.mesh = q; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	(par if par and is_instance_valid(par) else root).add_child(mi); mi.global_position = p + n * 0.012
	var up := Vector3.UP if absf(n.y) < 0.95 else Vector3.RIGHT; mi.look_at(p - n, up); mi.rotate_object_local(Vector3.BACK, randf() * TAU)
	decals.append(mi)
	if decals.size() > keep: var o = decals.pop_front(); if is_instance_valid(o): o.queue_free()
	return mi
func blood(p: Vector3, n: Vector3, green := true, k := 1.0) -> void:
	var c0 := Color(0.55, 0.62, 0.08, 0.95) if green else Color(0.42, 0.02, 0.01, 0.95)
	parts(p, n, {"n": int(12 * k), "life": 0.55, "v0": 1.5, "v1": 5.0 * k, "spread": 55.0, "size": 0.09, "tex": smoke_tex, "gc": [c0, Color(c0.r * 0.5, c0.g * 0.5, c0.b * 0.5, 0)]}); parts(p, n, {"n": 4, "life": 0.35, "v0": 0.2, "v1": 1.2, "g": -2.0, "size": 0.4 * k, "smoke": true, "gc": [Color(c0.r, c0.g, c0.b, 0.5), Color(c0.r, c0.g, c0.b, 0)]})
	var q := PhysicsRayQueryParameters3D.create(p, p + Vector3(randf_range(-0.6, 0.6), -2.4, randf_range(-0.6, 0.6)), 1); var r := root.get_world_3d().direct_space_state.intersect_ray(q)
	if r: decal(r.position, r.normal, Mats.tex("res://tex/decals/blood_pool.png"), randf_range(0.3, 0.7) * k, null, Color(0.9, 1.6, 0.15) if green else Color(1, 1, 1))
func tracer(a: Vector3, b: Vector3, col := Color(1, 0.8, 0.4), w := 0.02, t := 0.07) -> void:
	var mi := beam_mesh([a, b], w, col); root.add_child(mi); var tw := mi.create_tween(); tw.tween_property(mi, "transparency", 1.0, t); tw.tween_callback(mi.queue_free)
func beam_mesh(pts: Array, w: float, col: Color) -> MeshInstance3D:
	var im := ImmediateMesh.new(); var m := add_mat.duplicate(); m.billboard_mode = BaseMaterial3D.BILLBOARD_DISABLED; m.albedo_texture = null; im.surface_begin(Mesh.PRIMITIVE_TRIANGLES, m); var cp := G.cam.global_position if G.cam else Vector3.ZERO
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
func ring(p: Vector3, r: float, col: Color, t := 0.45, h := 0.15) -> void:
	var mi := MeshInstance3D.new(); var tm := TorusMesh.new(); tm.inner_radius = 0.86; tm.outer_radius = 1.0; tm.rings = 48; tm.ring_segments = 6; var m := add_mat.duplicate(); m.billboard_mode = BaseMaterial3D.BILLBOARD_DISABLED; m.albedo_texture = null; m.albedo_color = col; tm.material = m; mi.mesh = tm; root.add_child(mi); mi.global_position = p; mi.scale = Vector3(0.2, h, 0.2)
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
