import bpy,sys,glob,math
f=[p for p in glob.glob((__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+'/work/hands/x/*/*.blend')][0]; bpy.ops.wm.open_mainfile(filepath=f)
for o in bpy.data.objects:
    if 'hand' in o.name.lower() or (o.asset_data and 'hand' in o.name.lower()): print('HAND',o.name,o.type,len(o.data.vertices) if o.type=='MESH' else '',[m.type+':'+str(getattr(m,'total_levels','')) for m in o.modifiers],tuple(round(x,3) for x in o.dimensions),[u.name for u in o.data.uv_layers] if o.type=='MESH' else '')
print('ALL',[ (o.name,o.type) for o in bpy.data.objects][:60]); print([c.name for c in bpy.data.collections]); print([t.name for t in bpy.data.texts],[t.as_string()[:300] for t in bpy.data.texts][:2])
