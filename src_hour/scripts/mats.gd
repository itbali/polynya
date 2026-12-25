class_name Mats
static var defs: Dictionary = {}
static var props: Dictionary = {}
static var sh := {}
static var noise: Texture2D
static func boot() -> void:
	defs = JSON.parse_string(FileAccess.get_file_as_string("res://data/materials.json")); props = JSON.parse_string(FileAccess.get_file_as_string("res://data/propmats.json"))
	for n in ["static_lit", "dyn_lit", "decal", "glass", "screen"]: sh[n] = load("res://shaders/%s.gdshader" % n)
	noise = load("res://tex/noise.png")
static func tex(p: String) -> Texture2D:
	return load(p) if ResourceLoader.exists(p) else null
static func zone_params(m: ShaderMaterial, z: Dictionary) -> void:
	m.set_shader_parameter("noise_tex", noise); m.set_shader_parameter("pano", z.pano); m.set_shader_parameter("pano_c", z.c); m.set_shader_parameter("pano_mn", z.mn); m.set_shader_parameter("pano_mx", z.mx)
static func fill(m: ShaderMaterial, name: String) -> void:
	if name.begins_with("P_"):
		for k in [["albedo_tex", "diff"], ["normal_tex", "nor"], ["arm_tex", "arm"]]:
			var t := tex("res://tex/props/%s_%s.jpg" % [name, k[1]])
			if t == null: t = tex("res://tex/props/%s_%s.png" % [name, k[1]])
			if t: m.set_shader_parameter(k[0], t)
		return
	var d: Dictionary = defs.get(name, {"color": [1, 0, 1]})
	if d.has("tex"):
		var n: String = d.tex.trim_prefix("@")
		m.set_shader_parameter("albedo_tex", tex("res://tex/pbr/%s_diff.jpg" % n)); m.set_shader_parameter("normal_tex", tex("res://tex/pbr/%s_nor.jpg" % n)); m.set_shader_parameter("arm_tex", tex("res://tex/pbr/%s_arm.jpg" % n))
	else: m.set_shader_parameter("has_tex", false)
	var c: Array = d.get("tint", d.get("color", [0.02, 0.02, 0.02]))
	m.set_shader_parameter("tint", Vector3(c[0], c[1], c[2])); m.set_shader_parameter("sat", d.get("sat", 1.0)); m.set_shader_parameter("rough_mul", d.get("rough", 0.7)); m.set_shader_parameter("metal_add", d.get("metal", 0.0))
	if d.has("emit"): m.set_shader_parameter("emit", Vector3(d.emit[0], d.emit[1], d.emit[2]) * d.e)
static func static_mat(name: String, z: Dictionary, lm: bool) -> Material:
	var d: Dictionary = defs.get(name, {})
	if d.has("screen"):
		var s := ShaderMaterial.new(); s.shader = sh.screen; s.set_shader_parameter("kind", int(d.screen)); return s
	if d.has("glass"): return glass_mat(name, z)
	var m := ShaderMaterial.new(); m.shader = sh.static_lit; zone_params(m, z); fill(m, name)
	m.set_shader_parameter("use_lm", lm)
	if lm: m.set_shader_parameter("lightmap", z.lm)
	if name in ["conc_dirty", "conc_dark", "metlah", "rubber"]: m.set_shader_parameter("wet", 0.8 if name != "metlah" else 0.35)
	if name in ["ice", "snow", "rock"]: m.set_shader_parameter("macro_amt", 0.7)
	return m
static func glass_mat(name: String, z: Dictionary) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = sh.glass; zone_params(m, z); m.render_priority = 1
	if name == "liq_green": m.set_shader_parameter("glow", Vector3(0.05, 0.42, 0.16)); m.set_shader_parameter("a", 0.42); m.set_shader_parameter("liquid", 1.0)
	elif name == "liq_dead": m.set_shader_parameter("glow", Vector3(0.05, 0.04, 0.015)); m.set_shader_parameter("a", 0.6); m.set_shader_parameter("col", Vector3(0.4, 0.35, 0.2))
	elif name == "glass_dirty": m.set_shader_parameter("dirt", 0.9); m.set_shader_parameter("a", 0.3)
	return m
static func decal_mat(texname: String, z: Dictionary) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = sh.decal; zone_params(m, z); m.set_shader_parameter("albedo_tex", tex("res://tex/decals/%s.png" % texname))
	if texname in ["water", "oil", "blood_pool"]: m.set_shader_parameter("rough", 0.06 if texname == "water" else 0.18); m.set_shader_parameter("gloss", 1.0)
	return m
static func dyn_mat(name := "", tint := Color(1, 1, 1), rough := 0.6, metal := 0.0) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = sh.dyn_lit; m.set_shader_parameter("noise_tex", noise)
	if name != "": fill(m, name)
	else: m.set_shader_parameter("has_tex", false); m.set_shader_parameter("tint", Vector3(tint.r, tint.g, tint.b)); m.set_shader_parameter("rough_mul", rough); m.set_shader_parameter("metal_add", metal)
	if G.level: zone_params(m, G.level.zcur())
	return m
