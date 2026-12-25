class_name Kraken extends Node3D
# «Хозяин полыньи»: щупальца по бортам, голова у носа. Щупальце после удара застревает — бить по присоскам. В конце голову придавливает грузом с крана.
const DECK := 8.0; const SEA := 1.4; const C := Vector3(1200, 8, -134)
var title := "ХОЗЯИН ПОЛЫНЬИ"; var shield := 0.0; var hp_max := 1.0; var hp := 1.0; var dead := false; var alert := true; var kind := "kraken"; var hint := ""
var tents: Array = []; var head: Head; var net: Net; var st := "sleep"; var stt := 0.0; var phase := 0; var cd := 2.0; var TH := 0.0; var HH := 0.0; var live := false; var gone := false; var last := ""; var said := false; var moan := 6.0
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_PAUSABLE; physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; set_meta("h", 0.0); TH = [170.0, 240.0, 310.0][G.diff]; HH = [380.0, 540.0, 700.0][G.diff]; if G.args.has("krhp"): TH = float(G.args.krhp); HH = TH
	hp_max = TH * 4.0 + HH * 2.0 + TH; hp = hp_max
	for i in 4: var k := Tent.new(); k.kr = self; k.id = i; k.b = Vector3(G.level.marks["tent%d" % i].x, SEA, G.level.marks["tent%d" % i].z); k.n = Vector3(1 if i % 2 == 0 else -1, 0, 0); k.hp = TH; add_child(k); tents.append(k)
	head = Head.new(); head.kr = self; head.hp = HH; add_child(head); net = Net.new(); net.position = G.level.marks.ze_tip; add_child(net)
func go(s: String) -> void: st = s; stt = 0.0; cd = 1.6
func begin() -> void: live = true; phase = 1; go("arms"); for i in 2: tents[i].wake(0.3 + i * 0.9)
func total() -> float: # полоса здоровья: всё, что ещё предстоит
	var v := TH; for k in tents: if not k.reg: v += maxf(0.0, k.hp) if not k.cut else 0.0
	if phase < 2 or st in ["rise", "head"] and phase == 1: v += HH
	if phase <= 2: v += maxf(0.0, head.hp)
	return minf(v, hp_max) if phase < 3 else (0.0 if gone else TH * 0.9)
func act() -> Node: return G.main.act
func _physics_process(dt: float) -> void:
	stt += dt; hp = lerpf(hp, total(), clampf(dt * 8.0, 0, 1)); moan -= dt; if moan < 0 and live and not gone: moan = randf_range(9, 16); Sfx.at("whale", C + Vector3(randf_range(-20, 20), -4, -30), -2, 0.1, 160)
	if not live or G.in_cut or gone: return
	var P: Player = G.player; cd -= dt; push(dt, P)
	match st:
		"arms":
			var A := tents.filter(func(k): return k.up()); hint = "СТРЕЛЯЙТЕ, КОГДА ЩУПАЛЬЦЕ ЗАСТРЯЛО" if stt < 14.0 and phase == 1 else ""
			if A.is_empty() and stt > 4.0: go("rise"); return
			if stt > 3.0: attack(A, 1 if phase == 1 else 2)
		"rise":
			hint = ""; if stt < 0.9: return
			if head.st == "hidden": head.go("rise"); Sfx.at("kraken_roar", head.mouth(), 8, 0.03, 200); G.shake(0.8); if act().has_method("head_up"): act().head_up()
			if stt > 3.2: go("head"); head.go("fight")
		"head":
			hint = "БЕЙТЕ В ПАСТЬ"; if head.hp <= 0.0: go("dive"); head.go("dive"); Sfx.at("kraken_pain", head.mouth(), 8, 0.03, 200); G.hud.hitmark(true); G.stats.kills += 1
		"dive":
			hint = ""; if stt > 2.4:
				phase += 1; if phase == 2: head.hp = HH; go("arms"); tents[2].wake(0.2); tents[3].wake(1.0); act().save_mid(); act().brood(1)
				else: go("clamp"); head.go("clamp")
		"clamp":
			hint = "СБРОСЬТЕ ГРУЗ С КРАНА"; if stt > 1.2 and not said: said = true; act().clamped(); for i in [1, 2]: tents[i].regrow(1.5 + i)
			if stt > 4.0: attack(tents.filter(func(k): return k.up()), 1)
			if fmod(stt, 15.0) < dt and stt > 5.0: act().brood(0)
func attack(A: Array, mx: int) -> void: # бьёт ближнее свободное щупальце; одновременно не больше mx
	if cd > 0 or G.player.dead: return
	if A.filter(func(k): return k.st in ["wind", "slam", "swind", "sweep"]).size() >= mx: return
	var R := A.filter(func(k): return k.st == "idle" and k.stt > 0.8); if R.is_empty(): return
	var p := G.player.global_position; R.sort_custom(func(a, b): return a.b.distance_to(p) + (6.0 if str(a.id) == last else 0.0) < b.b.distance_to(p) + (6.0 if str(b.id) == last else 0.0)); var k: Tent = R[0]; last = str(k.id); var d := Vector2(k.b.x - p.x, k.b.z - p.z).length()
	k.attack("swind" if phase >= 2 and randf() < 0.34 and d < 13.0 or phase == 1 and randf() < 0.16 and stt > 14.0 and d < 12.0 else "wind"); cd = [2.6, 1.9, 1.4][G.diff] * (1.0 if phase == 1 else 0.8)
func push(dt: float, P: Player) -> void: # сквозь щупальце пройти нельзя
	if P.dead: return
	var o := P.global_position + Vector3.UP * 0.85
	for k in tents:
		if not k.solid(): continue
		var q: Array = k.near(o); if q[0] < q[2] + 0.36: var v: Vector3 = o - q[1]; v.y = 0; v = v.normalized() if v.length() > 0.02 else -k.n; P.move_and_collide(v * minf(q[2] + 0.38 - q[0], 9.0 * dt))
func reset() -> void: # новая попытка: сделанное засчитано
	cd = 4.0; for k in tents: if k.up(): k.hp = maxf(k.hp, k.hp0() * 0.6); k.go("idle"); k.cd = 2.0
	if st == "head": head.hp = maxf(head.hp, HH * 0.5); head.cd = 3.0
func crush() -> void: # груз упал на голову
	if gone: return
	gone = true; dead = true; hint = ""; head.go("die"); Sfx.at("kraken_die", head.mouth(), 10, 0.0, 250); for k in tents: if k.st != "hidden": k.die()
	G.stats.kills += 1; G.hud.hitmark(true); act().kraken_dead()
static func splash(p: Vector3, k := 1.0) -> void:
	Sfx.at("splash", p, 5, 0.12, 110); Fx.parts(p, Vector3.UP, {"n": int(50 * k), "life": 1.5, "v0": 4.0, "v1": 14.0 * k, "spread": 26.0, "r": 1.3 * k, "size": 0.09, "stretch": 3.0, "gc": [Color(0.62, 0.80, 1, 0.9), Color(0.45, 0.62, 1, 0)]}); Fx.parts(p, Vector3.UP, {"n": 12, "life": 1.9, "v0": 2.0, "v1": 7.0 * k, "spread": 36.0, "r": 1.2 * k, "g": -3.0, "size": 2.0 * k, "smoke": true, "sc": [0.4, 1.8], "gc": [Color(0.62, 0.74, 0.92, 0.40), Color(0.5, 0.62, 0.85, 0)]})
# ---- щупальце ----
class Seg extends AnimatableBody3D:
	var own: Node3D; var i := 0
	func hurt(a: float, p: Vector3, dir: Vector3, src := "") -> void: own.wound(a, p, dir, src)
class Tent extends Node3D:
	const L := 22.0; const NB := 20; const SG := L / 19.0; const TOP := 2.18 # половина дуги панциря, рад
	static var mesh: ArrayMesh
	var kr: Kraken; var id := 0; var b := Vector3.ZERO; var n := Vector3.RIGHT; var hp := 100.0; var cut := false; var reg := false; var st := "hidden"; var stt := 0.0; var cd := 0.0; var t := randf() * 9.0; var sk: Skeleton3D; var mi: MeshInstance3D; var mats: Array = []; var segs: Array = []; var P: Array = []; var Q: Array = []; var Q0: Array = []; var tgt := Vector3.ZERO; var dh := Vector3.RIGHT; var len := 10.0; var ang := 0.0; var sg := 1.0; var bit := false; var hitv := 0.0; var strip: MeshInstance3D; var glow := 0.0; var gl: OmniLight3D; var area := -1.0; var drip := 0.0; var twitch := 0.0
	static func rad(s: float) -> float: return 0.09 + 0.93 * pow(clampf(s / L, 0.0, 1.0), 0.72) # толщина на расстоянии s от кончика
	func hp0() -> float: return kr.TH * (0.45 if reg else 1.0)
	func up() -> bool: return not cut and st != "hidden"
	func solid() -> bool: return st in ["hold", "lift", "slam"] and P.size() > 0
	func _ready() -> void:
		if mesh == null: mesh = make()
		sk = Skeleton3D.new(); add_child(sk); for i in NB: sk.add_bone("b%d" % i); sk.set_bone_rest(i, Transform3D(Basis.IDENTITY, Vector3(0, i * SG, 0)))
		mi = MeshInstance3D.new(); mi.mesh = mesh; sk.add_child(mi); mi.skin = sk.create_skin_from_rest_transforms(); mi.skeleton = mi.get_path_to(sk); mi.layers = 2; mi.custom_aabb = AABB(Vector3(1170, -8, -165), Vector3(60, 45, 60)); mi.visible = false
		for i in 3: var m := Mats.dyn_mat(["kr_top", "kr_low", "kr_cup"][i]); Mats.zone_params(m, G.level.zones["ZE"]); m.set_shader_parameter("wet", 0.75); m.set_shader_parameter("rim", Vector3(0.035, 0.07, 0.11)); mi.set_surface_override_material(i, m); mats.append(m)
		Ent.reg(self, mats)
		for i in 9: var s := Seg.new(); s.own = self; s.i = 2 + i * 2; s.sync_to_physics = false; s.collision_layer = 0; s.collision_mask = 0; s.set_meta("surf", "flesh"); s.set_meta("h", 0.0); var cs := CollisionShape3D.new(); var c := CapsuleShape3D.new(); c.radius = rad(L - (s.i + 0.5) * SG) * 0.96; c.height = SG * 2.0 + c.radius * 1.6; cs.shape = c; s.add_child(cs); add_child(s); segs.append(s); G.player.add_collision_exception_with(s)
		strip = MeshInstance3D.new(); var q := QuadMesh.new(); q.orientation = PlaneMesh.FACE_Y; q.size = Vector2(2.6, 1.0); strip.mesh = q; var sm: StandardMaterial3D = Fx.add_mat.duplicate(); sm.billboard_mode = BaseMaterial3D.BILLBOARD_DISABLED; sm.vertex_color_use_as_albedo = false; strip.material_override = Fx.hold(sm); strip.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; strip.visible = false; add_child(strip)
		gl = OmniLight3D.new(); gl.light_color = Color(0.2, 0.85, 0.9); gl.omni_range = 9.0; gl.light_energy = 0.0; gl.light_cull_mask = 11; add_child(gl); Q = shape("hidden"); Q0 = Q.duplicate()
	static func make() -> ArrayMesh: # труба с панцирем на спине, мягким брюхом и двумя рядами присосок; кости вдоль Y, спина +Z
		var am := ArrayMesh.new(); var S := []; for i in 3: var s := SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES); S.append(s)
		var sk := func(s: SurfaceTool, y: float) -> void: var f := clampf(y / SG, 0.0, NB - 1.001); var i := int(f); var w := f - i; w = w * w * (3.0 - 2.0 * w); s.set_bones(PackedInt32Array([i, i + 1, 0, 0])); s.set_weights(PackedFloat32Array([1.0 - w, w, 0, 0]))
		var pt := func(a: float, y: float) -> Vector3: var r := rad(L - y); return Vector3(sin(a) * r, y, cos(a) * r * (1.0 if cos(a) > 0 else 0.86))
		var N := 76; var rings: Array = []; for i in N + 1: rings.append(L * (1.0 - pow(1.0 - float(i) / N, 1.25)))
		for part in [[0, -TOP, TOP, 13], [1, TOP, TAU - TOP, 7]]:
			var s: SurfaceTool = S[part[0]]; var K: int = part[3]
			for i in N + 1:
				for j in K + 1:
					var a: float = lerpf(part[1], part[2], float(j) / K); var y: float = rings[i]; var bump := 1.0
					if part[0] == 0: bump = 1.0 + 0.075 * fposmod(y * 1.55, 1.0) * smoothstep(TOP, TOP * 0.6, absf(a)) + 0.05 * smoothstep(TOP * 0.80, TOP * 0.98, absf(a)) # пластины внахлёст и край панциря
					var p: Vector3 = pt.call(a, y); p.x *= bump; p.z *= bump; sk.call(s, y); s.set_normal(Vector3(sin(a), 0.06, cos(a)).normalized()); s.set_uv(Vector2(float(j) / K * (1.0 if part[0] == 0 else 0.62), -y / 2.3)); s.add_vertex(p)
			for i in N:
				for j in K: var o := i * (K + 1) + j; for q in [o, o + 1, o + K + 2, o, o + K + 2, o + K + 1]: s.add_index(q)
			if part[0] == 0: # шипы вдоль хребта
				var cnt := (N + 1) * (K + 1); var y := 3.0
				while y < L - 1.6:
					for sd in [-0.62, 0.0, 0.62]:
						var yy: float = y + absf(sd) * 0.7; var r := rad(L - yy); var c: Vector3 = pt.call(sd, yy) * Vector3(0.96, 1, 0.96); var o := Vector3(sin(sd), 0, cos(sd)); var u := Vector3(cos(sd), 0, -sin(sd)); var hh := r * (0.62 if sd == 0.0 else 0.40); var rr := r * 0.20; var tip := c + o * hh + Vector3.UP * hh * 0.75
						for j in 7: var aa := TAU * j / 6.0; var d := u * cos(aa) + Vector3.UP * sin(aa) * 1.5; sk.call(s, yy); s.set_normal((d + o * 0.4).normalized()); s.set_uv(Vector2(j / 6.0 * 0.3, 0.0)); s.add_vertex(c + d * rr); sk.call(s, yy); s.set_normal((d + o).normalized()); s.set_uv(Vector2(j / 6.0 * 0.3, 0.25)); s.add_vertex(tip)
						for j in 6: for q in [cnt + j * 2, cnt + j * 2 + 2, cnt + j * 2 + 1]: s.add_index(q)
						cnt += 14
					y += 1.05
		var s2: SurfaceTool = S[2]; var c2 := 0; var sy := 0.7
		while sy < 17.5: # присоски: чашка с валиком
			var r := rad(sy); var y := L - sy; for sd in [-0.46, 0.46]:
				var a: float = PI + sd; var c: Vector3 = pt.call(a, y); var o := Vector3(sin(a), 0, cos(a)); var u := Vector3(cos(a), 0, -sin(a)); var R := r * 0.34
				for k in 5:
					var pr: Array = [[0.92, -0.10, 0.9, 0.2], [1.06, 0.30, 0.9, 0.5], [0.80, 0.52, 0.1, 1.0], [0.48, 0.24, -0.8, 0.6], [0.0, 0.10, 0.0, 1.0]][k]
					for j in 11: var aa := TAU * j / 10.0; var d := u * cos(aa) + Vector3.UP * sin(aa); sk.call(s2, y); s2.set_normal((d * pr[2] + o * pr[3]).normalized()); s2.set_uv(Vector2(j / 10.0, k / 4.0)); s2.add_vertex(c + d * R * pr[0] + o * R * pr[1])
				for k in 4: for j in 10: var q := c2 + k * 11 + j; for z in [q, q + 11, q + 12, q, q + 12, q + 1]: s2.add_index(z)
				c2 += 55
			sy += r * 0.74 + 0.10
		for s in S: s.generate_tangents(); s.commit(am)
		return am
	func shape(s: String) -> Array: # четыре точки кривой для состояния
		var U := Vector3.UP; var sd := Vector3(0, 0, 1); var w1 := sin(t * 0.7 + id * 1.9); var w2 := cos(t * 0.53 + id * 2.7)
		match s:
			"hidden": return [b - U * 6.0, b - U * 8.0, b - U * 12.0, b - U * 16.0]
			"wind": return [b - U, b + U * 10.0 - n * 0.6 + sd * w1 * 0.3, b + U * 19.5 - dh * 4.8, b + U * 19.0 + dh * 2.4 + U * sin(stt * 21.0) * 0.12]
			"slam", "hold": return [b - U, b + U * 11.4 - n * 0.3, Vector3(b.x, DECK + 1.15, b.z) + dh * 3.4, Vector3(b.x, DECK + 0.1, b.z) + dh * len]
			"swind", "sweep": var d := n.rotated(U, ang); return [b - U, b + U * 11.0 - n * 0.4, Vector3(b.x, DECK + 1.3, b.z) + d * 3.6, Vector3(b.x, DECK + 0.32, b.z) + d * 12.6]
			"dead": var k := smoothstep(0.0, 2.6, stt); return [b - U * (1.0 + 9.0 * k), b + U * (9.0 - 13.0 * k) - n * 2.5 * k, b + U * (12.0 - 19.0 * k) - n * 3.0 * k + sd * sin(stt * 9.0) * 1.6 * (1.0 - k), b + U * (9.0 - 19.0 * k) + n * (6.0 - 8.0 * k) + sd * cos(stt * 11.0) * 3.0 * (1.0 - k)]
			"grip": return [b - U, b + U * 9.8 - n * 0.4, Vector3(b.x, DECK + 2.4, b.z) + n * 1.4 + sd * w1 * 0.3, Vector3(b.x, DECK + 0.2, b.z) + n * 4.2 + sd * w1 * 0.5]
		return [b - U, b + U * 9.0 - n * 1.2 + sd * w1 * 0.8, b + U * (17.0 + w1) + n * (0.4 + w2 * 1.3) + sd * w1 * 2.4, b + U * (14.0 + w2 * 1.5) + n * (6.2 + w2 * 1.2) + sd * (w1 * 3.4 + 1.2 * sin(t * 1.7))]
	func go(s: String) -> void: st = s; stt = 0.0; Q0 = Q.duplicate(); bit = false
	func wake(d: float) -> void: get_tree().create_timer(d, false).timeout.connect(func(): if is_instance_valid(self) and st == "hidden": rise())
	func rise() -> void: go("rise"); mi.visible = true; Kraken.splash(b, 1.4); G.shake(0.4, b + Vector3.UP * 7.0); for s in segs: s.collision_layer = 4; s.add_to_group("hurt")
	func regrow(d: float) -> void:
		cut = false; reg = true; hp = hp0(); st = "hidden"; wake(d)
		for m in mats: m.set_shader_parameter("dissolve", 0.0); m.set_shader_parameter("blood", Vector3.ZERO)
	func attack(s: String) -> void:
		var p := G.player.global_position + Vector3(G.player.velocity.x, 0, G.player.velocity.z) * 0.35; aim(p); go(s); Sfx.at("tent_slam_1", b + Vector3.UP * 12.0, -12, 0.25, 60); Sfx.at("whale", b + Vector3.UP * 14.0, -4, 0.35, 80)
		if s == "swind": sg = 1.0 if randf() < 0.5 else -1.0; ang = -sg * 1.05
	func aim(p: Vector3) -> void: var v := Vector3(p.x - b.x, 0, p.z - b.z); if v.dot(n) < 1.2: v += n * (1.2 - v.dot(n)); var a := clampf(n.signed_angle_to(v.normalized(), Vector3.UP), -1.15, 1.15); dh = n.rotated(Vector3.UP, a); len = clampf(v.length() + 2.2, 6.5, 13.6); tgt = p
	func near(o: Vector3) -> Array: # [расстояние, точка, толщина]
		var bd := 1e9; var bp := b; var br := 0.1
		for i in range(6, NB - 1): var q := Geometry3D.get_closest_point_to_segment(o, P[i], P[i + 1]); var d := q.distance_to(o); if d < bd: bd = d; bp = q; br = rad(L - (i + 0.5) * SG)
		return [bd, bp, br]
	func wound(a: float, p: Vector3, dir: Vector3, src: String) -> void:
		if cut or st in ["hidden", "dead"] or Enemy.D.has(src): return
		if src in ["blast", "acid", "arc"]: # один взрыв — один раз, сколько бы звеньев ни задел
			var now := Time.get_ticks_msec() * 0.001
			if now - area < 0.05: return
			area = now
		var open := st in ["hold", "lift"]; hp -= a * (1.0 if open else 0.28); hitv = 1.0 if open else 0.45; twitch = minf(1.0, twitch + 0.4); G.hud.hitmark(false); if src != "arc": Fx.blood(p, -dir, true, 1.3 if open else 0.5)
		if not open: Sfx.at("flesh_hit", p, -4, 0.2, 40)
		if hp <= 0.0: G.stats.kills += 1; G.hud.hitmark(true); die()
	func die() -> void:
		if cut: return
		cut = true; go("dead"); Sfx.at("kraken_pain", b + Vector3.UP * 10.0, 6, 0.08, 160); strip.visible = false; for s in segs: s.collision_layer = 0; s.remove_from_group("hurt")
		if P.size(): for i in [10, 13, 16]: Fx.splat(P[i], n, true, 1.6); Fx.gore(P[i], Vector3.UP, true, 5, 4.0)
		for m in mats: m.set_shader_parameter("blood", Vector3(0.20, 0.24, 0.02))
		if kr.live and not kr.gone: G.main.drop(["medkit", "ammo_rifle", "cells", "medkit"][id], Vector3(b.x, DECK + 0.3, b.z) + n * 3.4)
	func strike() -> void: # удар по палубе
		var e := Vector3(b.x, DECK + 0.05, b.z) + dh * len; var m := Vector3(b.x, DECK + 0.05, b.z) + dh * (len * 0.6); Sfx.at("tent_slam_%d" % randi_range(1, 2), m, 8, 0.08, 110); Sfx.at("clang", m, 2, 0.2, 90); G.shake(1.1, m); Fx.ring(e, 3.6, Color(0.5, 0.9, 1.0, 0.5), 0.45)
		for i in 5: var q := Vector3(b.x, DECK + 0.1, b.z) + dh * lerpf(3.0, len, i / 4.0); Fx.parts(q, Vector3.UP, {"n": 9, "life": 1.3, "v0": 1.5, "v1": 5.0, "spread": 84.0, "size": 1.1, "g": -0.8, "damp": 2.0, "smoke": true, "sc": [0.4, 1.8], "gc": [Color(0.62, 0.72, 0.9, 0.36), Color(0.5, 0.6, 0.8, 0)]}); Fx.parts(q, Vector3.UP, {"n": 14, "life": 0.8, "v0": 2.0, "v1": 7.0, "spread": 75.0, "size": 0.06, "stretch": 3.0, "gc": [Color(0.7, 0.85, 1, 0.9), Color(0.5, 0.7, 1, 0)]})
		var P0: Player = G.player; var o := P0.global_position + Vector3.UP * 0.5; var s0 := Vector3(b.x, DECK + 0.4, b.z) + n; var c := Geometry3D.get_closest_point_to_segment(o, s0, e); var d := Vector2(c.x - o.x, c.z - o.z).length()
		if d < 1.35 and o.y < DECK + 2.0: hit(P0, c, 30.0, 7.0)
		elif d < 3.4: P0.velocity.y = maxf(P0.velocity.y, 2.6)
		for x in get_tree().get_nodes_in_group("enemy"): if not x.dead and Geometry3D.get_closest_point_to_segment(x.global_position, s0, e).distance_to(x.global_position) < 1.5: x.hurt(90.0, x.global_position + Vector3.UP * 0.4, Vector3.UP, "blast")
		for x in get_tree().get_nodes_in_group("hurt"): if (x is Ent.Crate or x is Ent.Barrel) and Geometry3D.get_closest_point_to_segment(x.global_position, s0, e).distance_to(x.global_position) < 1.5: x.hurt(200.0, x.global_position + Vector3.UP * 0.4, Vector3.UP, "blast")
	func hit(pl: Player, c: Vector3, dmg: float, k: float) -> void: var v := pl.global_position - c; v.y = 0; v = v.normalized() if v.length() > 0.05 else dh.cross(Vector3.UP); pl.hurt(dmg * G.dmg_mul(), c, v, "tent"); pl.velocity += v * k + Vector3.UP * 4.0; Sfx.at("flesh_hit", c, 4)
	func _process(dt: float) -> void:
		if st == "hidden" or G.paused: return
		t += dt; stt += dt; cd -= dt; hitv = maxf(0.0, hitv - dt * 6.0); twitch = maxf(0.0, twitch - dt * 1.6); var g := shape(st)
		match st:
			"rise":
				var k := smoothstep(0.0, 1.5, stt); g = shape("idle")
				for i in 4: Q[i] = Q0[i].lerp(g[i], clampf(k * (1.35 - i * 0.1), 0, 1))
				if stt > 1.5: go("idle"); cd = 1.0
			"wind":
				ease_to(g, dt, 3.6); if stt < 0.62 and not G.player.dead: aim(G.player.global_position + Vector3(G.player.velocity.x, 0, G.player.velocity.z) * 0.30)
				if stt > [1.35, 1.12, 0.95][G.diff]: go("slam")
			"slam":
				for i in 4: var k: float = clampf(stt / 0.27 - [0.0, 0.0, 0.05, 0.16][i], 0.0, 1.0 - [0.0, 0.0, 0.05, 0.16][i]) / (1.0 - [0.0, 0.0, 0.05, 0.16][i]); Q[i] = Q0[i].lerp(g[i], k * k) + dh * sin(k * PI) * (2.0 if i > 1 else 0.0)
				if stt > 0.27: go("hold"); strike()
			"hold":
				ease_to(g, dt, 20.0); Q[2].y += absf(sin(stt * 7.0)) * 0.22 * (0.4 + twitch); Q[3] += dh.cross(Vector3.UP) * sin(stt * 13.0) * 0.16 * twitch
				if stt > [3.8, 3.1, 2.4][G.diff]: go("lift")
			"lift": ease_to(shape("idle"), dt, 2.2); if stt > 1.1: go("idle")
			"swind": ease_to(g, dt, 3.4); if stt > [1.4, 1.15, 1.0][G.diff]: go("sweep"); Sfx.at("throw", b + Vector3.UP * 8.0, 6, 0.3, 70)
			"sweep":
				ang += sg * dt * 1.5; ease_to(shape("sweep"), dt, 14.0); var o := G.player.global_position; if not bit and not G.player.dead and P.size() and not G.in_cut: var q := near(o + Vector3.UP * 0.35); if q[0] < q[2] + 0.42 and o.y < q[1].y + q[2] * 0.75: bit = true; hit(G.player, q[1], 20.0, 8.0)
				if randf() < dt * 30.0 and P.size(): Fx.parts(P[randi_range(12, 18)], Vector3.UP, {"n": 4, "life": 0.6, "v0": 1.0, "v1": 4.0, "spread": 60.0, "size": 0.06, "stretch": 3.0, "gc": [Color(0.7, 0.85, 1, 0.9), Color(0.5, 0.7, 1, 0)]})
				if absf(ang) > 1.15 and signf(ang) == sg: go("lift")
			"dead":
				Q = g; if stt > 2.9: st = "hidden"; mi.visible = false; Kraken.splash(b, 1.0); return
			_: ease_to(g, dt, 2.4)
		pose(); fx(dt)
	func ease_to(g: Array, dt: float, k: float) -> void: for i in 4: Q[i] = Q[i].lerp(g[i], 1.0 - exp(-dt * k * (1.0 if i < 3 else 0.8)))
	func pose() -> void: # точки костей по кривой от кончика к основанию, рамка в плоскости изгиба
		var S := 44; var pt := PackedVector3Array(); var ac := PackedFloat32Array(); var a: Vector3 = Q[3]; pt.append(a); ac.append(0.0)
		for i in range(1, S + 1): var u := 1.0 - float(i) / S; var p: Vector3 = Q[0].bezier_interpolate(Q[1], Q[2], Q[3], u); ac.append(ac[i - 1] + p.distance_to(a)); pt.append(p); a = p
		P.resize(NB); var j := 1; var R: float = ac[S]; var down: Vector3 = (pt[S] - pt[S - 1]).normalized()
		for i in NB:
			var s := i * SG
			if s >= R: P[NB - 1 - i] = pt[S] + down * (s - R)
			else:
				while j < S and ac[j] < s: j += 1
				P[NB - 1 - i] = pt[j - 1].lerp(pt[j], (s - ac[j - 1]) / maxf(ac[j] - ac[j - 1], 0.0001))
		var fl := st in ["slam", "hold", "sweep", "swind", "lift", "grip"]
		if fl: for i in range(4, NB): var r := rad(L - i * SG) * 0.84; var q: Vector3 = P[i]; if (q.x - b.x) * n.x > 1.0 and q.y < DECK + r and q.y > DECK - 3.0: P[i].y = DECK + r
		var pd: Vector3 = Vector3(Q[3].x - b.x, 0, Q[3].z - b.z); pd = pd.normalized() if pd.length() > 0.8 and pd.dot(n) > 0.0 else n; var lat := pd.cross(Vector3.UP)
		for i in NB:
			var y: Vector3 = (P[mini(i + 1, NB - 1)] - P[maxi(i - 1, 0)]).normalized(); var z := lat.cross(y).normalized(); var x := y.cross(z); var q := Basis(x, y, z).get_rotation_quaternion(); sk.set_bone_pose_position(i, P[i]); sk.set_bone_pose_rotation(i, q)
	func fx(dt: float) -> void:
		var want := 1.0 if st == "hold" else (0.75 * smoothstep(0.1, 0.9, stt) if st in ["wind", "swind"] else (0.5 if st in ["slam", "sweep"] else 0.12)); glow = lerpf(glow, want, clampf(dt * 7.0, 0, 1)); var k := glow * (0.8 + 0.2 * sin(t * (17.0 if st == "hold" else 3.0)))
		mats[2].set_shader_parameter("emit", Vector3(0.10, 0.85, 0.95) * k * 2.6); mats[1].set_shader_parameter("emit", Vector3(0.02, 0.16, 0.18) * k); for m in mats: m.set_shader_parameter("hit", hitv * 0.35)
		gl.light_energy = k * 2.2; gl.global_position = P[13] - (sk.get_bone_pose_rotation(13) * Vector3(0, 0, 1)) * 1.2 + (Vector3.UP * 1.4 if st == "hold" else Vector3.ZERO)
		var sh := st in ["wind", "swind"]; strip.visible = sh
		if sh: # свет присосок ложится туда, куда ударит
			var d := dh if st == "wind" else n; var l := len if st == "wind" else 12.0; var w := 2.6 if st == "wind" else 15.0; strip.global_transform = Transform3D(Basis(d.cross(Vector3.UP), Vector3.UP, -d), Vector3(b.x, DECK + 0.07, b.z) + d * (l * 0.5 + 0.6)); strip.scale = Vector3(w / 2.6, 1.0, l * 1.15); var e := smoothstep(0.0, 0.8, stt); strip.material_override.albedo_color = Color(0.10, 0.75, 0.85, (0.55 if st == "wind" else 0.26) * e * (0.85 + 0.15 * sin(stt * 30.0)))
		drip -= dt; if drip < 0 and st in ["idle", "wind", "rise"]: drip = 0.16; Fx.parts(P[randi_range(9, 18)], Vector3.DOWN, {"n": 3, "life": 1.2, "v0": 0.2, "v1": 1.0, "spread": 20.0, "size": 0.05, "stretch": 2.0, "r": 0.4, "gc": [Color(0.6, 0.78, 1, 0.7), Color(0.5, 0.7, 1, 0)]})
	func _physics_process(_dt: float) -> void:
		if P.is_empty() or st == "hidden" or cut: return
		for s in segs:
			var a: Vector3 = P[s.i]; var c: Vector3 = P[mini(s.i + 2, NB - 1)] if s.i + 2 < NB else P[NB - 1]; var y := (c - a).normalized(); if y.length() < 0.5: continue
			var x := y.cross(Vector3.UP if absf(y.y) < 0.9 else Vector3.RIGHT).normalized(); s.global_transform = Transform3D(Basis(x, y, x.cross(y)), (a + c) * 0.5)
# ---- голова ----
class Head extends Node3D:
	const S0 := Vector3(1200, 4.6, -165.5); const S1 := Vector3(1199.6, 5.2, -161.2); const H := 11.5
	var kr: Kraken; var hp := 100.0; var st := "hidden"; var stt := 0.0; var cd := 2.0; var t := 0.0; var g: Rig.R; var core: Seg; var hull: Seg; var hitv := 0.0; var open := 0.0; var k := 0.0; var yaw := 0.0; var shots := 0; var act := ""; var gl: OmniLight3D; var orb: MeshInstance3D; var om: StandardMaterial3D; var jaws: Array = []; var recoil := 0.0; var cl := 0.0; var die_t := 0.0; var piv: Node3D; var area := -1.0; var neck: MeshInstance3D
	func _ready() -> void:
		piv = Node3D.new(); add_child(piv); g = Rig.from_glb("kraken", S0)
		if g:
			piv.add_child(g); if g.ap: g.ap.stop(); g.ap = null
			g.set_all("wet", 0.6); g.set_all("rim", Vector3(0.04, 0.09, 0.14)); if g.skel: for q in ["jaw_U", "jaw_D", "jaw_L", "jaw_R"]: jaws.append(g.skel.find_bone(q))
		neck = MeshInstance3D.new(); var c := CylinderMesh.new(); c.top_radius = 2.9; c.bottom_radius = 3.5; c.height = 11.0; c.radial_segments = 28; c.rings = 8; c.cap_top = false; neck.mesh = c; var nm := Mats.dyn_mat("kr_top"); Mats.zone_params(nm, G.level.zones["ZE"]); nm.set_shader_parameter("wet", 0.7); neck.material_override = nm; neck.layers = 2; piv.add_child(neck); neck.position = Vector3(0, -4.4, 0.5); Ent.reg(neck, [nm])
		orb = MeshInstance3D.new(); var sm := SphereMesh.new(); sm.radius = 0.72; sm.height = 1.44; orb.mesh = sm; om = StandardMaterial3D.new(); om.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; orb.material_override = Fx.hold(om); piv.add_child(orb); orb.position = MOUTH - Vector3(0, 0, -0.9)
		gl = OmniLight3D.new(); gl.light_color = Color(0.25, 0.9, 1.0); gl.omni_range = 26.0; gl.light_cull_mask = 11; piv.add_child(gl); gl.position = MOUTH + Vector3(0, 0.4, -3.4)
		core = body(1.25, 2.5, MOUTH + Vector3(0, 0, -0.2), 1.0); hull = body(2.7, 10.0, Vector3(0, 4.6, 1.2), 0.10); global_position = S0 - Vector3.UP * 16.0; visible = false
	const MOUTH := Vector3(0, 6.35, -3.0)
	func body(r: float, h: float, p: Vector3, w: float) -> Seg:
		var s := Seg.new(); s.own = self; s.sync_to_physics = false; s.collision_layer = 0; s.collision_mask = 0; s.set_meta("surf", "flesh"); s.set_meta("h", 0.0); s.set_meta("w", w); s.i = int(w * 10.0); var cs := CollisionShape3D.new(); var c := CapsuleShape3D.new(); c.radius = r; c.height = h; cs.shape = c; s.add_child(cs); piv.add_child(s); s.position = p; return s
	func mouth() -> Vector3: return piv.global_transform * MOUTH
	func go(s: String) -> void:
		st = s; stt = 0.0; act = ""; cd = 1.4; if s == "rise": visible = true; Kraken.splash(Vector3(S0.x, SEA, S0.z), 3.0); for q in [core, hull]: q.collision_layer = 4; q.add_to_group("hurt")
		if s == "dive": for q in [core, hull]: q.collision_layer = 0; q.remove_from_group("hurt")
		if s == "clamp": visible = true; Kraken.splash(Vector3(S0.x, SEA, S0.z), 3.0); for q in [core, hull]: q.collision_layer = 4
	func wound(a: float, p: Vector3, dir: Vector3, src: String) -> void:
		if st != "fight" or Enemy.D.has(src): return
		if src in ["blast", "acid", "arc"]:
			var now := Time.get_ticks_msec() * 0.001
			if now - area < 0.05: return
			area = now
		var w := 1.0 if p.distance_to(mouth()) < 2.3 else 0.12; if src == "acid": w *= 0.6
		hp -= a * w; hitv = 1.0 if w > 0.5 else 0.3; G.hud.hitmark(false); recoil = minf(1.0, recoil + a * 0.006 * w); if w > 0.5: Fx.blood(p, -dir, true, 1.6)
		else: Fx.parts(p, -dir, {"n": 6, "life": 0.35, "v0": 2.0, "v1": 6.0, "spread": 50.0, "size": 0.04, "stretch": 3.0}); Sfx.at("hit_rock", p, -4, 0.2, 50)
	func _process(dt: float) -> void:
		if st == "hidden" or G.paused: return
		t += dt; stt += dt; hitv = maxf(0.0, hitv - dt * 6.0); recoil = maxf(0.0, recoil - dt * 1.2); var P: Player = G.player; var wo := 0.35 + 0.15 * sin(t * 1.4)
		match st:
			"rise": k = smoothstep(0.0, 2.2, stt); wo = 1.0 if stt > 0.8 else 0.1
			"fight": k = 1.0; if not G.in_cut: fight(dt, P); wo = 1.0 if act != "" else wo
			"dive": k = 1.0 - smoothstep(0.2, 2.0, stt); wo = 0.9; if k <= 0.0: st = "hidden"; visible = false; Kraken.splash(Vector3(S0.x, SEA, S0.z), 2.2); return
			"clamp": k = smoothstep(0.0, 0.7, stt); cl = smoothstep(0.6, 1.15, stt); wo = 0.5 + 0.5 * absf(sin(t * 1.9)); if stt > 1.15 and stt - dt <= 1.15: G.shake(1.6); Sfx.at("tent_slam_2", mouth(), 10, 0.0, 160); Sfx.at("groan", mouth(), 8, 0.0, 160); for i in 6: Fx.parts(Vector3(1196 + i * 1.4, DECK + 0.2, -152.5), Vector3.UP, {"n": 16, "life": 1.0, "v0": 2.0, "v1": 9.0, "spread": 60.0, "size": 0.06, "stretch": 4.0})
			"die": die_t += dt; wo = 1.0 if stt < 1.4 else 0.3; k = 1.0 - smoothstep(1.6, 5.0, stt); cl = 1.0 - 0.3 * smoothstep(1.4, 4.0, stt); if stt > 5.2: visible = false; st = "hidden"; return
		open = lerpf(open, wo, clampf(dt * (7.0 if act != "" else 3.0), 0, 1)); var to := P.global_position - S0; yaw = lerpf(yaw, clampf(atan2(-to.x, -to.z) - PI if atan2(-to.x, -to.z) > 0 else atan2(-to.x, -to.z) + PI, -0.5, 0.5) if cl < 0.1 else 0.0, clampf(dt * 1.4, 0, 1))
		var o := (S0 - Vector3.UP * 16.0 * (1.0 - k)).lerp(S1 - Vector3.UP * 16.0 * (1.0 - k), cl) + Vector3(sin(t * 0.6) * 0.8 * (1.0 - cl), sin(t * 0.9) * 0.5 * (1.0 - cl), recoil * -1.6)
		piv.global_transform = Transform3D(Basis.from_euler(Vector3(-0.10 - 0.86 * cl + recoil * 0.25 + 0.03 * sin(t * 1.1) - (0.18 * sin(minf(stt, 1.0) * PI) if act == "" and st == "fight" else 0.0) * 0.0, PI + yaw, 0.05 * sin(t * 0.7))), o)
		if st == "die": piv.position += Vector3(sin(t * 31.0), cos(t * 27.0), 0) * 0.10 * (1.0 - smoothstep(1.5, 3.0, stt))
		jaw(); var e := (1.4 + 0.5 * sin(t * 5.0) + (2.2 if act != "" else 0.0) + hitv * 1.5) * (1.0 if st != "die" else maxf(0.0, 1.6 - stt)); om.albedo_color = Color(0.12, 0.8, 0.95) * (0.5 + e * 0.45); orb.scale = Vector3.ONE * (0.55 + 0.5 * open + 0.04 * sin(t * 13.0)); gl.light_energy = e * 1.1 * open + 0.4; if g: g.set_all("emit_e", 1.0 + e); g.set_all("hit", hitv * 0.3)
	func jaw() -> void: # лепестки пасти
		if jaws.is_empty(): return
		var a := (1.0 - open) * 0.62
		for i in 4: if jaws[i] >= 0: var R := g.skel.get_bone_rest(jaws[i]); g.skel.set_bone_pose_rotation(jaws[i], R.basis.get_rotation_quaternion() * Quaternion((g.skel.get_bone_global_rest(jaws[i]).basis.inverse() * [Vector3.LEFT, Vector3.RIGHT, Vector3.DOWN, Vector3.UP][i]).normalized(), a * [0.6, 1.0, 1.0, 1.0][i]))
	func fight(dt: float, P: Player) -> void:
		cd -= dt
		if act == "volley": # комья кислоты навесом
			var i := int((stt - 0.75) / 0.2); if stt > 0.75 and i != int((stt - 0.75 - dt) / 0.2) and shots > 0:
				shots -= 1; var o := mouth() + piv.global_basis * Vector3(0, 0, -1.6); var q := P.global_position + Vector3.UP * 0.4 + Vector3(P.velocity.x, 0, P.velocity.z) * randf_range(0.2, 1.0) + Vector3(randf_range(-2.6, 2.6), 0, randf_range(-2.6, 2.6)); var T := clampf(o.distance_to(q) / 17.0, 0.9, 2.4); G.main.acid(o, (q - o) / T + Vector3.UP * 4.5 * T, 15.0); Sfx.at("spit", o, 6, 0.12, 120); Fx.flash(o, Color(0.4, 1, 0.5), 5, 12, 0.12)
			if shots <= 0 and stt > 1.6: act = ""; cd = [3.2, 2.4, 1.8][G.diff]
		elif act == "fan": # веер по прямой: прятаться за надстройкой лебёдок
			if stt > 0.9 and shots > 0:
				var n := shots; shots = 0; var o := mouth() + piv.global_basis * Vector3(0, 0, -1.6); var d := (P.global_position + Vector3.UP * 0.9 - o).normalized(); for i in n: G.main.void_orb(o, d.rotated(Vector3.UP, (i - (n - 1) * 0.5) * 0.14) * 15.0, 13.0)
				Sfx.at("boss_shot", o, 8, 0.05, 140); Fx.flash(o, Color(0.4, 0.8, 1), 8, 20, 0.2)
			if stt > 1.7: act = ""; cd = [2.8, 2.2, 1.6][G.diff]
		elif cd <= 0 and not P.dead:
			stt = 0.0; act = "volley" if randf() < 0.6 else "fan"; shots = (4 + kr.phase * 2) if act == "volley" else 5 + kr.phase; Sfx.at("boss_charge", mouth(), 4, 0.1, 140); if randf() < 0.3: kr.act().brood(0)
# ---- груз на стреле ----
class Net extends Node3D: # сетка с кристаллами: висит над носом, пока не нажмут пульт
	var v := 0.0; var off := false; var t := 0.0; var bag: Node3D; var rope: MeshInstance3D; var mat: ShaderMaterial; var gl: OmniLight3D; var y := -5.2; var done := false
	func _ready() -> void:
		mat = ShaderMaterial.new(); mat.shader = load("res://shaders/gem.gdshader"); mat.set_shader_parameter("noise_tex", Mats.noise); mat.set_shader_parameter("emit", Vector3(0.10, 0.75, 1.15)); bag = Node3D.new(); add_child(bag); var m := Ent.mat_in("rubber", Vector3(1200, 9, -130)); var r := RandomNumberGenerator.new(); r.seed = 7
		for i in 17: var q := Ent.Lock.gem(r.randf_range(0.17, 0.34), r.randf_range(1.1, 2.4), mat); var a := r.randf() * TAU; var d := sqrt(r.randf()) * 0.85; q.position = Vector3(cos(a) * d, r.randf_range(-0.7, 0.7), sin(a) * d); q.rotation = Vector3(r.randf_range(-0.6, 0.6), r.randf() * TAU, r.randf_range(-0.6, 0.6)); bag.add_child(q)
		for i in 10: # сетка: меридианы и пояса
			var a := TAU * i / 10.0; var pr := Vector3(0, 1.95, 0); for k in range(1, 8): var u := k / 7.0; var rr := sin(u * PI * 0.92 + 0.12) * 1.32; var p := Vector3(cos(a) * rr, 1.95 - u * 3.35, sin(a) * rr); Rig.cap(bag, pr, p, 0.022, 0.022, m); pr = p
		for k in [0.25, 0.45, 0.65, 0.85]: var rr: float = sin(k * PI * 0.92 + 0.12) * 1.32; for i in 10: Rig.cap(bag, Vector3(cos(TAU * i / 10.0) * rr, 1.95 - k * 3.35, sin(TAU * i / 10.0) * rr), Vector3(cos(TAU * (i + 1) / 10.0) * rr, 1.95 - k * 3.35, sin(TAU * (i + 1) / 10.0) * rr), 0.018, 0.018, m)
		rope = Rig.cap(self, Vector3.ZERO, Vector3(0, -1, 0), 0.03, 0.03, m); gl = OmniLight3D.new(); gl.light_color = Color(0.3, 0.85, 1.0); gl.omni_range = 15.0; gl.light_energy = 2.4; gl.light_cull_mask = 11; bag.add_child(gl); Ent.reg(self, [m])
	func drop() -> void: off = true; v = 0.0; Sfx.at("clang", global_position, 8, 0.0, 120); Sfx.at(Sfx.alt("crate_drop", "groan"), global_position, 4, 0.0, 120)
	func _process(dt: float) -> void:
		if done: return
		t += dt; rotation = Vector3(sin(t * 0.8) * 0.05, 0, cos(t * 0.63) * 0.06) if not off else rotation.lerp(Vector3.ZERO, dt * 4.0); mat.set_shader_parameter("emit", Vector3(0.10, 0.75, 1.15) * (1.0 + 0.25 * sin(t * 2.1) + (1.4 if off else 0.0)))
		if off: v += 18.0 * dt; y -= v * dt
		bag.position.y = y; rope.visible = not off; rope.position.y = (y + 1.95) * 0.5; rope.scale.y = absf(y + 1.95)
		if off and bag.global_position.y < 12.6: burst()
	func burst() -> void:
		done = true; var p := bag.global_position; bag.visible = false; G.shake(2.0); Fx.explode(p, 0, 1.0); Fx.flash(p, Color(0.4, 0.9, 1), 22, 60, 0.7); Sfx.ui("blast_far", 5); Sfx.at("glass_break", p, 10, 0.0, 160); Sfx.at("crystal_1", p, 8, 0.0, 160); G.hud.flash = 0.7
		for i in 3: Fx.ring(p + Vector3.UP * i * 0.4, 9.0 + i * 4.0, Color(0.4, 0.9, 1, 0.9), 0.8 + i * 0.2)
		for i in 40: Fx.shard(p + Vector3(randf_range(-1.2, 1.2), randf_range(-1, 1), randf_range(-1.2, 1.2)), Vector3(randf_range(-9, 9), randf_range(1, 11), randf_range(-6, 11)), randf_range(0.12, 0.42))
		(get_parent() as Kraken).crush()
