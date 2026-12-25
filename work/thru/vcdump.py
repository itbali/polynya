import bpy,mathutils
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath='game/level/ZT.glb')
o=[o for o in bpy.data.objects if o.name.startswith('ZT_vc')][0]; me=o.data; mw=o.matrix_world; ca=me.color_attributes[0]; print('VC',ca.name,ca.domain,ca.data_type)
import math; a=math.radians(88); fx=lambda u,v:(1700-6.4+u*math.cos(a)-v*math.sin(a),-31+u*math.sin(a)+v*math.cos(a))
tx,ty=fx(0,2.02)
for p in me.polygons:
    c=mw@p.center
    if (c.x-tx)**2+(c.y-ty)**2<.55 and me.materials[p.material_index].name.startswith('tw_w') and p.area>.02 and p.normal.length>0:
        n=(mw.to_3x3()@p.normal)
        d=Vector(fx(0,1))-Vector(fx(0,0)); 
        if n.x*d[0]+n.y*d[1]<.95: continue
        print('VC tri',round(p.area,3),[(round((mw@me.vertices[me.loops[i].vertex_index].co).y+31,2),round((mw@me.vertices[me.loops[i].vertex_index].co).z,2),tuple(round(x,2) for x in ca.data[i if ca.domain=='CORNER' else me.loops[i].vertex_index].color[:3])) for i in p.loop_indices])
