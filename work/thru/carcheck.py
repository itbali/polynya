import bpy,sys,collections
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath='game/level/ZT.glb')
cx,cy=1700-6.4,-31.0; n=collections.Counter(); ar=collections.Counter(); ex=[]
for o in bpy.data.objects:
    if o.type!='MESH': continue
    me=o.data; mw=o.matrix_world
    for p in me.polygons:
        c=mw@p.center
        if abs(c.x-cx)<2.4 and abs(c.y-cy)<1.2 and .2<c.z<2: 
            m=me.materials[p.material_index].name if me.materials else '-'; n[(o.name,m)]+=1; ar[(o.name,m)]+=p.area
for k,v in n.most_common(): print('CAR',k,v,round(ar[k],2))
