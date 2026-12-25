extends Node
# --colq="x,y,z;…" — что под точкой и над ней
func _ready() -> void:
	for i in 30: await get_tree().physics_frame
	var sp := G.player.get_world_3d().direct_space_state
	for s in String(G.args.colq).split(";"):
		var a := s.split(","); var p := Vector3(float(a[0]), float(a[1]), float(a[2])); var o := ""
		for d in [Vector3.DOWN, Vector3.UP]:
			var r := sp.intersect_ray(PhysicsRayQueryParameters3D.create(p, p + d * 6.0, 1)); o += "  %s %s" % ["низ" if d.y < 0 else "верх", ("%.2f " % r.position.y + str(r.normal.snapped(Vector3.ONE * 0.1))) if r else "пусто"]
		var map: RID = G.level.nav_map if G.level.nav_map else G.player.get_world_3d().navigation_map; var c := NavigationServer3D.map_get_closest_point(map, p + Vector3.DOWN * 0.6); var e := NavigationServer3D.map_get_closest_point(map, G.player.global_position); var w := NavigationServer3D.map_get_path(map, c, e, true); print("Q ", p, o, "  сетка ", c.snapped(Vector3.ONE * 0.01), " путь ", w.size() > 0 and w[-1].distance_to(e) < 1.0, " конец ", w[-1].snapped(Vector3.ONE * 0.1) if w.size() else "")
		var ss := SphereShape3D.new(); ss.radius = 0.42; var pp := PhysicsShapeQueryParameters3D.new(); pp.shape = ss; pp.transform = Transform3D(Basis(), p); pp.collision_mask = 1; print("    задевает ", sp.intersect_shape(pp).map(func(h): return String(h.collider.name) + ":" + str(h.collider.get_meta("surf", "")) + ":" + str(h.collider.global_position.snapped(Vector3.ONE * 0.1))))
	get_tree().quit()
