"""выгрузка кисти в покое: треугольники, нормали, UV, суставы -> npz для hands_tex.py"""
import bpy,numpy as np,sys
R=(__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+''; bpy.ops.wm.open_mainfile(filepath=R+'/work/hands/hands_rig.blend')
o=bpy.data.objects['skin']; o.modifiers.clear(); me=o.data; me.calc_loop_triangles(); uv=np.array([l.uv[:] for l in me.uv_layers[0].data]); co=np.array([v.co[:] for v in me.vertices]); no=np.array([v.normal[:] for v in me.vertices])
tv=np.array([t.vertices[:] for t in me.loop_triangles]); tl=np.array([t.loops[:] for t in me.loop_triangles]); a=bpy.data.objects['rig'].data
J={f:np.array([a.bones[f+'1'].head_local[:],a.bones[f+'2'].head_local[:],a.bones[f+'3'].head_local[:],a.bones[f+'3'].tail_local[:]]) for f in('thumb','index','middle','ring','pinky')}
D={f+str(i):np.array(a.bones[f+str(i)].matrix_local.to_3x3().col[2][:]) for f in J for i in(1,2,3)}
np.savez(R+'/work/hands/rest.npz',co=co,no=no,tv=tv,tuv=uv[tl],**{'J_'+k:v for k,v in J.items()},**{'D_'+k:v for k,v in D.items()}); print('OK',len(tv),co.min(0),co.max(0))
