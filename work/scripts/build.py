"""blender -b --python build.py -- Z0 Z1 … [--bake] [--lm 2048] [--spp 256] [--pano]
строит зону, печёт свет, пишет game/level/<Z>.glb, <Z>.json, <Z>_lm.exr, <Z>_pano.exr"""
import sys,os,time,json,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,bmesh,numpy as np
from mathutils import Vector,Matrix,Euler
argv=sys.argv[sys.argv.index('--')+1:]
def opt(n,d): return type(d)(argv[argv.index(n)+1]) if n in argv else d
BAKE='--bake' in argv; LM=opt('--lm',2048); SPP=opt('--spp',256); zones=[a for a in argv if a.startswith('Z')]
from kit import *; import level,uvsplit
OUT=ROOT+'/game/level'; os.makedirs(OUT,exist_ok=True); TEX=ROOT+'/work/tex'; MOD=ROOT+'/work/models'
DEF={'potted_plant_01':3200,'potted_plant_02':2400,'vintage_cabinet_01':3000,'old_bed_frame':2600,'electric_stove':2000,'sofa_02':2700,'tent':12000,'alarm_clock_01':300,'russian_food_cans_01':200,'wicker_basket_01':600,'vintage_electric_kettle':700,'pot_enamel_01':500,'potted_plant_04':600,'hanging_picture_frame_01':300,'hanging_picture_frame_02':300,'rubber_duck_toy':400,'concrete_road_barrier_02':900,'office_notepads':300,'snowcat':60000,'skull':30000,'coral_a':6000,'coral_b':5200,'tent':12000,'overhead_crane':9000,'flood_lights':6000,'steel_frame_shelves_03':2600,'cardboard_box_01':500,'clipboard':300,'plastic_crate_01':1400,'plastic_crate_02':1400,'office_notepads':400,'chemistry_set':9000,'portable_generator':3500,'old_military_compressor':6000,'wheelchair_01':5000,'tool_cart':4000,'industrial_storage_cart':3500}
DEFZ={'ZU':{'*':900,'sofa_02':1100,'old_bed_frame':1300,'vintage_cabinet_01':1500,'potted_plant_01':1600,'potted_plant_02':1000,'ArmChair_01':1100,'vintage_day_bed':1100,'wooden_bookshelf_worn':1100,'electric_stove':1100,'drawer_cabinet':900,'hanging_picture_frame_01':120,'hanging_picture_frame_02':120,'alarm_clock_01':150,'pot_enamel_01':300,'russian_food_cans_01':120,'rubber_duck_toy':200,'wicker_basket_01':300,'potted_plant_04':300,'vintage_electric_kettle':400,'office_notepads':120,'painted_wooden_stool':300,'painted_wooden_nightstand':400}}; ZN=''; SUBD={'ZT':3.2,'ZO':3.0,'ZU':1.8}
SKIP={'modular_airduct_rectangular_01'}
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    p=bpy.context.preferences.addons['cycles'].preferences if 'cycles' in bpy.context.preferences.addons else None
    if p: 
        p.compute_device_type='METAL'; p.get_devices(); 
        for d in p.devices: d.use=d.type=='METAL'
def img(path,nc=False):
    i=bpy.data.images.load(path,check_existing=True)
    if nc: i.colorspace_settings.name='Non-Color'
    return i
def material(name):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; d=MATS.get(name,{})
    if name.startswith('D_'):
        p=ROOT+'/game/tex/decals/'+name[2:]+'.png'; b.inputs['Roughness'].default_value=.8; b.inputs['Alpha'].default_value=0
        return m
    b.inputs['Roughness'].default_value=d.get('rough',.7); b.inputs['Metallic'].default_value=d.get('metal',0.0)
    if 'tex' in d and not d['tex'].startswith('@'):
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=img(f"{TEX}/{d['tex']}/diff.jpg"); h=nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=d.get('sat',1); x=nt.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; x.inputs[7].default_value=(*d.get('tint',[1,1,1]),1)
        nt.links.new(t.outputs[0],h.inputs['Color']); nt.links.new(h.outputs[0],x.inputs[6]); nt.links.new(x.outputs[2],b.inputs['Base Color'])
    elif 'color' in d: b.inputs['Base Color'].default_value=(*d['color'],1)
    elif name=='hazard': b.inputs['Base Color'].default_value=(.45,.33,.03,1)
    if 'emit' in d: b.inputs['Emission Color'].default_value=(*d['emit'],1); b.inputs['Emission Strength'].default_value=d['e']*(.5 if not name.startswith('em_') else 1); m.cycles.emission_sampling='NONE' if name.startswith(('em_','scr')) else 'AUTO'
    if d.get('glass'): b.inputs['Alpha'].default_value=.12
    return m
LIB={}
KITS={'flood_lights':'standing_double_c'} # модель — набор на витрине: берём одну лампу
def lib(name):
    if name in LIB: return LIB[name]
    before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{MOD}/{name}/{name}.gltf'); new=[o for o in bpy.data.objects if o not in before]; ms=[o for o in new if o.type=='MESH' and KITS.get(name,'') in o.name]
    bm=bmesh.new(); mats=[]
    for o in ms:
        me=o.data.copy(); me.transform(o.matrix_world)
        for i,mt in enumerate(o.data.materials):
            if mt not in mats: mats.append(mt)
        idx=[mats.index(mt) for mt in o.data.materials]
        for p in me.polygons: p.material_index=idx[p.material_index] if idx else 0
        bm.from_mesh(me)
    me=bpy.data.meshes.new('lib_'+name); bm.to_mesh(me); bm.free()
    for i,mt in enumerate(mats):
        n='P_'+name+('' if i==0 else '_%d'%i); mt.name=n; me.materials.append(mt)
        info=dict(tex={}); 
        for nd in mt.node_tree.nodes:
            if nd.type=='TEX_IMAGE' and nd.image: 
                f=os.path.basename(bpy.path.abspath(nd.image.filepath)) or nd.image.name; k='diff' if '_diff' in f else 'nor' if '_nor' in f else 'arm' if '_arm' in f or '_rough' in f else 'x'; info['tex'].setdefault(k,f)
        info['alpha']=any(l.to_socket.name=='Alpha' for l in mt.node_tree.links); PROPMATS[n]=dict(model=name,**info)
    for o in new: bpy.data.objects.remove(o,do_unlink=True)
    ob=bpy.data.objects.new('lib_'+name,me); bpy.context.scene.collection.objects.link(ob); tri=sum(len(p.vertices)-2 for p in me.polygons); tgt=DEFZ.get(ZN,{}).get(name,DEFZ.get(ZN,{}).get('*',0)) or DEF.get(name,2200)
    if tri>tgt*1.15:
        md=ob.modifiers.new('d','DECIMATE'); md.ratio=tgt/tri; bpy.context.view_layer.objects.active=ob; ob.select_set(True); bpy.ops.object.modifier_apply(modifier='d'); ob.select_set(False)
    me=ob.data; bpy.data.objects.remove(ob); LIB[name]=me; return me
PROPMATS={}
def twins(b,d=.004): # двусторонние листы: две грани на одних точках. При склейке вершин Blender вторую выбрасывал, и шторы были видны только с улицы — разводим на 4 мм
    S={}; n=0
    for i,f in enumerate(b.f):
        P=[Vector(b.v[k]) for k in f]; k=frozenset(tuple(round(c,4) for c in p) for p in P); N=sum(((P[j-1]-P[0]).cross(P[j]-P[0]) for j in range(2,len(P))),Vector())
        if N.length<1e-9: continue
        N.normalize()
        if k in S and S[k].dot(N)<-.98: j=len(b.v); b.v.extend(tuple(p+N*d) for p in P); b.f[i]=tuple(range(j,j+len(P))); n+=1
        else: S[k]=N
    if n: print(f'[{ZN}] двусторонних пар {n}',flush=True)
def mesh_from(name,buf,sel=None):
    me=bpy.data.meshes.new(name); mats=[]; mi=[]; fs=[]; uv=[]; sm=[]; c=0; loops=[]
    for i,f in enumerate(buf.f):
        n=len(f)
        if sel is None or sel[i]:
            m=buf.m[i]
            if m not in mats: mats.append(m)
            mi.append(mats.index(m)); fs.append(f); uv.extend(buf.uv[c:c+n]); sm.append(buf.sm[i])
        c+=n
    used=sorted({v for f in fs for v in f}); mp={v:i for i,v in enumerate(used)}
    me.from_pydata([buf.v[v] for v in used],[],[[mp[v] for v in f] for f in fs]); 
    for m in mats: me.materials.append(material(m))
    me.polygons.foreach_set('material_index',mi); me.polygons.foreach_set('use_smooth',sm); u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',np.array(uv,dtype=np.float32).ravel()); me.update()
    ob=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(ob); return ob
def act(ob): 
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active=ob
def g(p): return [round(p[0],4),round(p[2],4),round(-p[1],4)]
def build(zn):
    global ZN; ZN=zn; t0=time.time(); reset(); LIB.clear(); PROPMATS.clear(); Z=level.ALL[zn](); twins(Z.b); B=Z.b; V_=np.array(B.v)
    big=[]
    for f in B.f:
        p=V_[list(f)]; e=[np.linalg.norm(p[i]-p[i-1]) for i in range(len(f))]; ar=np.linalg.norm(np.cross(p[1]-p[0],p[2]-p[0])); big.append(ar>.45 and min(e)>.28)
    big=[(b or B.m[i] in ('ice','ice_lake','snow','rock','seabed','basalt','bone','hull_red','hull_dark','hull_deck')) and not B.m[i].startswith('em_') and B.m[i]!='snowfar' for i,b in enumerate(big)]
    A=mesh_from(zn+'_lm',B,big); D=mesh_from(zn+'_vc',B,[not b for b in big])
    bm=bmesh.new(); bm.from_mesh(A.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0008); bm.to_mesh(A.data); bm.free()
    bm=bmesh.new(); bm.from_mesh(D.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0004)
    for it in range(5):
        L=[e for e in bm.edges if e.calc_length()>SUBD.get(zn,1.3)]
        if not L: break
        bmesh.ops.subdivide_edges(bm,edges=L,cuts=1,use_grid_fill=False)
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]); bm.to_mesh(D.data); bm.free()
    # пропсы
    objs=[D]; SOL={}
    for (i0,i1,sf,nv) in Z.solid:
        L=SOL.setdefault((sf,nv),[])
        for f in B.f[i0:i1]:
            for k in range(1,len(f)-1): L.extend((B.v[f[0]],B.v[f[k]],B.v[f[k+1]]))
    for p in Z.props:
        if p['name'] in SKIP: continue
        me=lib(p['name']); o=bpy.data.objects.new('p_'+p['name'],me.copy()); bpy.context.scene.collection.objects.link(o); M=Matrix.Translation(p['p'])@Matrix.Rotation(math.radians(p['rot']),4,'Z')@Matrix.Rotation(math.radians(p['tilt'][0]),4,'X')@Matrix.Rotation(math.radians(p['tilt'][1]),4,'Y')@Matrix.Scale(p['s'],4); o.data.transform(M); objs.append(o)
        if p['col']=='mesh':
            q=me.copy(); q.transform(M); q.calc_loop_triangles(); L=SOL.setdefault((p['surf'],True),[]); [L.extend(tuple(q.vertices[i].co) for i in t.vertices) for t in q.loop_triangles]
        if p['col']=='box':
            bb=np.array([v.co for v in me.vertices]); mn,mx=bb.min(0),bb.max(0)
            q=(M).to_quaternion(); s=(mx-mn)*p['s']; c=M@Vector((mn+mx)/2)
            if max(s)<8: Z.cols.append({'c':list(c),'s':[float(max(.04,k)) for k in s],'q':list(q),'surf':'wood' if 'wood' in p['name'] or 'cardboard' in p['name'] else p['surf'],'nav':True})
    for o in objs[1:]: 
        u=o.data.uv_layers
        while len(u)>1: u.remove(u[-1])
        if len(u): u[0].name='UVMap'
        for a in list(o.data.color_attributes): o.data.color_attributes.remove(a)
    act(D); [o.select_set(True) for o in objs]; bpy.ops.object.join()
    # наклейки
    dec=Buf(); 
    for (tx,P) in Z.decals:
        w=(P[1]-P[0]).length; h=(P[3]-P[0]).length; nx=max(1,int(w/.6)); ny=max(1,int(h/.6)); 
        for i in range(nx):
            for j in range(ny):
                pt=lambda a,b:P[0]+(P[1]-P[0])*a+(P[3]-P[0])*b; q=[(i/nx,j/ny),((i+1)/nx,j/ny),((i+1)/nx,(j+1)/ny),(i/nx,(j+1)/ny)]; k=len(dec.v); dec.v.extend([tuple(pt(*c)) for c in q]); dec.f.append((k,k+1,k+2,k+3)); dec.m.append('D_'+tx); dec.sm.append(False); dec.uv.extend(q)
    for (tx,Q,uv) in Z.decal_uv: k=len(dec.v); dec.v.extend([tuple(c) for c in Q]); dec.f.append((k,k+1,k+2,k+3)); dec.m.append('D_'+tx); dec.sm.append(False); dec.uv.extend(uv)
    C=mesh_from(zn+'_dc',dec) if dec.f else None; Gl=mesh_from(zn+'_gl',Z.glass) if Z.glass.f else None
    # UV2
    act(A); u2=A.data.uv_layers.new(name='UV2'); A.data.uv_layers.active=u2; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.0,area_weight=0,correct_aspect=False,scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT'); uvsplit.split(A.data,'UV2'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin_method='FRACTION',margin=2.5/LM,rotate=True); bpy.ops.object.mode_set(mode='OBJECT')
    for o in (D,C):
        if o: a=o.data.color_attributes.new('Col','FLOAT_COLOR','CORNER'); a.data.foreach_set('color',np.full(len(a.data)*4,.35,dtype=np.float32)); o.data.color_attributes.active_color=a; o.data.color_attributes.render_color_index=0
    ar=sum(p.area for p in A.data.polygons); uvd=np.zeros(len(A.data.loops)*2,dtype=np.float32); u2=A.data.uv_layers['UV2']; u2.data.foreach_get('uv',uvd); uvd=uvd.reshape(-1,2); ua=0
    for p in A.data.polygons: q=uvd[p.loop_start:p.loop_start+p.loop_total]; ua+=abs(sum(q[i-1][0]*q[i][1]-q[i][0]*q[i-1][1] for i in range(len(q))))/2
    print(f'[{zn}] lm {len(A.data.polygons)} vc {len(D.data.polygons)} area {ar:.0f}m2 uv {ua:.2f} density {math.sqrt(ua*LM*LM/ar):.1f} tx/m  {time.time()-t0:.1f}s',flush=True)
    A.data.uv_layers.active_index=0
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='GPU'
    if BAKE or '--pano' in argv or '--views' in argv:
        for l in Z.lights:
            if not l['bake']: continue
            ld=bpy.data.lights.new('L','SPOT' if l['kind']=='spot' else 'AREA'); ld.energy=l['w']*(.4 if l['blink'] else 1); ld.color=l['c']
            if l['kind']=='spot': ld.spot_size=math.radians(l['angle']); ld.spot_blend=.6; ld.shadow_soft_size=.25
            if l['kind']=='area': ld.shape='RECTANGLE'; ld.size=l['sx']; ld.size_y=l['sy']
            o=bpy.data.objects.new('L',ld); o.location=l['p']; o.rotation_euler=[math.radians(a) for a in l['rot']]; sc.collection.objects.link(o); o.visible_camera=False; o.visible_glossy=False
            if l['kind']=='area' and l['rot']==[0,0,0] and l['w']<700 and zn not in ('ZX','Z9','ZS','ZE','ZT','ZO','ZG','ZI','ZH'): # слабый свет вверх, чтобы потолок не был чёрным
                l2=bpy.data.lights.new('U','AREA'); l2.energy=l['w']*(.16 if l['blink'] else .42); l2.color=l['c']; l2.shape='RECTANGLE'; l2.size=l['sx']; l2.size_y=l['sy']; o2=bpy.data.objects.new('U',l2); o2.location=(l['p'][0],l['p'][1],l['p'][2]-.12); o2.rotation_euler=(math.pi,0,0); sc.collection.objects.link(o2); o2.visible_camera=False; o2.visible_glossy=False
        w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; amb={'ZX':(.019,.034,.074),'ZS':(.024,.043,.094),'Z9':(.066,.056,.112),'ZA':(.0025,.003,.004),'ZB':(.005,.006,.007),'ZC':(.003,.0035,.0045),'ZE':(.024,.040,.085),'ZT':(.010,.022,.036),'ZU':(.006,.010,.015),'ZV':(.004,.005,.007),'ZO':(.016,.050,.066),'ZG':(.024,.052,.080),'ZI':(.022,.048,.074),'ZH':(.020,.043,.066)}.get(zn,(.006,.007,.009)); w.node_tree.nodes['Background'].inputs[0].default_value=(*amb,1)
        if Gl: Gl.visible_shadow=False; Gl.visible_diffuse=False
        if C: C.visible_shadow=False; C.visible_diffuse=False
    if BAKE:
        im=bpy.data.images.new('LM',LM,LM,float_buffer=True); im.colorspace_settings.name='Non-Color'
        for m in A.data.materials: n=m.node_tree.nodes.new('ShaderNodeTexImage'); n.image=im; m.node_tree.nodes.active=n
        sc.cycles.samples=SPP; sc.cycles.use_denoising=False; sc.cycles.max_bounces=6; sc.cycles.diffuse_bounces=5; sc.cycles.sample_clamp_indirect=6; bk=sc.render.bake; bk.margin=6; bk.use_clear=True; bk.margin_type='EXTEND'
        A.data.uv_layers.active=A.data.uv_layers['UV2']; act(A); t=time.time(); bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},target='IMAGE_TEXTURES',margin=6); A.data.uv_layers.active_index=0; print(f'[{zn}] lightmap {time.time()-t:.0f}s',flush=True)
        a=np.empty(LM*LM*4,dtype=np.float32); im.pixels.foreach_get(a); np.save(f'{ROOT}/work/blend/{zn}_lm.npy',a.reshape(LM,LM,4)[...,:3].astype(np.float16))
        for o in (D,C):
            if not o: continue
            t=time.time(); act(o)
            if o is C:
                for m in o.data.materials: m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=1
            bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},target='VERTEX_COLORS'); print(f'[{zn}] vertex {o.name} {time.time()-t:.0f}s',flush=True)
            if o is C:
                for m in o.data.materials: m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=0
            at=o.data.color_attributes['Col']; a=np.empty(len(at.data)*4,dtype=np.float32); at.data.foreach_get('color',a); a=a.reshape(-1,4); o is D and unbury(o,a,[A,D]); print('  vc mean',a[:,:3].mean(),'p99',np.percentile(a[:,:3],99)); a[:,:3]=np.clip(a[:,:3]/8,0,1)**(1/2.2); a[:,3]=1; at.data.foreach_set('color',a.ravel())
    if '--pano' in argv:
        cam=bpy.data.cameras.new('c'); cam.type='PANO'; 
        try: cam.panorama_type='EQUIRECTANGULAR'
        except Exception: cam.cycles.panorama_type='EQUIRECTANGULAR'
        co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); co.location=PANO[zn][0]; co.rotation_euler=(math.pi/2,0,0); sc.camera=co; sc.render.resolution_x=1024; sc.render.resolution_y=512; sc.render.resolution_percentage=100; sc.cycles.samples=128; sc.cycles.use_denoising=True; sc.view_settings.view_transform='Raw' if False else 'Standard'; sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_depth='16'; sc.render.filepath=f'{ROOT}/work/blend/{zn}_pano.exr'; t=time.time(); bpy.ops.render.render(write_still=True); print(f'[{zn}] pano {time.time()-t:.0f}s',flush=True)
    if '--views' in argv: # быстрые контрольные кадры прямо из Blender
        VW=json.load(open(f'{ROOT}/work/views/{zn}.json')); cam=bpy.data.cameras.new('v'); co=bpy.data.objects.new('v',cam); sc.collection.objects.link(co); sc.camera=co; sc.render.resolution_x=640; sc.render.resolution_y=360; sc.cycles.samples=20; sc.cycles.use_denoising=True; sc.view_settings.view_transform='AgX'; sc.view_settings.exposure=opt('--ev',1.6); sc.render.image_settings.file_format='JPEG'; os.makedirs(f'{ROOT}/work/shots/v_{zn}',exist_ok=True)
        for m in A.data.materials: m.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=0
        for i,v in enumerate(VW): cam.angle=math.radians(v[6] if len(v)>6 else 78); co.location=v[:3]; co.rotation_euler=((Vector(v[3:6])-Vector(v[:3])).to_track_quat('-Z','Y')@__import__('mathutils').Quaternion((0,0,1),math.pi if len(v)>7 and v[7] else 0)).to_euler(); sc.render.filepath=f'{ROOT}/work/shots/v_{zn}/{i:02d}.jpg'; bpy.ops.render.render(write_still=True)
        print(f'[{zn}] кадры {len(VW)}',flush=True)
    # экспорт
    act(A); [o.select_set(True) for o in (D,C,Gl) if o]
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/{zn}.glb',use_selection=True,export_format='GLB',export_image_format='NONE',export_materials='EXPORT',export_apply=False,export_normals=True,export_tangents=False,export_texcoords=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_animations=False,export_skins=False,export_morph=False,export_yup=True)
    def ent(e): 
        e=dict(e); e['p']=g(e['p']); 
        if 's' in e and isinstance(e['s'],list): e['s']=[e['s'][0],e['s'][2],e['s'][1]]
        if 'dir' in e: e['dir']=g(e['dir'])
        if 'route' in e: e['route']=[g(tuple(q)) for q in e['route']]
        return e
    def qg(q): return [round(q[1],5),round(q[3],5),round(-q[2],5),round(q[0],5)] # x,y,z,w
    J=dict(name=zn,cols=[dict(c=g(c['c']),s=[round(c['s'][0],4),round(c['s'][2],4),round(c['s'][1],4)],q=qg(c['q']),surf=c['surf']) for c in Z.cols],ents=[ent(e) for e in Z.ents],lights=[dict(p=g(l['p']),c=l['c'],w=l['w'],rng=l['rng'],dyn=l['dyn'],blink=l['blink'],kind=l['kind'],angle=l['angle'],a=round(l['sx']*l['sy'],2),d=g(tuple(Euler([math.radians(a) for a in l['rot']]).to_matrix()@Vector((0,0,-1))))) for l in Z.lights],dark=Z.darks,rooms=[[min(a,d),b2,min(-b,-e),max(a,d),c2,max(-b,-e)] for (a,b,b2,d,e,c2) in Z.rooms],trimesh=Z.trimesh,propmats=PROPMATS,pano=dict(c=g(PANO[zn][0]),mn=g(PANO[zn][1]),mx=g(PANO[zn][2])))
    for f in __import__('glob').glob(f'{OUT}/{zn}_*.col'): os.remove(f)
    J['tri']=[]
    for k,((sf,nv),L) in enumerate(SOL.items()): a=np.array(L,dtype=np.float32); a=np.stack([a[:,0],a[:,2],-a[:,1]],1); a.tofile(f'{OUT}/{zn}_{k}.col'); J['tri'].append(dict(f=f'{zn}_{k}.col',surf=sf,nav=nv)); print(f'[{zn}] col {sf} {len(a)//3} tris',flush=True)
    if Z.trimesh: J['cave']=[round(float(x),3) for f,mm in zip(B.f,B.m) if mm in('ice','snow','rock') and len(f)==4 for idx in (0,1,2,0,2,3) for x in g(B.v[f[idx]])]
    json.dump(J,open(f'{OUT}/{zn}.json','w')); print(f'[{zn}] done {time.time()-t0:.0f}s cols {len(Z.cols)} ents {len(Z.ents)} lights {len(Z.lights)}',flush=True)
def unbury(o,col,rest):
    """вершинный свет: угол грани, утопленный в соседней детали, запекается чёрным и тянет тень на всю грань; берём средний цвет открытых углов"""
    from mathutils.bvhtree import BVHTree
    V=[]; F=[]
    for q in rest: k=len(V); V.extend(tuple(v.co) for v in q.data.vertices); F.extend(tuple(k+i for i in p.vertices) for p in q.data.polygons)
    T=BVHTree.FromPolygons(V,F); me=o.data; lum=col[:,:3].mean(1); n=0; todo=[]; acc={}; at={}
    for p in me.polygons: # запекание изредка даёт соседним треугольникам в общей вершине разный свет: верим светлому, если грани лежат почти в одной плоскости
        for i in p.loop_indices: at.setdefault(me.loops[i].vertex_index,[]).append((i,p.normal))
    src={}
    for L in at.values():
        if len(L)<2: continue
        m=max(lum[i] for i,_ in L)
        for i,N in L:
            if lum[i]>=.55*m: continue
            j=max((k for k,K in L if K.dot(N)>.95),key=lambda k:lum[k])
            if lum[i]<.55*lum[j]: src[i]=j
    old=col.copy()
    for i,j in src.items(): col[i,:3]=old[j,:3]; n+=1
    lum=col[:,:3].mean(1); print('  разнобой в вершинах',n); n=0
    for p in me.polygons:
        l=lum[p.loop_start:p.loop_start+p.loop_total]
        if l.min()>.5*l.max(): continue
        c=p.center; N=p.normal; bad=[]; ok=[]; kn=(round(N.x*4),round(N.y*4),round(N.z*4))
        for i in range(p.loop_start,p.loop_start+p.loop_total):
            vi=me.loops[i].vertex_index; q=me.vertices[vi].co.lerp(c,.02)+N*.003; h=T.ray_cast(q,N,1.5); (bad if h[0] and (h[3]<.02 or h[1].dot(N)>.05) else ok).append((i,(vi,)+kn))
        if bad and ok:
            m=np.mean([col[i,:3] for i,_ in ok],0)
            for i,k in bad:
                if lum[i]<.6*m.mean(): a=acc.setdefault(k,[np.zeros(3),0]); a[0]+=m*p.area; a[1]+=p.area; todo.append((i,k))
    for i,k in todo: col[i,:3]=acc[k][0]/max(acc[k][1],1e-9); n+=1 # одна вершина — один цвет во всех треугольниках грани, без изломов
    print('  утопленных углов',n,flush=True)
PANO={'Z0':((0,4,1.7),(-5,0,0),(5,8,3.2)),'Z1':((0,20,1.6),(-1.6,8.6,0),(13.4,29.2,3)),'Z2':((19,27,1.8),(14,18,0),(34,34,4.2)),'Z3':((30,49.5,-2.6),(28.7,34.6,-4),(31.3,55.4,-1.4)),'Z4':((33.5,72.5,-5),(16,56,-9),(46,80,3)),'Z5':((0,74,-6),(-10,62,-9),(14,84,-1.6)),'Z6':((-4,106,-6),(-19,86,-22),(11,127,3)),'Z7':((-4,131,-7.3),(-8,127.6,-9),(0,135,-5.7)),'Z8':((-4,152,-5),(-24,136,-9),(16,176,10)),'ZA':((1200,17,3.4),(1188,0,0),(1212,34,8)),'ZB':((1196,44,6.2),(1188,34.3,4),(1212,50,8.4)),'ZC':((1200,68,5.2),(1188,60,-1.3),(1212,98,9.4)),'ZD':((1200,99.5,9.6),(1191,90,8),(1209,112,14.7)),'ZE':((1200,130,11),(1100,60,0),(1300,230,80)),'ZT':((1698,4,5),(1600,-100,0),(1800,120,48)),'ZU':((1676.5,39,8.4),(1646,20,0),(1745,60,19)),'ZV':((1664,-2,2.6),(1650,-16,.6),(1678,12,4.6)),'ZO':((1712,-12,30),(1600,-100,0),(1800,120,48)),'ZG':((2200,20,14),(2160,-20,-14),(2240,112,42)),'ZI':((2200,140,14),(2160,96,-14),(2240,190,42)),'ZH':((2200,211,14),(2172,186,-8),(2228,240,36)),'ZX':((400,-10,3),(300,-100,0),(500,100,80)),'ZS':((800,-14,4),(700,-104,0),(900,96,80)),'Z9':((-400,8,4),(-447,-59,0),(-353,58,34))}
for z in zones: build(z)
