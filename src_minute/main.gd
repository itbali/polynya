extends Node3D
var p:CharacterBody3D; var cam:Camera3D; var gun:Node3D; var hud:Label
var hp:=100.0; var kills:=0; var wave:=0; var foes:Array=[]; var cd:=0.0; var dead:=false; var vy:=0.0
func mat(c:Color,e:=0.0)->StandardMaterial3D:
	var m:=StandardMaterial3D.new(); m.albedo_color=c; m.roughness=.7
	if e>0: m.emission_enabled=true; m.emission=c; m.emission_energy_multiplier=e
	return m
func box(pos:Vector3,s:Vector3,m:Material)->void:
	var b:=StaticBody3D.new(); var c:=CollisionShape3D.new(); var sh:=BoxShape3D.new(); sh.size=s; c.shape=sh
	var mi:=MeshInstance3D.new(); var bm:=BoxMesh.new(); bm.size=s; mi.mesh=bm; mi.material_override=m
	b.add_child(c); b.add_child(mi); b.position=pos; add_child(b)
func _ready()->void:
	var we:=WorldEnvironment.new(); var e:=Environment.new(); e.background_mode=Environment.BG_COLOR; e.background_color=Color(.02,.03,.05)
	e.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color=Color(.4,.5,.7); e.ambient_light_energy=.5
	e.fog_enabled=true; e.fog_light_color=Color(.05,.08,.1); e.fog_density=.03; we.environment=e; add_child(we)
	box(Vector3(0,-.5,0),Vector3(40,1,40),mat(Color(.25,.27,.3))); box(Vector3(0,6.5,0),Vector3(40,1,40),mat(Color(.2,.2,.22)))
	for i in 4:
		var a:=i*PI/2; box(Vector3(sin(a)*20,3,cos(a)*20),Vector3(40 if i%2==0 else 1,7,1 if i%2==0 else 40),mat(Color(.35,.33,.28)))
	seed(7)
	for i in 14: box(Vector3(randf_range(-16,16),1,randf_range(-16,10)),Vector3(2,2,2),mat(Color(.5,.32,.12)))
	for x in [-10,10]: for z in [-10,10]:
		var l:=OmniLight3D.new(); l.position=Vector3(x,5,z); l.omni_range=14; l.light_energy=3; l.light_color=Color(1,.7,.4) if x>0 else Color(.4,.8,1); add_child(l)
	p=CharacterBody3D.new(); var cs:=CollisionShape3D.new(); cs.shape=CapsuleShape3D.new(); cs.position.y=1; p.add_child(cs); p.position=Vector3(0,.1,16); add_child(p)
	cam=Camera3D.new(); cam.position.y=1.7; cam.fov=80; p.add_child(cam)
	gun=Node3D.new(); cam.add_child(gun); gun.position=Vector3(.3,-.3,-.6)
	var g:=MeshInstance3D.new(); var gm:=BoxMesh.new(); gm.size=Vector3(.08,.12,.6); g.mesh=gm; g.material_override=mat(Color(.1,.1,.12)); gun.add_child(g)
	var cl:=CanvasLayer.new(); add_child(cl); hud=Label.new(); hud.position=Vector2(20,20); hud.add_theme_font_size_override("font_size",24); cl.add_child(hud)
	var x:=Label.new(); x.text="+"; x.set_anchors_preset(Control.PRESET_CENTER); cl.add_child(x)
func spawn()->void:
	wave+=1
	for i in 3+wave*2:
		var f:=CharacterBody3D.new(); var c:=CollisionShape3D.new(); c.shape=CapsuleShape3D.new(); c.position.y=1; f.add_child(c)
		var m:=MeshInstance3D.new(); m.mesh=CapsuleMesh.new(); m.position.y=1; m.material_override=mat(Color(.3,.6,.15)); f.add_child(m)
		var ey:=MeshInstance3D.new(); var s:=SphereMesh.new(); s.radius=.2; s.height=.4; ey.mesh=s; ey.position=Vector3(0,1.5,-.4); ey.material_override=mat(Color(1,.1,0),4); f.add_child(ey)
		f.position=Vector3(randf_range(-17,17),.1,-17); f.set_meta("hp",3); add_child(f); foes.append(f)
func _input(ev:InputEvent)->void:
	if ev is InputEventMouseButton and ev.pressed:
		if Input.mouse_mode!=Input.MOUSE_MODE_CAPTURED: Input.mouse_mode=Input.MOUSE_MODE_CAPTURED
		if dead: get_tree().reload_current_scene()
	if ev is InputEventMouseMotion and Input.mouse_mode==Input.MOUSE_MODE_CAPTURED:
		p.rotate_y(-ev.relative.x*.0025); cam.rotation.x=clampf(cam.rotation.x-ev.relative.y*.0025,-1.4,1.4)
func _physics_process(d:float)->void:
	hud.text="HP %d   KILLS %d   WAVE %d\nWASD + mouse, LMB - fire, Space - jump"%[hp,kills,wave]
	if dead: hud.text="YOU DIED - click to restart"; return
	var k:=func(a,b)->float: return float(Input.is_physical_key_pressed(b))-float(Input.is_physical_key_pressed(a))
	var v:Vector3=p.basis*Vector3(k.call(KEY_A,KEY_D),0,k.call(KEY_W,KEY_S)); v=v.normalized()*7
	vy=vy-20*d if not p.is_on_floor() else (7.0 if Input.is_physical_key_pressed(KEY_SPACE) else -.1)
	p.velocity=Vector3(v.x,vy,v.z); p.move_and_slide()
	cd-=d; gun.position.z=lerpf(gun.position.z,-.6,d*12)
	if cd<=0 and Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT): cd=.12; fire()
	if foes.is_empty(): spawn()
	for f in foes:
		var t:Vector3=p.position-f.position; t.y=0
		if t.length()>1.4: f.velocity=t.normalized()*(3.0+wave*.3)
		else: f.velocity=Vector3.ZERO; hp-=15*d
		f.look_at(f.position+t); f.move_and_slide()
	if hp<=0: dead=true
func fire()->void:
	gun.position.z=-.48
	var q:=PhysicsRayQueryParameters3D.create(cam.global_position,cam.global_position-cam.global_basis.z*60); q.exclude=[p.get_rid()]
	var r:=get_world_3d().direct_space_state.intersect_ray(q)
	if r.is_empty(): return
	var s:=MeshInstance3D.new(); var sm:=SphereMesh.new(); sm.radius=.08; sm.height=.16; s.mesh=sm; s.material_override=mat(Color(1,.8,.3),5); s.position=r.position; add_child(s)
	get_tree().create_timer(.08).timeout.connect(s.queue_free)
	if r.collider in foes:
		r.collider.set_meta("hp",r.collider.get_meta("hp")-1)
		if r.collider.get_meta("hp")<=0: foes.erase(r.collider); r.collider.queue_free(); kills+=1
