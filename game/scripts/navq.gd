extends Node
# --navq="x,y,z>x,y,z;…" — путь по сетке между точками и препятствия на прямой (для отладки проходов)
func _ready() -> void:
	for i in 6: await get_tree().physics_frame
	for d in G.level.doors.values(): d.locked = false; d.set_meta("force", 1)
	for i in 60: await get_tree().physics_frame
	if G.args.navq == "rooms": rooms(); get_tree().quit(); return
	for s in String(G.args.navq).split(";"):
		var q := s.split(">"); var a := vv(q[0]); var b := vv(q[1]); var p := NavigationServer3D.map_get_path(G.level.nav_map, a, b, true); var sp := G.level.get_world_3d().direct_space_state as PhysicsDirectSpaceState3D
		print("NAVQ ", s, " точек ", p.size(), " конец ", p[-1].snapped(Vector3.ONE * 0.01) if p.size() else "—", " путь ", Array(p).slice(0, 14).map(func(v): return v.snapped(Vector3.ONE * 0.1)))
		for h in [0.2, 0.6, 1.2]: var r := sp.intersect_ray(PhysicsRayQueryParameters3D.create(a + Vector3.UP * h, b + Vector3.UP * h, 1)); print("  луч ", h, " ", [r.position.snapped(Vector3.ONE * 0.01), r.collider.name, r.collider.get_parent().name, r.collider.get_meta("surf", "")] if r else "чисто")
		for t in 9: var c := a.lerp(b, t / 8.0); var r := sp.intersect_ray(PhysicsRayQueryParameters3D.create(c + Vector3.UP * 0.8, c + Vector3.DOWN * 2.0, 1)); printraw(" %.2f" % r.position.y if r else " —")
		print("")
	get_tree().quit()
func vv(s: String) -> Vector3: var a := s.split(","); return Vector3(float(a[0]), float(a[1]), float(a[2]))

# navq=rooms act=ZA — какие помещения сетка не покрывает и куда из них нет дороги
func rooms() -> void:
	var sp := G.level.get_world_3d().direct_space_state as PhysicsDirectSpaceState3D; var m: RID = G.level.nav_map; var hub := vv(G.args.get("hub", "0,0,0"))
	for n in G.level.zones:
		var i := 0
		for r in G.level.zones[n].rooms:
			i += 1; var a: Vector3 = r.position if r is AABB else Vector3(r[0][0], r[0][1], r[0][2]); var b: Vector3 = r.end if r is AABB else Vector3(r[1][0], r[1][1], r[1][2]); var tot := 0; var bad := 0; var cut := 0; var ex := Vector3.ZERO
			var x := a.x + 0.5
			while x < b.x - 0.4:
				var z := a.z + 0.5
				while z < b.z - 0.4:
					var o := sp.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x, minf(b.y - 0.3, a.y + 2.4), z), Vector3(x, a.y - 0.5, z), 1))
					if o and o.normal.y > 0.8 and o.position.y < a.y + 1.0:
						tot += 1; var c := NavigationServer3D.map_get_closest_point(m, o.position); if Vector2(c.x - x, c.z - z).length() > 0.75 or absf(c.y - o.position.y) > 0.7: bad += 1; ex = o.position
						else:
							var pa := NavigationServer3D.map_get_path(m, c, hub, true); if pa.is_empty() or pa[-1].distance_to(NavigationServer3D.map_get_closest_point(m, hub)) > 1.0: cut += 1; ex = o.position
					z += 0.8
				x += 0.8
			if tot > 3 and (bad > tot * 0.45 or cut > tot * 0.45): print("ROOM ", n, " ", i, " ", a.snapped(Vector3.ONE * 0.1), " … ", b.snapped(Vector3.ONE * 0.1), " точек ", tot, " без сетки ", bad, " отрезано ", cut, " пример ", ex.snapped(Vector3.ONE * 0.1))
