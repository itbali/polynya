class_name Mats
const FOG := {"Z0": 0.030, "Z1": 0.042, "Z2": 0.022, "Z3": 0.055, "Z4": 0.022, "Z5": 0.024, "Z6": 0.024, "Z7": 0.03, "Z8": 0.020, "Z9": 0.0105, "ZS": 0.0075, "ZX": 0.006, "ZA": 0.026, "ZB": 0.020, "ZC": 0.024, "ZD": 0.022, "ZE": 0.0085, "ZT": 0.0095, "ZU": 0.016, "ZV": 0.016, "ZO": 0.0080, "ZG": 0.0085, "ZI": 0.0085, "ZH": 0.0085}
const ABY := { # слои трёхосевой смеси той стороны: скала, корка, верх
	"seabed": {"a": "rock_pitted_mossy", "m": "coral_ground_02", "t": "mud_cracked_dry_03", "rock": Vector3(0.24, 0.215, 0.30), "mid": Vector3(0.44, 0.33, 0.40), "top": Vector3(0.50, 0.43, 0.60), "sat": 0.42, "bias": 0.60, "nrm": 1.1, "tile": 3.1, "tri": 4.2, "e": Vector2(0.36, 0.62)},
	"basalt": {"a": "rock_pitted_mossy", "m": "coral_ground_02", "t": "mud_cracked_dry_03", "rock": Vector3(0.35, 0.325, 0.44), "mid": Vector3(0.46, 0.35, 0.44), "top": Vector3(0.52, 0.46, 0.62), "sat": 0.38, "bias": 0.64, "nrm": 0.9, "tile": 3.1, "tri": 4.2, "e": Vector2(0.62, 0.90)},
	"bone": {"a": "rock_boulder_cracked", "m": "coral_ground_02", "t": "rock_boulder_cracked", "rock": Vector3(0.92, 0.84, 0.76), "mid": Vector3(0.58, 0.46, 0.48), "top": Vector3(1.0, 0.92, 0.84), "sat": 0.30, "bias": 0.66, "nrm": 0.0, "tile": 2.2, "tri": 2.4, "e": Vector2(0.5, 0.9)}}
static var defs: Dictionary = {}
static var props: Dictionary = {}
static var rest: Dictionary = {} # рамка позы покоя у существ: центр и размер (для ран)
static var sh := {}
static var noise: Texture2D
static var shd := {}
static func boot() -> void:
	defs = JSON.parse_string(FileAccess.get_file_as_string("res://data/materials.json")); props = JSON.parse_string(FileAccess.get_file_as_string("res://data/propmats.json"))
	rest = JSON.parse_string(FileAccess.get_file_as_string("res://data/rest.json"))
	var sj: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/sh.json"))
	for k in sj:
		var a := PackedVector3Array()
		for c in sj[k]: a.append(Vector3(c[0], c[1], c[2]))
		shd[k] = a
	for n in ["static_lit", "dyn_lit", "decal", "glass", "screen"]: sh[n] = load("res://shaders/%s.gdshader" % n)
	var s2 := Shader.new(); s2.code = sh.static_lit.code.replace("cull_back", "cull_disabled"); sh.static2 = s2 # тонкие листы без изнанки: кораллы, купол, паруса
	var s3 := Shader.new(); s3.code = sh.dyn_lit.code.replace("cull_back", "cull_disabled"); sh.dyn2 = s3 # одежда жителей: воротник и полы видны с изнанки
	noise = load("res://tex/noise.png")
static func tex(p: String) -> Texture2D:
	return load(p) if ResourceLoader.exists(p) else null
const TWO := ["P_coral_b", "black"] # видны с обеих сторон: кораллы и нутро открытых шкафчиков
static func zone_params(m: ShaderMaterial, z: Dictionary) -> void:
	m.set_shader_parameter("noise_tex", noise); m.set_shader_parameter("sh", shd.get(z.name, shd["ZS"])); m.set_shader_parameter("pano", z.pano); m.set_shader_parameter("pano_c", z.c); m.set_shader_parameter("pano_mn", z.mn); m.set_shader_parameter("pano_mx", z.mx); m.set_shader_parameter("fog_d", FOG[z.name]); m.set_shader_parameter("fog_c", Vector3.ONE * (0.75 if not z.name in ["ZX", "ZS"] else 1.0))
	var D: Array = z.get("dark", []); m.set_shader_parameter("dkn", D.size())
	if D.size(): m.set_shader_parameter("dk0", z.dk0); m.set_shader_parameter("dk1", z.dk1); m.set_shader_parameter("dk2", z.dk2)
static func fill(m: ShaderMaterial, name: String) -> void:
	if name.begins_with("en_"):
		for k in [["albedo_tex", "diff"], ["normal_tex", "nor"], ["arm_tex", "arm"], ["emit_tex", "emit"]]:
			var t := tex("res://models/tex/%s_%s.jpg" % [name, k[1]])
			if t: m.set_shader_parameter(k[0], t)
		m.set_shader_parameter("emit_e", 3.0); return
	if name.begins_with("P_"):
		for k in [["albedo_tex", "diff"], ["normal_tex", "nor"], ["arm_tex", "arm"]]:
			var t := tex("res://tex/props/%s_%s.jpg" % [name, k[1]])
			if t == null: t = tex("res://tex/props/%s_%s.png" % [name, k[1]])
			if t: m.set_shader_parameter(k[0], t)
			elif k[1] == "diff": m.set_shader_parameter("has_tex", false); m.set_shader_parameter("tint", Vector3(0.02, 0.022, 0.025)); m.set_shader_parameter("rough_mul", 0.25)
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
	if name in ["P_vintage_cabinet_01_2", "P_wall_clock_1"]: return glass_mat("glass", z) # стёкла готовых моделей: без своей картинки они выходили белыми
	var m := ShaderMaterial.new(); m.shader = sh.static2 if name in TWO else sh.static_lit; zone_params(m, z); fill(m, name); m.set_meta("mn", name)
	m.set_shader_parameter("use_lm", lm)
	if lm: m.set_shader_parameter("lightmap", z.lm)
	if name in ["conc_dirty", "conc_dark", "metlah", "rubber"]: m.set_shader_parameter("wet", 0.8 if name != "metlah" else 0.35)
	if name in ["crystal", "icicle"]: m.set_shader_parameter("cryst", 2.6 if name == "crystal" else 1.0)
	if name in ["hull_red", "hull_dark", "hull_white"]: m.set_shader_parameter("dkn", 0)
	if z.name == "Z9": m.set_shader_parameter("caus", Vector4(1.0, 0.80, 0.55, 0.95)); m.set_shader_parameter("fog_c", Vector3(1.0, 0.93, 1.05))
	if ABY.has(name):
		var a: Dictionary = ABY[name]; var p := "res://tex/pbr/"; m.set_shader_parameter("macro_amt", 0.55); m.set_shader_parameter("tint", Vector3.ONE); m.set_shader_parameter("tri", a.tri); m.set_shader_parameter("albedo_tex", tex(p + a.a + "_diff.jpg")); m.set_shader_parameter("normal_tex", tex(p + a.a + "_nor.jpg")); m.set_shader_parameter("ice_tex", tex(p + a.m + "_diff.jpg")); m.set_shader_parameter("snow_tex", tex(p + a.t + "_diff.jpg")); m.set_shader_parameter("arm_tex", tex(p + a.t + "_nor.jpg"))
		m.set_shader_parameter("k_rock", a.rock); m.set_shader_parameter("k_mid0", Vector3.ZERO); m.set_shader_parameter("k_mid", a.mid); m.set_shader_parameter("k_top", a.top); m.set_shader_parameter("k_rough", Vector3(0.66, 0.78, 0.80)); m.set_shader_parameter("k_sat", a.sat); m.set_shader_parameter("ice_bias", a.bias); m.set_shader_parameter("top_nrm", a.nrm); m.set_shader_parameter("top_tile", a.tile); m.set_shader_parameter("k_tope", a.e)
	if name in ["ice", "snow", "snowfar", "rock"]:
		m.set_shader_parameter("macro_amt", 0.5); m.set_shader_parameter("tint", Vector3.ONE); m.set_shader_parameter("tri", 3.6)
		if z.name == "ZX": m.set_shader_parameter("snowk", Vector4(0.863, 0.452, 0.226, 0.85 if name != "rock" else 0.0)); m.set_shader_parameter("macro_amt", 0.12 if name != "rock" else 0.5)
		if z.name == "ZS": m.set_shader_parameter("snowk", Vector4(0.12, 0.44, 0.89, 0.62 if name != "rock" else 0.0)); m.set_shader_parameter("macro_amt", 0.12 if name != "rock" else 0.5); m.set_shader_parameter("snowc", Vector4(800.0, 20.0, 58.0, 112.0)); m.set_shader_parameter("snowf", Vector3(0.060, 0.095, 0.185))
		if z.name in ["ZX", "ZS"]: m.set_shader_parameter("arm_tex", tex("res://tex/pbr/snow_02_nor.jpg"))
		m.set_shader_parameter("albedo_tex", tex("res://tex/pbr/rock_face_03_diff.jpg")); m.set_shader_parameter("normal_tex", tex("res://tex/pbr/rock_face_03_nor.jpg")); m.set_shader_parameter("ice_tex", tex("res://tex/pbr/ice_diff.jpg")); m.set_shader_parameter("snow_tex", tex("res://tex/pbr/snow_02_diff.jpg")); m.set_shader_parameter("ice_bias", 0.46 if not z.name in ["ZX", "ZS"] else 0.62)
	return m
static func glass_mat(name: String, z: Dictionary) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = sh.glass; zone_params(m, z); m.render_priority = 1
	if name == "liq_green": m.set_shader_parameter("glow", Vector3(0.05, 0.42, 0.16)); m.set_shader_parameter("a", 0.42); m.set_shader_parameter("liquid", 1.0)
	elif name == "liq_dead": m.set_shader_parameter("glow", Vector3(0.05, 0.04, 0.015)); m.set_shader_parameter("a", 0.6); m.set_shader_parameter("col", Vector3(0.4, 0.35, 0.2))
	elif name == "pvc": m.set_shader_parameter("dirt", 0.35); m.set_shader_parameter("a", 0.42); m.set_shader_parameter("col", Vector3(0.62, 0.78, 0.70)); m.set_shader_parameter("milk", 0.5)
	elif name == "glass_dirty": m.set_shader_parameter("dirt", 0.9); m.set_shader_parameter("a", 0.3)
	return m
static func decal_mat(texname: String, z: Dictionary) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = sh.decal; zone_params(m, z); m.set_shader_parameter("albedo_tex", tex("res://tex/decals/%s.png" % texname))
	if texname.begins_with("blood") or texname == "scorch": m.set_meta("after", 1)
	if texname in ["water", "oil", "blood_pool"]: m.set_shader_parameter("rough", 0.06 if texname == "water" else 0.18); m.set_shader_parameter("gloss", 1.0)
	return m
static func dyn_mat(name := "", tint := Color(1, 1, 1), rough := 0.6, metal := 0.0) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = sh.dyn_lit; m.set_shader_parameter("noise_tex", noise)
	if name != "": fill(m, name)
	else: m.set_shader_parameter("has_tex", false); m.set_shader_parameter("tint", Vector3(tint.r, tint.g, tint.b)); m.set_shader_parameter("rough_mul", rough); m.set_shader_parameter("metal_add", metal)
	if G.level: zone_params(m, G.level.zcur())
	return m
