class_name Arms extends Node3D
# Живые руки от первого лица: плечо у корпуса, кисть держит оружие, локоть и поворот предплечья считаются каждый кадр.
# Обе руки — одна модель arm.glb; левая — зеркальная. Все цели внутри руки — в «праворуком» пространстве её корня.
const LU := 0.29; const LF := 0.27; const E0 := Vector3(0.003, 0.27, -0.001); const W0 := Vector3(0.003, 0.0, -0.001)
const FN := ["thumb", "index", "middle", "ring", "pinky"]
class Arm:
	var root: Node3D; var sk: Skeleton3D; var part := {}; var id := {}; var rg := {}; var fq := {}; var ft := {}; var loc := {}; var h := Transform3D(); var elbow := Vector3.ZERO; var f := Vector3.UP; var th := 1.3; var w := 0.0; var pv := Vector3.ZERO
	var mats := {}
var a: Array[Arm] = []; var grips := {}; var scene := false; var suited := true
var kl := 0.0; var trg := 0.0; var slide := 0.0; var thr := 0.0; var thr_w := ""; var ges := ""; var gt := 0.0; var gd := 1.0; var kr := 0.0; var shell: Node3D; var hold_open := false; var prev := ""
var poses := {}
static func hb(y: Vector3, x: Vector3) -> Basis: y = y.normalized(); x = (x - y * x.dot(y)).normalized(); return Basis(x, y, x.cross(y)) # y — к предплечью, x — большой палец
func rest_l() -> Transform3D: return Transform3D(hb(Vector3(0.12, -0.55, 0.8), Vector3.UP), Vector3(0.22, -0.62, -0.14))
func _init() -> void:
	name = "arms"; grips = JSON.parse_string(FileAccess.get_file_as_string("res://data/grips.json"))
	for s in 2:
		var r := Arm.new(); r.root = Ent.model("arm", Vector3.ZERO); add_child(r.root); if s: r.root.scale = Vector3(-1, 1, 1)
		r.sk = r.root.find_children("*", "Skeleton3D", true, false)[0]; a.append(r)
		for mi in r.root.find_children("*", "MeshInstance3D", true, false):
			mi.cast_shadow = 0; mi.extra_cull_margin = 4.0; r.part[str(mi.name)] = mi; r.mats[str(mi.name)] = []
			for i in mi.mesh.get_surface_count():
				var q: ShaderMaterial = mi.get_surface_override_material(i); q.set_shader_parameter("vm", 1.0 if not str(mi.name) in ["skin", "shirt"] else 0.6); q.set_shader_parameter("mirror", s == 1); if mi.mesh.surface_get_material(i).resource_name == "en_hand": q.set_shader_parameter("tint", Vector3(0.88, 0.72, 0.62))
				r.mats[str(mi.name)].append(q); if mi.mesh.surface_get_material(i).resource_name == "en_glove": q.set_shader_parameter("tint", Vector3(0.50, 0.51, 0.54))
		for i in r.sk.get_bone_count(): var n := r.sk.get_bone_name(i); r.id[n] = i; r.rg[n] = r.sk.get_bone_global_rest(i)
		for f in FN:
			for i in 3: var n: String = f + str(i + 1); r.fq[n] = Quaternion.IDENTITY; r.ft[n] = Quaternion.IDENTITY; r.loc[n] = [r.sk.get_bone_rest(r.id[n]).basis.get_rotation_quaternion(), r.rg[n].basis.get_rotation_quaternion()]
		r.h = rest_l(); r.root.visible = false
	poses.relax = curl({"index": [20, 26, 14], "middle": [26, 32, 18], "ring": [30, 36, 20], "pinky": [32, 38, 20], "thumb": [10, 12, 14]}); poses.open = curl({"index": [2, 6, 3], "middle": [0, 5, 3], "ring": [2, 6, 3], "pinky": [4, 8, 4], "thumb": [-6, 4, 2]})
	poses.fist = curl({"index": [80, 98, 56], "middle": [82, 100, 56], "ring": [82, 100, 56], "pinky": [80, 98, 52], "thumb": [28, 38, 42]}); poses.slim = curl({"index": [26, 24, 12], "middle": [24, 24, 12], "ring": [26, 26, 14], "pinky": [32, 30, 16], "thumb": [34, 34, 26]}); poses.point = curl({"index": [4, 8, 5], "middle": [70, 92, 50], "ring": [76, 96, 52], "pinky": [76, 94, 50], "thumb": [26, 34, 38]}); poses.pinch = curl({"index": [52, 46, 26], "middle": [56, 50, 28], "ring": [60, 56, 30], "pinky": [62, 60, 30], "thumb": [24, 14, 18]})
	shell = Node3D.new(); add_child(shell); shell.visible = false
	for c in [[0.0098, 0.044, 0.008, "redsheet"], [0.0104, 0.014, -0.021, "copper"]]: var mi := MeshInstance3D.new(); var cy := CylinderMesh.new(); cy.top_radius = c[0]; cy.bottom_radius = c[0]; cy.height = c[1]; cy.radial_segments = 14; cy.rings = 1; mi.mesh = cy; mi.position.y = c[2]; mi.layers = 2; mi.cast_shadow = 0; var m := Mats.dyn_mat(c[3]); m.set_shader_parameter("vm", 1.0); mi.material_override = m; shell.add_child(mi); Ent.reg(mi, [m])
	suit_on(true)
func curl(d: Dictionary) -> Dictionary: # сгибы в градусах -> повороты суставов в координатах покоя
	var r: Arm = a[0]; var o := {}; var add := {"index": -8.0, "middle": -3.0, "ring": 1.0, "pinky": 8.0, "thumb": 0.0}
	for f in d:
		var k := clampf(d[f][0] / 60.0, 0, 1)
		for i in 3: var b: Basis = r.rg[f + str(i + 1)].basis.orthonormalized(); o[f + str(i + 1)] = Quaternion(b.z, deg_to_rad(add[f] * k if i == 0 else 0.0)) * Quaternion(b.x, deg_to_rad(-d[f][i]))
	return o
func suit_on(on: bool) -> void:
	suited = on
	for r in a: r.part.skin.visible = not on; r.part.shirt.visible = not on; r.part.glove.visible = on; r.part.sleeve.visible = on; slide_part(r, "glove", Vector3.ZERO); slide_part(r, "sleeve", Vector3.ZERO)
func slide_part(r: Arm, p: String, v: Vector3) -> void: for m in r.mats[p]: m.set_shader_parameter("slide", v)
func fingers(s: int, d: Dictionary) -> void: for n in d: a[s].ft[n] = d[n]
static func q4(v: Array) -> Quaternion: return Quaternion(v[0], v[1], v[2], v[3])
func grip(w: String, side: String) -> Dictionary:
	var g: Dictionary = grips.get(w, {}).get(side, {}); if g.is_empty() or g.has("T"): return g
	var d: Array = g.D; g.T = Transform3D(Vector3(d[0][0], d[1][0], d[2][0]), Vector3(d[0][1], d[1][1], d[2][1]), Vector3(d[0][2], d[1][2], d[2][2]), Vector3(d[0][3], d[1][3], d[2][3])); var f := {}; var p := {}
	for n in g.f: f[n] = q4(g.f[n])
	for n in g.pull: p[n] = q4(g.pull[n])
	g.f = f; g.pull = p; return g
func solve(r: Arm, dt: float) -> void:
	# локоть: двухзвенная цепь плечо–запястье; плоскость сгиба тянется вниз-наружу и подстраивается, чтобы не ломать запястье
	var H := r.h; var W := H * W0; var S := Vector3(0.20, -0.27, 0.07); var d := W - S; var L := d.length(); var dir := d / maxf(L, 0.001)
	if L > LU + LF - 0.012: L = LU + LF - 0.012; S = W - dir * L
	elif L < 0.10: L = 0.10
	var c := (LU * LU - LF * LF + L * L) / (2.0 * L); var hh := sqrt(maxf(0.0004, LU * LU - c * c)); var want := (W + H.basis.y.normalized() * LF) - (S + dir * c); want -= dir * want.dot(dir); var pole := Vector3(0.42, -1.0, 0.18); pole -= dir * pole.dot(dir)
	var pv := (pole.normalized() + want.normalized() * minf(1.0, want.length() / 0.12) * 0.75); pv = (pv - dir * pv.dot(dir)).normalized()
	if r.pv != Vector3.ZERO and dt > 0.0: pv = r.pv.lerp(pv, 1.0 - exp(-dt * 14.0)); pv = (pv - dir * pv.dot(dir)).normalized() # локоть не дёргается: плоскость сгиба ведём плавно
	r.pv = pv; var E := S + dir * c + pv * hh; r.elbow = E
	var f := (E - W).normalized(); r.f = f; var u := (S - E).normalized(); var F := Basis(Vector3.ZERO, f, pv - f * pv.dot(f)); F.z = F.z.normalized(); F.x = f.cross(F.z); var U := Basis(Vector3.ZERO, u, pv - u * pv.dot(u)); U.z = U.z.normalized(); U.x = u.cross(U.z)
	var hz := H.basis.z; hz = (hz - f * hz.dot(f)).normalized(); var th := atan2(F.z.cross(hz).dot(f), F.z.dot(hz)); if th < -1.6: th += TAU
	var M := Basis(f, th * 0.5) * F; var T := Basis(f, th) * F; var Eb := Basis(F.get_rotation_quaternion().slerp(U.get_rotation_quaternion(), 0.5))
	r.th = th; if G.args.has("twlog"): twl(r, th, H, M, dt)
	put(r, "hand", H); put(r, "twist", Transform3D(T, W - T * W0)); put(r, "mid", Transform3D(M, W - M * W0)); put(r, "fore", Transform3D(F, E - F * E0)); put(r, "elbow", Transform3D(Eb, E - Eb * E0)); put(r, "upper", Transform3D(U, E - U * E0))
	var k := 1.0 - exp(-dt * 16.0)
	for n in r.ft: var q: Quaternion = r.fq[n].slerp(r.ft[n], k); r.fq[n] = q; var l: Array = r.loc[n]; r.sk.set_bone_pose_rotation(r.id[n], l[0] * (l[1].inverse() * q * l[1]))
func put(r: Arm, b: String, D: Transform3D) -> void: var g: Transform3D = D * r.rg[b]; r.sk.set_bone_pose_position(r.id[b], g.origin); r.sk.set_bone_pose_rotation(r.id[b], g.basis.get_rotation_quaternion())
const MIR := Transform3D(Vector3(-1, 0, 0), Vector3(0, 1, 0), Vector3(0, 0, 1), Vector3.ZERO)
static func sst(x: float, y: float, u: float) -> float: return smoothstep(x, y, u)
static func path(u: float, p: Array) -> Vector3: # плавная ломаная [[u, точка], …]
	for i in range(1, p.size()):
		if u <= p[i][0]: return (p[i - 1][1] as Vector3).lerp(p[i][1], smoothstep(p[i - 1][0], p[i][0], u))
	return p[-1][1]
func fire(w: String) -> void: trg = 1.0; if w == "pistol": slide = 1.0
func throw(w: String) -> void:
	if w == "": gesture("throw", 0.62)
	else: thr = 1.0; thr_w = w
func scene_on() -> void: # сцена: оружие спрятано, цели рук задаёт постановщик
	scene = true; prev = ""; shell.visible = false; ges = ""
	for s in 2: a[s].h = rest_l(); tg[s] = rest_l(); a[s].root.visible = true; fingers(s, poses.relax)
func scene_off() -> void: scene = false; kl = 0.0; a[0].root.visible = false; a[1].root.visible = false; a[1].h = rest_l()
var tg := [Transform3D(), Transform3D()]
func to(s: int, p: Vector3, y: Vector3, x: Vector3, pose := "") -> void: tg[s] = Transform3D(hb(y, x), p); if pose != "": fingers(s, poses[pose]) # s: 0 правая, 1 левая (в зеркальных координатах)
func away(s: int) -> void: tg[s] = rest_l()
func tick(dt: float, sp := 8.0) -> void:
	for s in 2: turn(a[s], tg[s], dt, sp); solve(a[s], dt)
func twist(H: Transform3D) -> float: # угол скручивания предплечья, который даст эта поза кисти: −0.4 ладонь к себе … 1.3 большой палец вверх … 3.0 ладонь вниз
	var f := H.basis.y.normalized(); var W := H * W0; var S := Vector3(0.20, -0.27, 0.07); var d := W - S; var L := clampf(d.length(), 0.10, LU + LF - 0.012); var dir := d.normalized(); S = W - dir * L
	var c := (LU * LU - LF * LF + L * L) / (2.0 * L); var hh := sqrt(maxf(0.0004, LU * LU - c * c)); var want := (W + f * LF) - (S + dir * c); want -= dir * want.dot(dir); var pole := Vector3(0.42, -1.0, 0.18); pole -= dir * pole.dot(dir)
	var pv := (pole.normalized() + want.normalized() * minf(1.0, want.length() / 0.12) * 0.75); pv = (pv - dir * pv.dot(dir)).normalized(); f = (S + dir * c + pv * hh - W).normalized()
	var z := (pv - f * pv.dot(f)).normalized(); var hz := H.basis.z; hz = (hz - f * hz.dot(f)).normalized(); var th := atan2(z.cross(hz).dot(f), z.dot(hz)); return th + TAU if th < -1.6 else th
func turn(r: Arm, T: Transform3D, dt: float, sp: float) -> void: # ход кисти к цели: направление и поворот вокруг предплечья порознь; поворот только через «большой палец вверх», как у живой руки, и не быстрее 500°/с
	var k := 1.0 - exp(-dt * sp); var y0 := r.h.basis.y.normalized(); var y1 := T.basis.y.normalized(); var x0 := r.h.basis.x.normalized()
	var q := Quaternion(y0, y1) if y0.dot(y1) > -0.999 else Quaternion.IDENTITY; var x1 := q.inverse() * T.basis.x.normalized(); var al := atan2(x0.cross(x1).dot(y0), x0.dot(x1)); var dth := twist(T) - r.th
	if absf(al) > 1.6 and al * dth < 0.0: al -= signf(al) * TAU # короткий путь вывернул бы предплечье
	var go := clampf(al * sp, -8.7, 8.7); r.w = move_toward(r.w, go, dt * 85.0); var st := r.w * dt
	if absf(st) > absf(al): st = al
	var qk := Quaternion.IDENTITY.slerp(q, k); r.h = Transform3D(hb(qk * y0, qk * (Quaternion(y0, st) * x0)), r.h.origin.lerp(T.origin, k))
func gesture(g: String, d: float) -> void: if ges == "": ges = g; gt = 0.0; gd = d
func gun_pose(w: String, pl: Player) -> Array: # добавка к положению оружия: [сдвиг, поворот]
	var p := Vector3.ZERO; var r := Vector3.ZERO
	if w == "pistol" and pl.reloading > 0: var u: float = 1.0 - pl.reloading / Player.W.pistol.rel; var k := sst(0.0, 0.14, u) * (1.0 - sst(0.84, 1.0, u)); var j := sst(0.60, 0.66, u) * (1.0 - sst(0.66, 0.76, u)); p += Vector3(-0.045, 0.028 + j * 0.018, 0.015) * k; r += Vector3(0.36 + j * 0.10, 0.30, -0.34) * k
	elif w == "rifle" and pl.reloading > 0: var u: float = 1.0 - pl.reloading / Player.W.rifle.rel; var k := sst(0.0, 0.12, u) * (1.0 - sst(0.86, 1.0, u)); var j := sst(0.62, 0.68, u) * (1.0 - sst(0.68, 0.78, u)); p += Vector3(-0.03, 0.045 + j * 0.02, 0.05) * k; r += Vector3(0.26 + j * 0.07, 0.24, -0.42) * k
	elif w == "zev" and pl.charge > 0.0: var q: float = minf(pl.charge, 1.0); p += Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * 0.003 * q + Vector3(0, 0.0, 0.05) * q
	elif w == "shotgun" and kr > 0.0: p += Vector3(-0.03, 0.02, 0.05) * kr; r += Vector3(0.20, 0.16, -0.42) * kr
	if thr > 0.0 and thr_w == w:
		var u := 1.0 - thr; var s1 := sst(0.0, 0.12, u) * (1.0 - sst(0.20, 0.44, u)); var s2 := sst(0.20, 0.46, u) * (1.0 - sst(0.60, 0.98, u))
		if w == "grenade": p += Vector3(-0.10, 0.17, -0.20) * s1 + Vector3(0.03, -0.42, 0.06) * s2; r += Vector3(-0.95, 0.25, 0.15) * s1
		else: p += Vector3(-0.10, -0.02, -0.20) * s1 + Vector3(0.03, -0.40, 0.06) * s2; r += Vector3(-0.35, 0.1, 0.0) * s1
	return [p, r]
func drive(w: String, n: Node3D, pl: Player, dt: float) -> void:
	trg = maxf(0.0, trg - dt * 7.0); thr = maxf(0.0, thr - dt / 0.85); var u := 0.0; if w != prev: prev = w; thr = 0.0; kr = 0.0; hold_open = false
	a[0].root.visible = true; var gr := grip(w, "R"); var gl := grip(w, "L"); a[0].h = n.transform * (gr.T as Transform3D)
	# правая кисть: спуск, раскрытая ладонь после броска
	var fr: Dictionary = gr.f; if thr > 0.42 and thr_w == w: fr = poses.open
	fingers(0, fr); if trg > 0.0 and gr.pull.size() and thr <= 0.0: for k in gr.pull: a[0].ft[k] = (gr.f[k] as Quaternion).slerp(gr.pull[k], minf(1.0, trg * 1.6)); a[0].fq[k] = a[0].fq[k].slerp(a[0].ft[k], 0.6)
	var body: Node3D = n.find_child("body", true, false); if body: body.visible = not (thr > 0.44 and thr_w == w)
	var off := Vector3.ZERO; var lp := {}
	if w == "pistol":
		var sl: Node3D = n.find_child("slide", true, false); var mg: Node3D = n.find_child("mag", true, false); var tr: Node3D = n.find_child("trigger", true, false)
		if pl.mag.pistol <= 0: hold_open = true
		slide = maxf(0.0, slide - dt * 11.0); var so := sin(clampf(slide, 0, 1) * PI) if not hold_open else maxf(slide, 0.92)
		if pl.reloading > 0:
			u = 1.0 - pl.reloading / Player.W.pistol.rel; off = path(u, [[0.0, Vector3.ZERO], [0.10, Vector3(-0.05, -0.05, 0.04)], [0.32, Vector3(-0.13, -0.40, 0.20)], [0.52, Vector3(-0.02, -0.17, 0.05)], [0.62, Vector3(0.0, -0.075, 0.015)], [0.68, Vector3(0.0, 0.004, 0.0)], [0.76, Vector3(0.0, 0.004, 0.0)], [0.80, Vector3(-0.03, 0.05, 0.02)], [0.86, Vector3(-0.02, 0.05, 0.05)], [0.97, Vector3.ZERO]])
			if u > 0.84 and hold_open: hold_open = false; slide = 0.5
			if mg:
				if u < 0.10: mg.position = Vector3.ZERO
				elif u < 0.36: var q := (u - 0.10) * Player.W.pistol.rel; mg.position = Vector3(0, -0.98, 0.2) * (q * 0.25 + 3.2 * q * q)
				else: mg.position = off if u < 0.70 else Vector3.ZERO
				mg.visible = u < 0.30 or u > 0.40
		elif mg: mg.position = Vector3.ZERO; mg.visible = true; if pl.mag.pistol > 0: hold_open = false
		if sl: sl.position.z = so * 0.030
		if tr: tr.position.z = trg * 0.005
	elif w == "rifle":
		var mg: Node3D = n.find_child("mag", true, false); var A := Vector3(-0.004, -0.125, 0.245)
		if pl.reloading > 0:
			u = 1.0 - pl.reloading / Player.W.rifle.rel; off = path(u, [[0.0, Vector3.ZERO], [0.13, A], [0.19, A], [0.35, A + Vector3(-0.10, -0.40, 0.10)], [0.48, A + Vector3(-0.06, -0.36, 0.06)], [0.62, A + Vector3(-0.01, -0.05, 0.0)], [0.68, A], [0.75, A], [1.0, Vector3.ZERO]])
			if mg: mg.position = off - A if u > 0.19 and u < 0.68 else Vector3.ZERO; mg.visible = u < 0.34 or u > 0.46
		elif mg: mg.position = Vector3.ZERO; mg.visible = true
	elif w == "zev":
		var s := 1.0 + 0.012 * sin(Time.get_ticks_msec() * 0.0032) + trg * 0.05 + minf(pl.charge, 1.0) * 0.07
		if body: body.scale = Vector3(s, s, 2.0 - s)
		for m in n.get_meta("mats", []): m.set_shader_parameter("emit_e", 0.5 + 2.4 * pl.ammo.zev / 16.0 + trg * 3.0 + pl.charge * 3.0)
	kr = move_toward(kr, 1.0 if w == "shotgun" and pl.reloading > 0 else 0.0, dt * 6.5); shell.visible = false
	if w == "shotgun" and kr > 0.0:
		u = 1.0 - pl.reloading / Player.W.shotgun.rel if pl.reloading > 0 else 1.0; var pt := path(u, [[0.0, Vector3(-0.05, -0.24, 0.30)], [0.40, Vector3(0.0, -0.062, 0.31)], [0.66, Vector3(0.0, -0.040, 0.262)], [1.0, Vector3(-0.05, -0.24, 0.30)]]); off = pt * smoothstep(0.0, 1.0, kr); lp = poses.pinch
		shell.visible = pl.reloading > 0 and u < 0.66 and kr > 0.5; shell.transform = n.transform * Transform3D(Basis(Vector3.RIGHT, -PI / 2 - 0.12), Vector3(0.0, 0.012, -0.300) + pt)
	# левая рука
	var L: Arm = a[1]; var has := not gl.is_empty(); kl = move_toward(kl, 1.0 if has else 0.0, dt * 4.5); var tl := rest_l()
	if has:
		var pz: Node3D = n.find_child("pump", true, false) if gl.node == "pump" else null; var base := n.transform * (Transform3D(Basis.IDENTITY, off + (pz.position if pz else Vector3.ZERO))); tl = tl.interpolate_with(MIR * base * (gl.T as Transform3D), smoothstep(0.0, 1.0, kl)); fingers(1, gl.f)
		if lp.size() and kr > 0.35: for k in lp: L.ft[k] = (gl.f[k] as Quaternion).slerp(lp[k], 0.55)
	if ges != "":
		gt += dt / gd; var gk := sst(0.0, 0.30, gt) * (1.0 - sst(0.55, 1.0, gt)); var gp := Transform3D(hb(Vector3(0.35, -0.45, 0.8), Vector3(-0.3, 1, 0.1)), Vector3(0.10, -0.10, -0.40)) if ges == "press" else Transform3D(hb(Vector3(0.25, -0.75, 0.55), Vector3(-0.9, 0.3, 0.2)), Vector3(0.13, 0.02, -0.42).lerp(Vector3(0.04, -0.10, -0.52), sst(0.25, 0.6, gt)))
		tl = tl.interpolate_with(gp, gk); if gk > 0.15: fingers(1, poses.point if ges == "press" else (poses.fist if gt < 0.30 else poses.open))
		if gt >= 1.0: ges = ""
	elif not has: fingers(1, poses.relax)
	L.h = tl; L.root.visible = kl > 0.01 or ges != ""
	solve(a[0], dt); if L.root.visible: solve(L, dt)
func idle(dt: float) -> void: # без оружия в руках видны только жесты
	a[0].root.visible = false; kl = 0.0; shell.visible = false; var L: Arm = a[1]; prev = ""
	if ges == "": L.root.visible = false; return
	drive_gesture(dt)
func drive_gesture(dt: float) -> void:
	var L: Arm = a[1]; gt += dt / gd; var gk := sst(0.0, 0.30, gt) * (1.0 - sst(0.55, 1.0, gt)); L.root.visible = true
	L.h = rest_l().interpolate_with(Transform3D(hb(Vector3(0.35, -0.45, 0.8), Vector3(-0.3, 1, 0.1)), Vector3(0.10, -0.10, -0.40)), gk); fingers(1, poses.point); solve(L, dt); if gt >= 1.0: ges = ""

var twp := {}; var twt := 0.0
func twl(r: Arm, th: float, H: Transform3D, M: Basis, dt: float) -> void: # замер скручивания: кадр, рука, угол, поворот кисти и середины предплечья за кадр
	var s := a.find(r); if s == 0: twt += get_process_delta_time()
	if twp.has(s): print("TW %d %.3f %.1f %.1f %.1f %.3f %s" % [s, twt, rad_to_deg(th), rad_to_deg(twp[s][0].get_rotation_quaternion().angle_to(H.basis.get_rotation_quaternion())), rad_to_deg(twp[s][1].get_rotation_quaternion().angle_to(M.get_rotation_quaternion())), dt, G.player.cur + ":" + ges])
	twp[s] = [H.basis, M]
