extends Node
# --denchk=1 [act=Z9|ZS] — все логова: не внутри стены, стоят на полу, до середины зала есть путь
func _ready() -> void:
	for i in 40: await get_tree().physics_frame
	var bad := 0; var sp := G.player.get_world_3d().direct_space_state; var map: RID = G.level.nav_map if G.level.nav_map else G.player.get_world_3d().navigation_map
	var ids: Array = G.level.dens.keys(); ids.sort()
	for id in ids:
		var q: Dictionary = G.level.dens[id]; var p: Vector3 = q.p; var s := SphereShape3D.new(); s.radius = 0.36; var pp := PhysicsShapeQueryParameters3D.new(); pp.shape = s; pp.transform = Transform3D(Basis(), p + Vector3.UP * 0.5); pp.collision_mask = 1; var hit := sp.intersect_shape(pp, 4); var m := ""
		if q.via == "vent" or q.via == "drop" or q.via == "air":
			if q.via == "air" and not hit.is_empty(): m += " в стене"
			print("  ", id, " ", q.via, " ", q.zone, " ", p, m); if m != "": bad += 1
			continue
		if not hit.is_empty(): m += " упёрлось в " + str(hit.map(func(h): return h.collider.name + ":" + str(h.collider.get_meta("surf", ""))))
		var g := sp.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3.UP * 0.6, p + Vector3.DOWN * 2.0, 1)); if g.is_empty(): m += " нет пола"
		elif absf(g.position.y - p.y) > 0.5: m += " пол на %.2f" % (g.position.y - p.y)
		var c := NavigationServer3D.map_get_closest_point(map, p); if Vector2(c.x - p.x, c.z - p.z).length() > 0.6: m += " сетка путей в %.1f м: " % c.distance_to(p) + str(c.snapped(Vector3.ONE * 0.1))
		var z: Dictionary = G.level.zones[q.zone]; var to: Vector3 = Vector3((z.mn.x + z.mx.x) / 2, z.mn.y, (z.mn.z + z.mx.z) / 2)
		var ref := {"Z9": "gate", "ZS": "yard"}.get(q.zone, "") as String; if ref != "" and G.level.marks.has(ref): to = G.level.marks[ref]
		if G.args.has("to"): var a: PackedStringArray = G.args.to.split(","); to = Vector3(float(a[0]), float(a[1]), float(a[2]))
		if q.zone == "Z1": to = Vector3(0, 0, -20)
		if q.zone == "Z4": to = Vector3(33, -9, -61)
		if q.zone == "Z2": to = Vector3(19, 0, -28)
		if q.zone == "Z3": to = Vector3(30, -4, -46.5)
		if q.zone == "Z6": to = Vector3(-4, -9, -124)
		var e := NavigationServer3D.map_get_closest_point(map, to); var path := NavigationServer3D.map_get_path(map, c, e, true); var ln := 0.0
		for i in range(1, path.size()): ln += path[i].distance_to(path[i - 1])
		if path.is_empty() or path[-1].distance_to(e) > 1.0: m += " нет пути к " + str(e.snapped(Vector3.ONE * 0.1)) + (" (обрыв в " + str(path[-1].snapped(Vector3.ONE * 0.1)) + ")" if path.size() else "")
		print("  ", id, " ", q.zone, " ", p.snapped(Vector3.ONE * 0.1), " путь %.0f м" % ln, m); if m != "": bad += 1
	print("ЛОГОВ ", ids.size(), " ПЛОХИХ ", bad); get_tree().quit()
