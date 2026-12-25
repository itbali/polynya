extends Node
# Отладка: ищет у стен свободные места под ящики (probe=1).
func _ready() -> void:
	await get_tree().create_timer(1.0).timeout
	if G.args.probe == "war": # наблюдение за боем солдат и тварей
		var pl: Player = G.player; pl.god = true; pl.give("shotgun"); pl.global_position = Vector3(float(G.args.get("px", "13.0")), -8.95, float(G.args.get("pz", "-74"))); pl.yaw = deg_to_rad(90); G.level.update_vis(pl.global_position, true)
		for k in 60: await get_tree().create_timer(0.5).timeout; print("WAR ", k * 0.5, " ", get_tree().get_nodes_in_group("enemy").filter(func(e): return not e.dead).map(func(e): return e.kind + ":" + str(int(e.hp)) + (">P" if e.target == G.player else ">" + e.target.kind)))
		return
	if G.args.probe == "skip": # пропуск сцены босса в разные моменты: итог должен быть одинаков
		var end: bool = G.args.has("skend")
		for w in str(G.args.get("sk", "1")).split(","):
			if is_instance_valid(G.main.boss): G.main.boss.queue_free(); await get_tree().process_frame
			if end: G.main.boss = Boss.new(); G.main.boss.position = G.flags.boss_pos; G.main.add_child(G.main.boss); G.main.boss_dead()
			else: G.main.boss_intro()
			await get_tree().create_timer(float(w), true, false, true).timeout; G.main.cut.skip = true; await get_tree().create_timer(0.25, true, false, true).timeout; if end: G.main.cut.skip = true
			await get_tree().create_timer(1.3, true, false, true).timeout; var b = G.main.boss; var hang := 0; var bod := 0
			for x in Rag.live: if is_instance_valid(x) and x is Rag: bod += 1; if x.hold or x.kt != null or x.center().y > -7.6: hang += 1
			var hum := G.level.get_children().filter(func(c): return c is Rig.R and c.visible).size()
			print("SKIP %s ts=%.2f dim=%.1f eye=%.0f pow=%.2f cut=%s mode=%s act=%d rigs=%d bodies=%d hang=%d hudA=%.1f title=%.0f boss=%s vis=%s sh=%.1f rot=%.2f live=%s cam=%s" % [w, Engine.time_scale, G.main.dim, G.main.portal_eye, G.main.portal_pow, G.in_cut, G.main.mode, G.main.cut.act.size(), hum, bod, hang, G.hud.skip_a, G.hud.title_w, b.global_position if is_instance_valid(b) else null, b.visible if is_instance_valid(b) else null, b.shield if is_instance_valid(b) else -1.0, b.rotation.y if is_instance_valid(b) else 0.0, b.live if is_instance_valid(b) else null, G.player.cam.current])
			if G.args.has("shot"): await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_jpg("%s/s_%s.jpg" % [G.args.shot, w], 0.85)
		get_tree().quit(); return
	if G.args.probe == "npc":
		var pl: Player = G.player; pl.global_position = Vector3(float(G.args.get("px", "18.6")), 0.05, float(G.args.get("pz", "-27.4"))); pl.yaw = deg_to_rad(float(G.args.get("py", "-90"))); pl.pitch = deg_to_rad(-3); G.level.update_vis(pl.global_position, true); G.level.spawns.erase("t2a"); G.level.spawns.erase("t2b"); pl.god = G.args.has("pgod"); G.flags["t2a"] = true; G.flags["said_r_lab"] = true; pl.give("pistol"); G.main.radio_q.clear(); G.main.radio_t = 0.0; for e in get_tree().get_nodes_in_group("enemy"): e.remove_from_group("enemy"); e.queue_free()
		if G.args.has("npcq"):
			for n in G.level.get_children(): if n is Npc: n.mite = Rig.creature("mite", n.NEST); G.level.add_child(n.mite); n.rise()
		if G.args.has("npcx"): npcx(G.args.npcx, pl)
		return
	var ss: PhysicsDirectSpaceState3D = G.player.get_world_3d().direct_space_state; var R: Array = load("res://scripts/auto.gd").ROUTE; var way: Array = []; var last = null
	for r in R:
		if r[0] == "go":
			var p := Vector3(r[1], r[2], r[3])
			if last != null: for q in NavigationServer3D.map_get_path(G.level.nav_map, last, p, true): way.append(q)
			last = p
	var out := {}; seed(5)
	for z in G.level.zones:
		if z == "ZX": continue
		var Z: Dictionary = G.level.zones[z]; var got: Array = []
		for i in 5000:
			var p := Vector3(randf_range(Z.mn.x, Z.mx.x), randf_range(Z.mn.y, Z.mx.y), randf_range(Z.mn.z, Z.mx.z)); var q := NavigationServer3D.map_get_closest_point(G.level.nav_map, p)
			q += Vector3(randf_range(-0.35, 0.35), 0, randf_range(-0.35, 0.35)); var h := ss.intersect_ray(PhysicsRayQueryParameters3D.create(q + Vector3.UP * 0.6, q + Vector3.DOWN * 0.4, 1)); if h.is_empty() or h.normal.y < 0.99: continue
			q.y = h.position.y; var ok := true
			for w in got: if w[0].distance_to(q) < 2.0: ok = false
			for k in way.size() - 1:
				if Geometry3D.get_closest_point_to_segment(q, way[k], way[k + 1]).distance_to(q) < 1.15: ok = false; break
			if not ok or G.level.zone_of(q) != z: continue
			var s := PhysicsShapeQueryParameters3D.new(); var b := BoxShape3D.new(); b.size = Vector3(0.84, 0.8, 0.84); s.shape = b; s.transform = Transform3D(Basis.IDENTITY, q + Vector3.UP * 0.45); s.collision_mask = 1 | 4 | 8; s.collide_with_areas = true
			if ss.intersect_shape(s, 2).size(): continue
			var near := 0
			for d in [Vector3.LEFT, Vector3.RIGHT, Vector3.FORWARD, Vector3.BACK]: if not ss.intersect_ray(PhysicsRayQueryParameters3D.create(q + Vector3.UP * 0.4, q + Vector3.UP * 0.4 + d * 0.72, 1)).is_empty(): near += 1
			if near < 1: continue
			got.append([q, near])
		got.sort_custom(func(a, b): return a[1] > b[1]); print("PROBE ", z, " ", got.slice(0, 14).map(func(a): return [snappedf(a[0].x, 0.05), snappedf(a[0].y, 0.05), snappedf(a[0].z, 0.05), a[1]]))
	get_tree().quit()

func npcx(k: String, pl: Player) -> void: # неудобный игрок в сценке с лаборантом
	var n: Npc = null; for c in G.level.get_children(): if c is Npc: n = c
	pl.god = k != "die"; var last := ""
	for i in 1400:
		await get_tree().create_timer(0.05).timeout
		var st: String = n.st if is_instance_valid(n) else "нет"
		if st != last: print("NPC %s %.2f → %s  врагов %d  радио %.1f" % [k, i * 0.05, st, G.level.alive(), G.main.radio_t]); last = st
		if k == "shoot" and i % 10 == 0 and is_instance_valid(n): n.hurt(50, n.global_position + Vector3.UP, Vector3.FORWARD, "pistol")
		if k == "boom" and i % 40 == 0 and i < 400: Fx.explode(Vector3(24, 0.6, -27), 130, 5.5, pl)
		if k == "glass" and i == 30: for g in get_tree().get_nodes_in_group("hurt"): if g is Ent.Glass and g.global_position.distance_to(n.global_position) < 6.0: g.hurt(999.0, g.global_position, Vector3.FORWARD)
		if k == "pass" and i == 40: pl.global_position = Vector3(44, -8.9, -62)
		if k == "die" and st in ["grab", "leap"] and i % 20 == 0 and not pl.dead: pl.hurt(9999, pl.global_position, Vector3.BACK, "test")
		if k == "sw" and i == 45: G.flags["sw_lab"] = true
		if k == "kill" and st == "нет": for e in get_tree().get_nodes_in_group("enemy"): if not e.dead: e.hurt(400, e.global_position + Vector3.UP, Vector3.FORWARD, "shotgun")
	print("NPC КОНЕЦ ", k, " врагов ", G.level.alive(), " режим ", G.main.mode, " hp ", pl.hp, " пол ", pl.global_position); get_tree().quit()
