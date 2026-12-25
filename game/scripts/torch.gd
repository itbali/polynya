class_name Torch extends SpotLight3D
# Фонарик «Панциря»: один широкий луч с тенями (форму пятна задаёт lamp.gdshaderinc), отсвет от освещённой поверхности, луч в пыльном воздухе и пылинки в нём.
var fill: OmniLight3D; var motes: MultiMeshInstance3D; var e := 1.0; var hitp := Vector3.ZERO; var far := 14.0
const CORE := 15.0; const COL := Color(1.0, 0.965, 0.90)
func _init() -> void:
	light_energy = CORE; spot_range = 38; spot_angle = 56; spot_angle_attenuation = 0.25; spot_attenuation = 1.05; light_color = COL; shadow_enabled = true; light_cull_mask = 7; shadow_bias = 0.12; shadow_normal_bias = 2.5; light_specular = 0.7; visible = false
	fill = OmniLight3D.new(); fill.omni_range = 9; fill.omni_attenuation = 0.9; fill.light_color = Color(1.0, 0.95, 0.86); fill.light_specular = 0.0; fill.light_energy = 0.0; fill.top_level = true; add_child(fill)
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; var q := QuadMesh.new(); q.size = Vector2.ONE; mm.mesh = q; mm.instance_count = 420; motes = MultiMeshInstance3D.new(); motes.multimesh = mm; var m := ShaderMaterial.new(); m.shader = load("res://shaders/motes.gdshader"); m.render_priority = 4; motes.material_override = m; motes.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; motes.custom_aabb = AABB(Vector3.ONE * -1e4, Vector3.ONE * 2e4); motes.top_level = true; add_child(motes)
func _notification(w: int) -> void:
	if w == NOTIFICATION_VISIBILITY_CHANGED or w == NOTIFICATION_EXIT_TREE:
		if not is_inside_tree() or not is_visible_in_tree(): RenderingServer.global_shader_parameter_set("fl_c", Vector4.ZERO)
func hug(n: Node3D, o: Vector3, f: Vector3) -> void: # кто прижался вплотную сбоку или сзади, не должен заслонять луч: иначе на земле лежит обрубок тени от лапы за кадром
	var v: Vector3 = n.global_position + Vector3.UP * float(n.get_meta("h", 0.7)) - o; var was := n.has_meta("nosh"); var k := (1.25 if was else 1.0) * (1.7 if n is Boss else 1.0); var on := v.length() < 2.1 * k and v.dot(f) < 1.1 * k
	if on == was: return
	if on: n.set_meta("nosh", true)
	else: n.remove_meta("nosh")
	for mi in n.find_children("*", "GeometryInstance3D", true, false):
		if on and mi.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_ON: mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.set_meta("cs", true)
		elif not on and mi.has_meta("cs"): mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON; mi.remove_meta("cs")
func tick(dt: float, c: Node3D, skip: Array) -> void: # луч сам слабеет вблизи: в упор существо не должно выгорать добела
	var o := c.global_position; var f := -c.global_basis.z; var q := PhysicsRayQueryParameters3D.create(o, o + f * 30.0, 1 | 4); q.exclude = skip; var r := get_world_3d().direct_space_state.intersect_ray(q); var D: float = o.distance_to(r.position) if r else 30.0; var D0 := D
	for n in get_tree().get_nodes_in_group("hurt"): var v: Vector3 = n.global_position + Vector3.UP * float(n.get_meta("h", 0.7)) - o; var l := v.length(); if l < D0 and l > 0.1 and v.dot(f) / l > 0.90: D0 = l
	for n in get_tree().get_nodes_in_group("hurt"): if n is Enemy or n is Boss: hug(n, o, f)
	var k := 1.0 - exp(-dt * 9.0); e = lerpf(e, clampf(pow(D0 / 7.5, 1.25), 0.07, 1.0), k); light_energy = CORE * e;
	# отсвет: пятно на стене само становится источником — чем оно ближе, тем светлее вокруг
	far = lerpf(far, D, k); var p := o + f * maxf(far - 0.75, 0.25); hitp = p; fill.global_position = p; fill.omni_range = clampf(3.5 + far * 0.75, 4.5, 11.0); fill.light_energy = 0.95 * clampf(e * 2.2, 0.2, 1.0) * clampf(1.25 - far / 22.0, 0.0, 1.0)
	var air := clampf(float(Mats.FOG.get(G.level.cur, 0.02)) / 0.03, 0.45, 1.3) if G.level else 1.0; var g: Vector3 = Vector3(COL.r, COL.g, COL.b) * 0.055 * air
	RenderingServer.global_shader_parameter_set("fl_pos", global_position); RenderingServer.global_shader_parameter_set("fl_dir", f); RenderingServer.global_shader_parameter_set("fl_c", Vector4(g.x, g.y, g.z, 0.80))
