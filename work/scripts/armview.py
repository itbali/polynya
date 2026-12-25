"""проверочные рендеры руки: blender -b work/hands/arm.blend -P armview.py -- набор"""
import bpy,math,sys,os; sys.path.insert(0,(__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+'/work/scripts')
from mathutils import Vector as V,Quaternion,Matrix
import gearlib as G
from gearlib import MATS,ROOT
def shade():
    T=ROOT+'/game/'
    for m in bpy.data.materials:
        m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); b=nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(b.outputs[0],o.inputs[0]); n=m.name.split('.')[0]
        d=MATS.get(n,{}); pre=f'{T}models/tex/{n}' if n.startswith('en_') else f"{T}tex/pbr/{d.get('tex','').lstrip('@')}" if 'tex' in d else f'{T}tex/props/{n}' if n.startswith('P_') else None
        def img(s,nc):
            for e in('jpg','png'):
                p=f'{pre}_{s}.{e}'
                if os.path.exists(p): t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(p,check_existing=True); t.image.colorspace_settings.name='Non-Color' if nc else 'sRGB'; return t
        if pre:
            t=img('diff',False)
            if t:
                mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; hs=nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=d.get('sat',1); nt.links.new(t.outputs[0],hs.inputs['Color']); nt.links.new(hs.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(*d.get('tint',[1,1,1]),1); nt.links.new(mx.outputs[2],b.inputs['Base Color'])
            t=img('arm',True)
            if t: s=nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(t.outputs[0],s.inputs[0]); mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=d.get('rough',.7) if not n.startswith('en_') and not n.startswith('P_') else 1; nt.links.new(s.outputs[1],mu.inputs[0]); nt.links.new(mu.outputs[0],b.inputs['Roughness']); nt.links.new(s.outputs[2],b.inputs['Metallic'])
            t=img('nor',True)
            if t: k=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(t.outputs[0],k.inputs[1]); nt.links.new(k.outputs[0],b.inputs['Normal'])
        elif 'emit' in d: b.inputs['Emission Color'].default_value=(*d['emit'],1); b.inputs['Emission Strength'].default_value=2
        elif 'color' in d: b.inputs['Base Color'].default_value=(*d['color'],1)
def light():
    s=bpy.context.scene; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.6,.7,1); w.node_tree.nodes['Background'].inputs[1].default_value=.45
    for d,e,c in(((-.6,-.5,-1),3.2,(1,.96,.9)),((.9,.2,-.3),1.5,(.6,.8,1)),((.2,1,.3),1.2,(1,.8,.6))): l=bpy.data.lights.new('l','SUN'); l.energy=e; l.color=c; l.angle=.2; o=bpy.data.objects.new('l',l); bpy.context.collection.objects.link(o); o.rotation_euler=V(d).to_track_quat('-Z','Y').to_euler()
def cam(ce,d,sc,path,W=760,H=760,up='Y',ortho=True,lens=35,smp=20):
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=smp; s.cycles.use_denoising=True; s.render.resolution_x=W; s.render.resolution_y=H; s.view_settings.view_transform='AgX'
    try: p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.get_devices(); [setattr(x,'use',True) for x in p.devices]; s.cycles.device='GPU'
    except Exception as e: print(e)
    cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; cd.ortho_scale=sc; cd.clip_start=.001; c=bpy.data.objects.new('c',cd); bpy.context.collection.objects.link(c); d=V(d).normalized(); c.location=V(ce)+d*2; c.rotation_euler=(-d).to_track_quat('-Z',up).to_euler(); s.camera=c; s.render.filepath=path; bpy.ops.render.render(write_still=True)
def bones(a,ang):
    for f,t in ang.items():
        for i in range(3):
            b=a.pose.bones[f'{f}{i+1}']; b.rotation_mode='QUATERNION'; q=Quaternion((1,0,0),math.radians(-t[i]))
            if i==0 and len(t)>3: q=Quaternion((0,0,1),math.radians(t[3]))@Quaternion((0,1,0),math.radians(t[4]))@q
            b.rotation_quaternion=q
def deform(a,n,D): # деформация кости D в координатах покоя
    bpy.context.view_layer.update(); a.pose.bones[n].matrix=D@a.data.bones[n].matrix_local
FIST={'index':(78,95,55),'middle':(80,98,55),'ring':(80,98,55),'pinky':(78,95,50),'thumb':(25,35,40)}; RELAX={'index':(18,22,12),'middle':(24,28,15),'ring':(28,32,17),'pinky':(30,34,18),'thumb':(8,10,12)}
if __name__=='__main__':
    a=bpy.data.objects['arm']; O=bpy.data.objects; shade(); light(); T=ROOT+'/work/hands/v_'; show=lambda *n:[setattr(O[k],'hide_render',k not in n) for k in('skin','glove','sleeve','shirt')]
    if 'hands' in sys.argv:
        for nm,vis in(('skin',('skin','shirt')),('glove',('glove','sleeve'))):
            show(*vis); bones(a,RELAX); bpy.context.view_layer.update()
            cam((.02,0,-.075),(0,-1,0),.33,T+nm+'_back.png',up='Y'); cam((.02,0,-.075),(0,1,0),.33,T+nm+'_palm.png')
            bones(a,FIST); bpy.context.view_layer.update(); cam((.01,.02,-.03),(.6,-1,-.6),.25,T+nm+'_fist.png')
    if 'arm' in sys.argv: # локоть 100°, кисть повёрнута на 80°
        show('glove','sleeve'); bones(a,FIST); P=V((.003,.001,.27)); H=Matrix.Translation(P)@Matrix.Rotation(math.radians(95),4,'X')@Matrix.Translation(-P); Hh=Matrix.Translation(P)@Matrix.Rotation(math.radians(47),4,'X')@Matrix.Translation(-P); R=lambda t: H@Matrix.Translation(P)@Matrix.Rotation(math.radians(t),4,'Z')@Matrix.Translation(-P)
        for n,D in(('elbow',Hh),('fore',H),('mid',R(40)),('twist',R(80)),('hand',R(80))): deform(a,n,D)
        bpy.context.view_layer.update(); cam((.0,.06,.33),(1,-.25,.15),.62,T+'arm_a.png',W=900,H=760); cam((.0,.06,.33),(-.6,-1,-.35),.62,T+'arm_b.png',W=900,H=760)

    if 'tip' in sys.argv: show('skin'); cam((-.03,.0,-.17),(-.1,1,-.35),.09,T+'tip_a.png',W=600,H=600); cam((-.02,.0,-.18),(0,-1,-.1),.09,T+'tip_b.png',W=600,H=600)
