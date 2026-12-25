import bpy,sys,collections
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=(__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+'/game/level/ZI.glb')
C=collections.defaultdict(lambda:[0,1e9,-1e9,1e9,-1e9])
for o in bpy.data.objects:
    if o.type!='MESH' or o.name.split('.')[0].endswith(('_dc','_gl')): continue
    me=o.data; nm=[m.name.split('.')[0] if m else '' for m in me.materials]; mw=o.matrix_world
    for p in me.polygons:
        n=(mw.to_3x3()@p.normal).normalized(); c=mw@p.center
        # сторона 1 висит вверх ногами: потолок смотрит вверх (n.z>0) в осях сцены, низко
        if n.z>.95 and p.area>.3 and c.z<24.5 and c.z>14 and 157<c.y<186:
            k=(nm[p.material_index],round(28-c.z,2)); v=C[k]; v[0]+=p.area; xs=[(mw@me.vertices[i].co) for i in p.vertices]; v[1]=min(v[1],min(q.x for q in xs)); v[2]=max(v[2],max(q.x for q in xs)); v[3]=min(v[3],min(q.y for q in xs)); v[4]=max(v[4],max(q.y for q in xs))
for k,v in sorted(C.items(),key=lambda t:-t[1][0])[:14]: print('ПОТ',k,[round(x,2) for x in v])
