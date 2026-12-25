"""отдельная голова: своя сетка и текстура en_<вид>_h, садится в воротник тела"""
import bpy,bmesh,math,numpy as np
from mathutils import Matrix as M,Vector as V
ROOT=(__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+''
def glasses(kind):
    # очки в осях головы (до посадки): круглые линзы, мостик, дужки; тёмные у наблюдателя
    P=GL[kind]; obs=[]
    def fin(ob,m):
        ob.data.materials.clear(); ob.data.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m)); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); bpy.ops.object.shade_smooth(); obs.append(ob); return ob
    def tube(a,b,r,m): a,b=V(a),V(b); d=b-a; bpy.ops.mesh.primitive_cylinder_add(vertices=8,radius=r,depth=d.length,location=(a+b)/2,rotation=d.to_track_quat('Z','Y').to_euler()); fin(bpy.context.object,m)
    ex,ey,ez,R=P['x'],P['y'],P['z'],P['r']; w=math.radians(P.get('wrap',9)); tl=math.radians(P.get('tilt',-6))
    for s in (-1,1):
        rot=(math.pi/2+tl,0,-s*w); c=(s*ex,ey,ez)
        bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=P.get('t',.0021),major_segments=36,minor_segments=8,location=c,rotation=rot); fin(bpy.context.object,P['rim'])
        if P.get('lens'): bpy.ops.mesh.primitive_uv_sphere_add(segments=28,ring_count=14,radius=R,location=c,rotation=rot,scale=(1,1,.16)); fin(bpy.context.object,P['lens'])
        a=(s*(ex+R*math.cos(w)),ey-R*math.sin(w),ez+.004); e=P['ear'] if s>0 else P.get('ear2',P['ear']); tube(a,(s*(e[0]+.004),e[1]+.045,e[2]+.004),P.get('t',.0021)*.9,P['rim']); tube((s*(e[0]+.004),e[1]+.045,e[2]+.004),(s*e[0],e[1],e[2]),P.get('t',.0021)*.9,P['rim'])
    n=[(-(ex-R),ey+.002,ez+.006),(-.006,ey+.009,ez+.012),(.006,ey+.009,ez+.012),((ex-R),ey+.002,ez+.006)]
    for a,b in zip(n,n[1:]): tube(a,b,P.get('t',.0021),P['rim'])
    for ob in obs: ob.data.transform(M.Translation(V((P.get('cx',0),0,0))))
    return obs
GL={'sci':dict(cx=-.0095,x=.0355,y=.168,z=.250,r=.0265,t=.0019,rim='gun_black',ear=(.122,.024,.250),ear2=(.108,.024,.250),wrap=7),'observer':dict(x=.0405,y=.177,z=.250,r=.030,rim='gun_steel',lens='lens_dark',ear=(.121,.030,.262),wrap=12)}
def islands(bm,zmin,n=260): # обрывки, повисшие в воздухе
    seen=set(); kill=[]
    for v0 in bm.verts:
        if v0 in seen: continue
        st=[v0]; seen.add(v0); cp=[]
        while st:
            v=st.pop(); cp.append(v)
            for e in v.link_edges:
                w=e.other_vert(v)
                if w not in seen: seen.add(w); st.append(w)
        if len(cp)<n and min(v.co.z for v in cp)>zmin: kill+=cp
    print('обрывков',len(kill)); bmesh.ops.delete(bm,geom=kill,context='VERTS')
def attach(o,H):
    n=H['src']
    with bpy.data.libraries.load(f'{ROOT}/work/blend/en_{n}.blend') as (a,b): b.objects=[n]
    h=b.objects[0]; bpy.context.scene.collection.objects.link(h); X=np.array([v.co for v in h.data.vertices]); s=H['s']; T=M.Translation(V(H['at']))@M.Rotation(math.radians(H.get('rx',0)),4,'X')@M.Rotation(math.radians(H.get('rz',0)),4,'Z')@M.Scale(s,4); h.data.transform(T); h.matrix_world=M.Identity(4); G=glasses(H['glasses']) if 'glasses' in H else []
    for g in G: g.data.transform(T); g.data.uv_layers[0].name='UVMap'
    def cut(ob,z,above,box=None):
        bm=bmesh.new(); bm.from_mesh(ob.data); geom=bm.verts[:]+bm.edges[:]+bm.faces[:]
        if box is None: bmesh.ops.bisect_plane(bm,geom=geom,plane_co=(0,0,z),plane_no=(0,0,1),clear_outer=above,clear_inner=not above)
        else:
            c,r=box; dl=[v for v in bm.verts if (v.co.z>z)==above and (V((v.co.x-c[0],v.co.y-c[1])).length<r)]; bmesh.ops.delete(bm,geom=dl,context='VERTS')
        bm.to_mesh(ob.data); bm.free()
    cut(h,H['zh'],False); 
    if 'drop' in H:
        bm=bmesh.new(); bm.from_mesh(h.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if H['drop'](v.co)],context='VERTS'); (islands(bm,0) if 'bdrop' in H else None); bm.to_mesh(h.data); bm.free()
    if 'fit' in H: H['fit'](h)
    if 'bdrop' in H: # у тела убрать только прежнюю голову, мех и воротник остаются
        bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if H['bdrop'](v.co)],context='VERTS');
        islands(bm,1.25)
        if 'collar' in H: # мягкий ворот прячет стык; цвет берётся с куртки
            (cx,cy,cz),R_,r_,tl,src=H['collar']; uv=bm.loops.layers.uv.active; f0=min(bm.faces,key=lambda f:(f.calc_center_median()-V(src)).length); u0=f0.loops[0][uv].uv.copy(); mi=f0.material_index; nU,nV=40,12; G_=[]
            for i in range(nU):
                a=2*math.pi*i/nU; rr=[]
                for j in range(nV):
                    b=2*math.pi*j/nV; w=1+.10*math.sin(a*7+b*2)+.06*math.sin(a*13-b*3); q=R_+r_*w*math.cos(b); y=-math.cos(a)*q*1.02; rr.append(bm.verts.new((cx+math.sin(a)*q,cy+y,cz+r_*1.35*w*math.sin(b)-y*tl)))
                G_.append(rr)
            for i in range(nU):
                for j in range(nV):
                    f=bm.faces.new((G_[i][j],G_[(i+1)%nU][j],G_[(i+1)%nU][(j+1)%nV],G_[i][(j+1)%nV])); f.smooth=True; f.material_index=mi
                    for l in f.loops: l[uv].uv=u0
            bmesh.ops.recalc_face_normals(bm,faces=[f for f in bm.faces if f.verts[0].index==-1 or f.verts[0] in G_[0]]) if False else None
        bm.to_mesh(o.data); bm.free(); o.data.uv_layers[0].name='UVMap'; h.data.uv_layers[0].name='UVMap'; bpy.ops.object.select_all(action='DESELECT'); h.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.join(); o.data.shade_smooth(); return o
    # тело: ровный срез у шеи с крышкой (цвет крышки — от соседней точки края); низ воротника головы чуть расходится
    c=H.get('bc',H['at'][:2]); z=H['zb']; bm=bmesh.new(); bm.from_mesh(o.data); uv=bm.loops.layers.uv.active; cz,cr=H.get('tilt',(0,0)); nn=V((0,math.sin(math.radians(cr)),math.cos(math.radians(cr))))
    r=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(c[0],c[1],z),plane_no=nn,clear_outer=True); ed=[e for e in r['geom_cut'] if isinstance(e,bmesh.types.BMEdge)]
    nf=bmesh.ops.holes_fill(bm,edges=ed,sides=0)['faces']; u0=None
    for e in ed:
        for f in e.link_faces:
            if f not in nf: u0=f.calc_center_median() and f.loops[0][uv].uv.copy(); break
        if u0: break
    for f in nf:
        for l in f.loops: l[uv].uv=u0
    bm.to_mesh(o.data); bm.free(); print('крышка',len(nf))
    if 'flare' in H:
        zf,k=H['flare']; z0=min(v.co.z for v in h.data.vertices)
        for v in h.data.vertices:
            if v.co.z<zf: t=(zf-v.co.z)/(zf-z0); q=1+(k-1)*t*t; v.co.x=c[0]+(v.co.x-c[0])*q; v.co.y=c[1]+(v.co.y-c[1])*q
    o.data.uv_layers[0].name='UVMap'; h.data.uv_layers[0].name='UVMap'; bpy.ops.object.select_all(action='DESELECT'); h.select_set(True); o.select_set(True); [g.select_set(True) for g in G]; bpy.context.view_layer.objects.active=o; bpy.ops.object.join(); o.data.shade_smooth(); print('head',n,'+',len(X),'вершин'); return o
