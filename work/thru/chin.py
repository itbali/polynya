import bpy
from mathutils import Vector
# где низ подбородка и что отрезано: рёбра с одной гранью на голове готовой модели
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=(__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+'/game/models/en_man5.glb')
import bmesh,collections
for o in bpy.data.objects:
    if o.type!='MESH': continue
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); M=o.matrix_world
    E=[e for e in bm.edges if len(e.link_faces)==1]; P=[M@((e.verts[0].co+e.verts[1].co)/2) for e in E]
    print('MESH',o.name,len(bm.faces),'открытых рёбер',len(E)); 
    for a,b in ((1.40,1.45),(1.45,1.48),(1.48,1.50),(1.50,1.52),(1.52,1.54),(1.54,1.58),(1.58,1.8)):
        q=[p for p in P if a<=p.z<b]
        if q: print('  z %.2f..%.2f'%(a,b),len(q),'x %.3f..%.3f y %.3f..%.3f'%(min(p.x for p in q),max(p.x for p in q),min(p.y for p in q),max(p.y for p in q)))
