"""что под пикселем: blender -b --python work/scripts/hitq.py -- Z9 yaw pitch x y z fov w h px py [px py…] (координаты игры)"""
import bpy,sys,math
from mathutils import Vector,Matrix,Euler
a=sys.argv[sys.argv.index('--')+1:]; z=a[0]; yaw,pit,x,y,zz,fov,W,H=map(float,a[1:9]); P=list(map(float,a[9:]))
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'game/level/{z}.glb'); dg=bpy.context.evaluated_depsgraph_get(); sc=bpy.context.scene
toB=lambda v:Vector((v.x,-v.z,v.y)); R=Euler((math.radians(pit),math.radians(yaw),0),'YXZ').to_matrix() if False else (Matrix.Rotation(math.radians(yaw),3,'Y')@Matrix.Rotation(math.radians(pit),3,'X'))
for px,py in zip(P[::2],P[1::2]):
    t=math.tan(math.radians(fov)/2); d=R@Vector(((px/W*2-1)*t*W/H,(1-py/H*2)*t,-1)).normalized(); o=toB(Vector((x,y,zz))); D=toB(d); s='';
    for k in range(4):
        ok,p,n,i,ob,m=sc.ray_cast(dg,o,D)
        if not ok: s+=' → небо'; break
        me=ob.data; f=me.polygons[i]; mat=me.materials[f.material_index].name if me.materials else '?'; uv=me.uv_layers[1] if len(me.uv_layers)>1 else None; u=[tuple(round(c,4) for c in uv.data[l].uv) for l in f.loop_indices][:3] if uv else ''
        s+=f' → {ob.name}/{mat} ({p.x+400:.1f},{p.y:.1f},{p.z:.1f}) пл {f.area:.2f} {"ЛИЦО" if n.dot(D)<0 else "изнанка"} uv2 {u}'; o=p+D*.02
    print(f'ПИКСЕЛЬ {px:.0f},{py:.0f}{s}',flush=True)
