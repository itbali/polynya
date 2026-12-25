extends Node
# --brst=c4n;v4a [kind=hound] out=папка — покадрово: враг выбивает дверь или решётку и выходит
func _ready() -> void:
	for i in 40: await get_tree().process_frame
	G.args.nolock = "1"; G.args.god = "1"
	for id in String(G.args.brst).split(";"):
		var q: Dictionary = G.level.dens[id]; var p: Vector3 = q.p; var f := Vector3.ZERO; var node: Node3D = q.get("node"); var w: Vector3 = node.global_position if node else p; f = q.dir if q.has("dir") else (w - p).normalized(); f.y = 0; f = f.normalized()
		var c := w + f * float(G.args.get("bd", "5.5")) + f.cross(Vector3.UP) * 1.6; var g := G.player.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(c + Vector3.UP * 0.5, c + Vector3.DOWN * 14.0, 1)); if g: c.y = g.position.y
		G.player.global_position = c + Vector3.UP * 0.05; G.player.reset_physics_interpolation(); var v := (w + Vector3.UP * (1.0 if q.via == "door" else 0.0)) - (c + Vector3.UP * 1.62); G.player.yaw = atan2(-v.x, -v.z); G.player.pitch = atan2(v.y, Vector2(v.x, v.z).length()); G.level.update_vis(c, true)
		for i in 50: await get_tree().process_frame
		G.level.queue.clear(); G.level.ask({"kind": G.args.get("kind", "hound"), "p": [p.x, p.y, p.z], "zone": q.zone, "dens": [id], "trig": "x", "t": "spawn"})
		for i in 14: await get_tree().create_timer(0.17).timeout; await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_jpg("%s/%s_%02d.jpg" % [G.args.out, id, i], 0.88)
		for e in get_tree().get_nodes_in_group("enemy"): e.queue_free()
	get_tree().quit()
