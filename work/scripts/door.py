"""blender -b --factory-startup -P work/scripts/door.py -- slide|blast — створка двери: рама, рёбра, болты, краска со сколами → запечённые карты и game/models/door_<k>.glb
Створка правая: внутренняя кромка со стороны −X. Левая в игре — та же, повёрнутая на 180°."""
import bpy,math,random,sys,os; from mathutils import Vector as V,Matrix; R=os.path.abspath(os.path.dirname(__file__)+'/../..'); random.seed(3); K=sys.argv[sys.argv.index('--')+1]
sys.path.append(R+'/work/ml/env/lib/python3.13/site-packages'); from PIL import Image,ImageDraw,ImageFont; import numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; SL=K=='slide'; W,Hh,T=(1.0,2.4,.12) if SL else (2.0,3.6,.34); TX=2048
f=lambda n,s:ImageFont.truetype(f'{R}/game/fonts/{n}.ttf',s); PX=700; I=Image.new('L',(int(W*PX),int(Hh*PX)),0); d=ImageDraw.Draw(I)
def tx(cx,z,t,s): fo=f('Russo',int(s*PX)); w=d.textlength(t,font=fo); d.text((cx*PX-w/2,(Hh-z)*PX),t,font=fo,fill=255)
if SL: tx(.505,1.292,'СТ. ПОЛЫНЬЯ-4',.052); tx(.505,1.228,'ДВЕРЬ АВТОМАТИЧЕСКАЯ',.040); tx(.48,2.17,'ГЕРМОЗОНА',.078)
else: tx(1.12,3.215,'ГЕРМОЗАТВОР',.150); tx(1.12,.832,'НЕ СТОЯТЬ В ПРОЁМЕ',.092)
I.save(f'{R}/work/tex/door_{K}.png')
def mat(n,paint,hz=False,bare=False,rub=False,glass=False):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; N.clear(); O=N.new('ShaderNodeOutputMaterial'); E=N.new('ShaderNodeEmission'); L.new(E.outputs[0],O.inputs[0])
    val=lambda v:(lambda q:(setattr(q.outputs[0],'default_value',v),q.outputs[0])[1])(N.new('ShaderNodeValue'))
    def rgb(c): q=N.new('ShaderNodeRGB'); q.outputs[0].default_value=(*c,1); return q.outputs[0]
    def M(op,a,b=None,c=None,cl=False):
        q=N.new('ShaderNodeMath'); q.operation=op; q.use_clamp=cl
        for i,x in enumerate((a,b,c)):
            if x is None: continue
            if isinstance(x,(int,float)): q.inputs[i].default_value=x
            else: L.new(x,q.inputs[i])
        return q.outputs[0]
    def ss(x,a,b): q=N.new('ShaderNodeMapRange'); q.interpolation_type='SMOOTHSTEP'; L.new(x,q.inputs[0]); q.inputs[1].default_value=a; q.inputs[2].default_value=b; return q.outputs[0]
    def mix(k,a,b,t='MIX'): q=N.new('ShaderNodeMixRGB'); q.blend_type=t; (L.new(k,q.inputs[0]) if not isinstance(k,(int,float)) else setattr(q.inputs[0],'default_value',k)); L.new(a,q.inputs[1]); L.new(b,q.inputs[2]); return q.outputs[0]
    tc=N.new('ShaderNodeTexCoord').outputs['Object']; sp=N.new('ShaderNodeSeparateXYZ'); L.new(tc,sp.inputs[0]); X,Y,Z=sp.outputs
    def noise(s,det=8,v=tc,ro=.6): q=N.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=s; q.inputs['Detail'].default_value=det; q.inputs['Roughness'].default_value=ro; L.new(v,q.inputs[0]); return q.outputs[0]
    mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,.045); L.new(tc,mp.inputs[0]); n1,n2,n3,st=noise(2.3),noise(34,10),noise(8.5,12,ro=.68),noise(26,5,mp.outputs[0])
    bv=N.new('ShaderNodeBevel'); bv.samples=8; bv.inputs[0].default_value=.011 if SL else .02; ge=N.new('ShaderNodeNewGeometry'); dt=N.new('ShaderNodeVectorMath'); dt.operation='DOT_PRODUCT'; L.new(bv.outputs[0],dt.inputs[0]); L.new(ge.outputs['Normal'],dt.inputs[1]); edge=ss(M('SUBTRACT',1,dt.outputs['Value']),.015,.22)
    low=ss(Z,.75 if SL else 1.1,0)
    w=M('ADD',M('MULTIPLY',edge,.62),M('ADD',M('MULTIPLY',M('SUBTRACT',n3,.5),1.45),M('MULTIPLY',low,.13))); w=M('ADD',w,M('MULTIPLY',M('SUBTRACT',n2,.5),.45))
    chip=ss(w,.225,.26); rustk=ss(w,.15,.255); bk=ss(w,.33,.42)
    pc=rgb(paint)
    if hz: s=M('FRACT',M('MULTIPLY',M('ADD',X,Z),4.6 if SL else 2.6)); pc=mix(ss(s,.488,.512),rgb((.62,.36,.025)),rgb((.018,.018,.02)))
    pc=mix(1,pc,(lambda q:q)(mix(ss(n1,.3,.72),rgb((.74,.74,.76)),rgb((1.12,1.1,1.06)))),'MULTIPLY')
    if not hz:
        uv=N.new('ShaderNodeUVMap'); uv.uv_map='st'; s=N.new('ShaderNodeTexImage'); s.image=bpy.data.images.load(f'{R}/work/tex/door_{K}.png',check_existing=True); s.extension='CLIP'; s.image.colorspace_settings.name='Non-Color'; L.new(uv.outputs[0],s.inputs[0]); pc=mix(M('MULTIPLY',s.outputs[0],M('MULTIPLY',ss(n2,.30,.42),.93)),pc,rgb((.70,.68,.60)))
    ru=mix(n2,rgb((.10,.032,.012)),rgb((.27,.105,.035))); steel=mix(n1,rgb((.16,.165,.17)),rgb((.34,.34,.345)))
    c=mix(M('MULTIPLY',ss(st,.53,.70),M("MULTIPLY",ss(n1,.38,.58),.72)),pc,ru); c=mix(rustk,c,ru); c=mix(bk,c,steel); c=mix(M('MULTIPLY',low,M('MULTIPLY',ss(n3,.25,.7),.55)),c,rgb((.035,.03,.024)))
    ro=M('ADD',M('ADD',.40,M('MULTIPLY',n2,.16)),M('ADD',M('MULTIPLY',rustk,.34),M('MULTIPLY',bk,-.42))); me=M('MULTIPLY',bk,.85); hgt=M('ADD',M('MULTIPLY',chip,-1),M('MULTIPLY',n2,.16))
    if bare: c=mix(ss(n3,.52,.68),steel,ru); ro=M('ADD',.30,M('MULTIPLY',n3,.4)); me=M('SUBTRACT',.9,M('MULTIPLY',ss(n3,.52,.68),.8)); hgt=M('MULTIPLY',st,.35)
    if rub: c=mix(n2,rgb((.010,.010,.011)),rgb((.035,.034,.033))); ro=val(.72); me=val(0); hgt=M('MULTIPLY',n2,.3)
    if glass: c=mix(ss(n3,.45,.8),rgb((.012,.022,.026)),rgb((.07,.08,.075))); ro=M('ADD',.05,M('MULTIPLY',ss(n3,.4,.8),.5)); me=val(0); hgt=val(0)
    bm=N.new('ShaderNodeBump'); bm.inputs['Distance'].default_value=.0016; bm.inputs['Strength'].default_value=.9; L.new(hgt,bm.inputs['Height']); L.new(bv.outputs[0],bm.inputs['Normal']); D=N.new('ShaderNodeBsdfDiffuse'); L.new(bm.outputs[0],D.inputs['Normal'])
    m['x']=1; return m,{'c':c,'r':ro,'m':me,'E':E,'D':D,'O':O,'L':L}
B=mat('paint',(.085,.155,.20) if SL else (.56,.34,.045)); Dk=mat('dark',(.095,.105,.11) if SL else (.13,.135,.135)); HZ=mat('hz',(1,1,1),hz=True); BR=mat('bare',(.3,.3,.3),bare=True); RB=mat('rub',(0,0,0),rub=True); GL=mat('gl',(0,0,0),glass=True); obs=[]
def add(o,m,M=Matrix()): o.data.transform(M); o.data.materials.append(m[0]); obs.append(o); return o
def box(c,s,m=B,bev=.006,rot=None,cut=True,seg=1):
    """cut — убрать грань, прижатую к сердцевине (обращённую к y=0)"""
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; s=V(s); o.data.transform(Matrix.Diagonal((*s,1)))
    if bev: md=o.modifiers.new('b','BEVEL'); md.width=bev; md.segments=seg; bpy.ops.object.modifier_apply(modifier='b')
    if cut and abs(c[1])>.001:
        import bmesh; b=bmesh.new(); b.from_mesh(o.data); sg=1 if c[1]<0 else -1; bmesh.ops.delete(b,geom=[q for q in b.faces if q.normal.y*sg>.6],context='FACES'); b.to_mesh(o.data)
    return add(o,m,Matrix.Translation(V(c))@(rot or Matrix()))
def bolt(x,y,z,r=.011,m=BR):
    bpy.ops.mesh.primitive_cylinder_add(vertices=6,radius=r,depth=r*.9,end_fill_type='TRIFAN'); s=-1 if y<0 else 1; return add(bpy.context.object,m,Matrix.Translation((x,y+s*r*.35,z))@Matrix.Rotation(math.pi/2,4,'X')@Matrix.Rotation(random.random(),4,'Z'))
def cyl(a,b,r,m=BR,n=14): a,b=V(a),V(b); v=b-a; bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=v.length); return add(bpy.context.object,m,Matrix.Translation((a+b)/2)@v.to_track_quat('Z','Y').to_matrix().to_4x4())
x0,x1=-W/2,W/2
if SL:
    core=.066; box((0,0,Hh/2),(W,core,Hh),Dk,.003,cut=False)
    for s in(-1,1):
        y=s*(core/2+.0135); th=.027
        box((x0+.055,y,Hh/2),(.11,th,Hh),HZ,.006); box((x1-.05,y,Hh/2),(.10,th,Hh),B,.006)
        for z,hh in((.06,.12),(1.13,.10),(Hh-.055,.11)): box((x0+.11+(W-.21)/2,y,z),(W-.21,th-.002,hh),B,.006)
        box((x0+.11+(W-.21)/2,s*(core/2+.006),1.25),(W-.23,.012,.15),B,.004) # шильд под надпись
        for i in range(6): z=.225+i*.147; cyl((x0+.135,s*(core/2-.004),z),(x1-.125,s*(core/2-.004),z),.030,Dk,12)
        # окно в раме
        wx,wz,ww,wh=.03,1.66,.30,.56
        for dx in(-1,1): box((wx+dx*(ww/2+.02),y,wz),(.04,th+.004,wh+.08),B,.007)
        for dz in(-1,1): box((wx,y,wz+dz*(wh/2+.02)),(ww,th+.004,.04),B,.007)
        box((wx,s*(core/2+.003),wz),(ww,.006,wh),GL,0)
        for i in(1,2,3): cyl((wx-ww/2,s*(core/2+.014),wz-wh/2+wh*i/4),(wx+ww/2,s*(core/2+.014),wz-wh/2+wh*i/4),.006,BR,8)
        box((x0+.20,s*(core/2+.022),1.62),(.05,.044,.34),BR,.010); box((x0+.20,s*(core/2+.012),1.62),(.085,.024,.42),Dk,.006) # ручка
        box((x1-.20,s*(core/2+.016),1.95),(.12,.032,.17),Dk,.008); box((x1-.20,s*(core/2+.034),1.985),(.07,.008,.05),GL,.002)
        for z in(.2,.62,1.04,1.46,1.88,2.28):
            for x in(x0+.025,x1-.022,): bolt(x,s*(core/2+.027),z)
        for z in(.06,1.13,Hh-.055):
            for x in(-.30,-.08,.14,.36): bolt(x,s*(core/2+.026),z,.009)
    box((x0-.004,0,Hh/2),(.016,.06,Hh-.01),RB,.005,cut=False)
else:
    core=.20; box((0,0,Hh/2),(W,core,Hh),Dk,.006,cut=False)
    for s in(-1,1):
        y=s*(core/2+.035); th=.07
        box((x0+.13,y,Hh/2),(.26,th,Hh),HZ,.014); box((x1-.11,y,Hh/2),(.22,th,Hh),B,.014)
        for z,hh in((.13,.26),(Hh-.13,.26)): box((.02,y,z),(W-.48,th-.004,hh),B,.014)
        for z in(1.22,2.38): # двутавровые балки
            box((.02,s*(core/2+.05),z),(W-.48,.10,.13),B,.012); box((.02,s*(core/2+.108),z),(W-.30,.022,.24),B,.008)
            for i in range(9): bolt(x0+.32+i*.17,s*(core/2+.119),z+.075,.017); bolt(x0+.32+i*.17,s*(core/2+.119),z-.075,.017)
        for zz in((.30,1.07),(1.40,2.23),(2.56,3.30)): # трапецеидальные рёбра панелей
            n=7; pw=(W-.52)/n
            for i in range(n): box((x0+.28+pw*(i+.5),s*(core/2+.016),(zz[0]+zz[1])/2),(pw*.52,.034,zz[1]-zz[0]-.03),Dk,.012)
        # таблички под надписи
        box((.12,s*(core/2+.040),3.12),(1.30,.016,.27),B,.004); box((.12,s*(core/2+.040),.78),(1.32,.016,.17),B,.004)
        # штурвал запора
        cx,cz=-.10,1.80; cyl((cx,s*core/2,cz),(cx,s*(core/2+.17),cz),.055,BR,16); cyl((cx,s*core/2,cz),(cx,s*(core/2+.055),cz),.17,B,24)
        bpy.ops.mesh.primitive_torus_add(major_segments=32,minor_segments=8,major_radius=.27,minor_radius=.021); add(bpy.context.object,HZ if 0 else B,Matrix.Translation((cx,s*(core/2+.15),cz))@Matrix.Rotation(math.pi/2,4,'X'))
        for k in range(5): a=k*math.tau/5+.3; cyl((cx,s*(core/2+.15),cz),(cx+math.cos(a)*.27,s*(core/2+.15),cz+math.sin(a)*.27),.014,BR,8)
        # ригели и тяги
        for z in(1.62,1.98): cyl((x0+.0,s*(core/2+.045),z),(cx-.10,s*(core/2+.045),z),.030,BR,14); box((x0+.33,s*(core/2+.045),z),(.10,.09,.11),B,.012)
        cyl((x1-.36,s*(core/2+.055),1.48),(x1-.36,s*(core/2+.055),2.14),.045,B,16); cyl((x1-.36,s*(core/2+.055),1.36),(x1-.36,s*(core/2+.055),2.30),.022,BR,12)
        for i in range(11):
            for x in(x0+.045,x1-.045): bolt(x,s*(core/2+.07),.17+i*.327,.018)
        for z in(.13,Hh-.13):
            for i in range(7): bolt(x0+.36+i*.21,s*(core/2+.068),z,.018)
    for i in range(6): box((x0-.02,0,.35+i*.58),(.05,.12,.26),BR,.012,cut=False) # зубья замка
    box((x0-.003,0,Hh/2),(.012,.17,Hh-.02),RB,.004,cut=False)
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active=obs[0]; bpy.ops.object.join(); o=bpy.context.object; me=o.data; print('TRIS',sum(len(p.vertices)-2 for p in me.polygons))
while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
st=me.uv_layers.new(name='st')
for p in me.polygons:
    for li in p.loop_indices:
        c=me.vertices[me.loops[li].vertex_index].co; st.data[li].uv=((c.x if p.normal.y<0 else -c.x-.0)/W+.5,c.z/Hh) if abs(p.normal.y)>.7 else (-1,-1)
# на обороте створки кромка с другой стороны: надпись сдвигаем зеркально, чтобы не попадала на полосы
sh=(.005 if SL else .12)*2/W
for p in me.polygons:
    if p.normal.y>.7:
        for li in p.loop_indices: st.data[li].uv.x+=sh
bk=me.uv_layers.new(name='bake'); me.uv_layers.active=bk; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.0016,area_weight=0); bpy.ops.object.mode_set(mode='OBJECT')
sc.render.engine='CYCLES'; pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='METAL'; pr.get_devices(); [setattr(x,'use',True) for x in pr.devices]; sc.cycles.device='GPU'; sc.cycles.samples=24; sc.render.bake.margin=8; w=bpy.data.worlds.new('w'); sc.world=w; w.light_settings.distance=.35
MS=[B,Dk,HZ,BR,RB,GL]
def bake(ty,cs,ch=None,sm=8):
    sc.cycles.samples=sm; im=bpy.data.images.new(ty+(ch or ''),TX,TX,float_buffer=True); im.colorspace_settings.name='Non-Color' if ty!='EMIT' or ch!='c' else 'Linear Rec.709'
    for m,k in MS:
        N=m.node_tree.nodes; n=N.new('ShaderNodeTexImage'); n.image=im; N.active=n; [setattr(q,'select',False) for q in N]; n.select=True; L=k['L']
        if ch: L.new(k[ch],k['E'].inputs[0]); L.new(k['E'].outputs[0],k['O'].inputs[0])
        else: L.new(k['D'].outputs[0],k['O'].inputs[0])
    for u in me.uv_layers: u.active_render=(u.name=='bake')
    bpy.ops.object.bake(type=ty); a=np.empty(TX*TX*4,np.float32); im.pixels.foreach_get(a); return a.reshape(TX,TX,4)[::-1,:,:3].copy()
C=bake('EMIT','','c',16); Ro=bake('EMIT','','r',8)[...,0]; Me=bake('EMIT','','m',8)[...,0]; N_=bake('NORMAL','',None,32); A=np.clip(bake('AO','',None,48)[...,0],0,1)
C=np.clip(C,0,1)*(.42+.58*A[...,None]); C=np.where(C<=.0031308,C*12.92,1.055*np.power(np.maximum(C,1e-6),1/2.4)-.055); P=f'{R}/game/tex/props/P_door_{K}_'; sv=lambda a,n:Image.fromarray((np.clip(a,0,1)*255+.5).astype('uint8')).save(P+n+'.jpg',quality=91); sv(C,'diff'); sv(N_,'nor'); sv(np.stack([A,Ro,Me],-1),'arm'); print('mean',C.mean((0,1)))
me.uv_layers.remove(me.uv_layers['st']); me.materials.clear(); m=bpy.data.materials.new(f'P_door_{K}'); m.use_nodes=True; me.materials.append(m); [setattr(p,'material_index',0) for p in me.polygons]
bpy.ops.export_scene.gltf(filepath=f'{R}/game/models/door_{K}.glb',export_format='GLB',export_yup=True,export_apply=True,export_materials='EXPORT',export_image_format='NONE',export_tangents=True,export_animations=False); print('OK door')
