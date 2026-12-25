import bpy,math,json,random,os
from mathutils import Vector,Matrix,Euler
ROOT=(__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+''
MATS=json.load(open(ROOT+'/game/data/materials.json'))
def V(*a): return Vector(a)
class Buf:
    def __init__(s): s.v=[]; s.f=[]; s.m=[]; s.uv=[]; s.sm=[]
class Zone:
    def __init__(s,name): s.name=name; s.b=Buf(); s.cols=[]; s.props=[]; s.lights=[]; s.trimesh=[]; s.ents=[]; s.decals=[]; s.glass=Buf(); s.rng=random.Random(hash_(name)); s.solid=[]; s.decal_uv=[]; s.darks=[]; s.rooms=[]
    def solid_from(s,i0,surf,nav=True): s.solid.append((i0,len(s.b.f),surf,nav)) # грани с номера i0 становятся точной коллизией
    # ---- raw
    def face(s,pts,mat,uv=None,smooth=False,buf=None,off=(0,0)):
        b=buf or s.b; i=len(b.v); b.v.extend([tuple(p) for p in pts]); b.f.append(tuple(range(i,i+len(pts)))); b.m.append(mat); b.sm.append(smooth)
        if uv is None:
            t=MATS.get(mat,{}).get('tile',2.0); p=[Vector(q) for q in pts]; n=(p[1]-p[0]).cross(p[2]-p[0]); a=[abs(c) for c in n]
            if a[2]>=a[0] and a[2]>=a[1]: uv=[(q.x/t,q.y/t) for q in p]
            elif a[0]>=a[1]: uv=[((q.y if n.x>0 else -q.y)/t,q.z/t) for q in p]
            else: uv=[((-q.x if n.y>0 else q.x)/t,q.z/t) for q in p]
        b.uv.extend([(u[0]+off[0],u[1]+off[1]) for u in uv])
    def box(s,x0,y0,z0,x1,y1,z1,mat,bev=0.0,col=False,surf=None,skip='',mats=None,M=None):
        """skip: стороны из 'wesnbt' (west x0,east x1,south y0,north y1,bottom,top)"""
        if x0>x1:x0,x1=x1,x0
        if y0>y1:y0,y1=y1,y0
        if z0>z1:z0,z1=z1,z0
        b=min(bev,(x1-x0)*.45,(y1-y0)*.45,(z1-z0)*.45); T=(lambda p:M@Vector(p)) if M else (lambda p:p)
        mm=mats or {}; F=lambda pts,k: k in skip or s.face([T(p) for p in pts],mm.get(k,mat),off=(0.37*(len(s.b.f)%7),0) if M else (0,0))
        i=b
        F([(x0,y0+i,z0+i),(x0,y0+i,z1-i),(x0,y1-i,z1-i),(x0,y1-i,z0+i)],'w'); F([(x1,y0+i,z0+i),(x1,y1-i,z0+i),(x1,y1-i,z1-i),(x1,y0+i,z1-i)],'e')
        F([(x0+i,y0,z0+i),(x1-i,y0,z0+i),(x1-i,y0,z1-i),(x0+i,y0,z1-i)],'s'); F([(x0+i,y1,z0+i),(x0+i,y1,z1-i),(x1-i,y1,z1-i),(x1-i,y1,z0+i)],'n')
        F([(x0+i,y0+i,z0),(x0+i,y1-i,z0),(x1-i,y1-i,z0),(x1-i,y0+i,z0)],'b'); F([(x0+i,y0+i,z1),(x1-i,y0+i,z1),(x1-i,y1-i,z1),(x0+i,y1-i,z1)],'t')
        if b>0:
            cen=Vector(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2))
            def E(pts):
                p=[Vector(q) for q in pts]; n=(p[1]-p[0]).cross(p[2]-p[0]); c=sum(p,Vector())/len(p)
                if n.dot(c-cen)<0: pts=pts[::-1]
                s.face([T(q) for q in pts],mat)
            for (xa,xb) in ((x0,x0+i),(x1,x1-i)):
                for (ya,yb) in ((y0,y0+i),(y1,y1-i)):
                    E([(xa,yb,z0+i),(xb,ya,z0+i),(xb,ya,z1-i),(xa,yb,z1-i)])
                    for (za,zb) in ((z0,z0+i),(z1,z1-i)): E([(xa,yb,zb),(xb,yb,za),(xb,ya,zb)])
                for (za,zb) in ((z0,z0+i),(z1,z1-i)): E([(xa,y0+i,zb),(xa,y1-i,zb),(xb,y1-i,za),(xb,y0+i,za)])
            for (ya,yb) in ((y0,y0+i),(y1,y1-i)):
                for (za,zb) in ((z0,z0+i),(z1,z1-i)): E([(x0+i,ya,zb),(x0+i,yb,za),(x1-i,yb,za),(x1-i,ya,zb)])
        if col: s.col(x0,y0,z0,x1,y1,z1,surf or surf_of(mat),M)
    def col(s,x0,y0,z0,x1,y1,z1,surf='concrete',M=None,nav=True):
        c=Vector(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)); q=(1,0,0,0)
        if M: c=M@c; q=tuple(M.to_quaternion())
        s.cols.append({'c':list(c),'s':[abs(x1-x0),abs(y1-y0),abs(z1-z0)],'q':list(q),'surf':surf,'nav':nav})
    def cyl(s,p0,p1,r,mat,seg=16,r1=None,caps=True,smooth=True,inner=False):
        p0,p1=Vector(p0),Vector(p1); r1=r if r1 is None else r1; d=(p1-p0); L=d.length; d.normalize()
        a=d.orthogonal().normalized(); c=d.cross(a); t=MATS.get(mat,{}).get('tile',2.0); per=max(1,round(2*math.pi*max(r,r1)/t*2)/2)
        R=[(math.cos(2*math.pi*i/seg),math.sin(2*math.pi*i/seg)) for i in range(seg+1)]
        b=s.b; base=len(b.v)
        for (x,y) in R: b.v.append(tuple(p0+(a*x+c*y)*r)); b.v.append(tuple(p1+(a*x+c*y)*r1))
        for i in range(seg):
            q=(base+2*i,base+2*i+2,base+2*i+3,base+2*i+1); u0,u1=i/seg*per,(i+1)/seg*per; uv=[(u0,0),(u1,0),(u1,L/t),(u0,L/t)]
            if inner: q=q[::-1]; uv=uv[::-1]
            b.f.append(q); b.m.append(mat); b.sm.append(smooth); b.uv.extend(uv)
        if caps:
            s.face([p0+(a*x+c*y)*r for x,y in R[:-1]][::-1],mat); s.face([p1+(a*x+c*y)*r1 for x,y in R[:-1]],mat)
    def tube(s,pts,r,mat,seg=12,closed=False):
        """гладкая труба по точкам"""
        P=[Vector(p) for p in pts]; n=len(P); t=MATS.get(mat,{}).get('tile',2.0); b=s.b; base=len(b.v); up=None; dist=0; per=max(.5,round(2*math.pi*r/t*2)/2)
        prev=None; vs=[]
        for i,p in enumerate(P):
            d=(P[min(i+1,n-1)]-P[max(i-1,0)]).normalized()
            if up is None: up=d.orthogonal().normalized()
            up=(up-d*up.dot(d)).normalized(); c=d.cross(up)
            if prev is not None: dist+=(p-prev).length
            prev=p
            for k in range(seg+1):
                an=2*math.pi*k/seg; b.v.append(tuple(p+(up*math.cos(an)+c*math.sin(an))*r)); vs.append((k/seg*per,dist/t))
        for i in range(n-1):
            for k in range(seg):
                q=(base+i*(seg+1)+k,base+i*(seg+1)+k+1,base+(i+1)*(seg+1)+k+1,base+(i+1)*(seg+1)+k); b.f.append(q); b.m.append(mat); b.sm.append(True); b.uv.extend([vs[j-base] for j in q])
    def pipe(s,pts,r,mat,seg=12,flange=2.5,bend=None):
        """ломаная труба со скруглёнными коленами и фланцами"""
        P=[Vector(p) for p in pts]; bend=bend or r*2.2; out=[P[0]]
        for i in range(1,len(P)-1):
            a=(P[i-1]-P[i]).normalized(); c=(P[i+1]-P[i]).normalized(); A=P[i]+a*bend; C=P[i]+c*bend
            for k in range(7): t=k/6; out.append(A*(1-t)**2+P[i]*2*t*(1-t)+C*t*t)
        out.append(P[-1]); s.tube(out,r,mat,seg)
        for i in range(len(P)-1):
            d=P[i+1]-P[i]; L=d.length; u=d.normalized()
            if L<bend*2.5: continue
            k=max(1,int(L/flange)) if flange else 0
            for j in range(k): 
                c=P[i]+u*(bend*1.1+(L-2.2*bend)*(j+.5)/k); s.cyl(c-u*r*.18,c+u*r*.18,r*1.35,mat,seg)
    def cable(s,a,b,sag=.3,r=.02,mat='cable',n=10):
        a,b=Vector(a),Vector(b); s.tube([a.lerp(b,i/n)-Vector((0,0,sag*4*(i/n)*(1-i/n))) for i in range(n+1)],r,mat,6)
    # ---- entities
    def prop(s,name,x,y,z,rot=0,scale=1.0,col='box',surf='metal',tilt=(0,0)):
        if not isinstance(surf,str): tilt,surf=surf,'wood'
        s.props.append(dict(name=name,p=(x,y,z),rot=rot,s=scale,col=col,surf=surf,tilt=tilt))
    def ent(self,type_,x,y,z,rot=0,**k): self.ents.append(dict(t=type_,p=[x,y,z],rot=rot,zone=self.name,**k))
    def dark(s,x0,y0,z0,x1,y1,z1,soft=(.1,.1,.1,.1),k=1.0,yaw=0,c=(0,0)):
        """тёмный объём: внутри свет не поднимается. soft — мягкость краёв x0,x1,y0,y1 в метрах; yaw/c — поворот вокруг точки c"""
        a=math.radians(yaw); mx,my=(x0+x1)/2,(y0+y1)/2; cx=c[0]+mx*math.cos(a)-my*math.sin(a); cy=c[1]+mx*math.sin(a)+my*math.cos(a); sf=list(soft); a%=2*math.pi
        if a>=math.pi: a-=math.pi; sf=[sf[1],sf[0],sf[3],sf[2]]
        s.darks.append(dict(c=[cx,(z0+z1)/2,-cy],h=[(x1-x0)/2,(z1-z0)/2,(y1-y0)/2],s=[sf[0],sf[1],sf[3],sf[2]],k=k,cy=math.cos(a)))
    def den(s,id_,x,y,z,rot=0,via='cave',**k): s.ent('den',x,y,z,rot,id=id_,via=via,**k)
    def light(s,x,y,z,color=(1,.95,.86),power=60,sx=1.2,sy=.15,rot=(0,0,0),kind='area',rng=9,bake=True,dyn=True,blink=0,angle=70,r=.1):
        s.lights.append(dict(p=[x,y,z],c=list(color),w=power,sx=sx,sy=sy,rot=list(rot),kind=kind,rng=rng,bake=bake,dyn=dyn,blink=blink,angle=angle,r=r))
    def rock(s,c,r,mat='rock',top=None,flat=None,seed=0,nu=22,nv=12,amp=.42,cap=.55):
        """глыба: искажённая сфера; flat — срез сверху на высоте z (площадка), top — материал верхних граней"""
        from mathutils import noise as N
        c=Vector(c); r=Vector(r); off=Vector((seed*7.3,seed*3.1,seed*1.7)); G=[]
        for j in range(nv+1):
            th=math.pi*j/nv; row=[]
            for i in range(nu):
                ph=2*math.pi*i/nu; d=Vector((math.sin(th)*math.cos(ph),math.sin(th)*math.sin(ph),math.cos(th))); q=d*1.7+off
                k=1+amp*(N.fractal(q,.7,2.1,4)*.8+(.5-abs(N.noise(q*1.9)))*.55); p=c+Vector((d.x*r.x*k,d.y*r.y*k,d.z*r.z*k))
                if flat is not None: p.z=min(p.z,flat+.04*N.noise(p*1.3))
                row.append(p)
            G.append(row)
        for j in range(nv):
            for i in range(nu):
                a,b,cc,d=G[j][i],G[j+1][i],G[j+1][(i+1)%nu],G[j][(i+1)%nu]
                if (a-d).length<1e-4: P=[a,b,cc]
                elif (b-cc).length<1e-4: P=[a,b,d]
                else: P=[a,b,cc,d]
                n=(P[1]-P[0]).cross(P[2]-P[0]); n=n.normalized() if n.length>1e-9 else Vector((0,0,1)); s.face(P,top if top and n.z>cap else mat,smooth=True)
    def decal(s,tex,c,n,w,h,rot=0,off=.006):
        """плоская наклейка: центр, нормаль"""
        c=Vector(c); n=Vector(n).normalized(); up=Vector((0,0,1)) if abs(n.z)<.9 else Vector((0,1,0)); r=up.cross(n).normalized(); u=n.cross(r)
        if rot: q=Matrix.Rotation(rot,3,n); r=q@r; u=q@u
        c=c+n*off; s.decals.append((tex,[c-r*w/2-u*h/2,c+r*w/2-u*h/2,c+r*w/2+u*h/2,c-r*w/2+u*h/2]))
    def pane(s,pts,mat='glass'): s.face(pts,mat,uv=[(0,0),(1,0),(1,1),(0,1)],buf=s.glass)
    # ---- architecture
    def wall(s,ax,c,a0,a1,z0,z1,mat,openings=(),n=1,split=None,mat2=None,col=True,thick=.3,seg=2.0):
        """вертикальная стена. ax='x' → плоскость x=c, идёт по y; ax='y' → плоскость y=c, идёт по x. n: знак нормали (внутрь). split: высота панели mat/mat2"""
        cuts=sorted({a0,a1,*[o[0] for o in openings],*[o[1] for o in openings]}); surf=surf_of(mat)
        def rect(u0,u1,v0,v1):
            if u1-u0<1e-4 or v1-v0<1e-4: return
            parts=[(v0,v1,mat)]
            if split is not None:
                sp=z0+split; parts=[(v0,min(v1,sp),mat),(max(v0,sp),v1,mat2)] 
            for (p,q,m) in parts:
                if q-p<1e-4: continue
                k=max(1,int(round((u1-u0)/seg)))
                for i in range(k):
                    a,b=u0+(u1-u0)*i/k,u0+(u1-u0)*(i+1)/k
                    P=[(c,a,p),(c,b,p),(c,b,q),(c,a,q)] if ax=='x' else [(b,c,p),(a,c,p),(a,c,q),(b,c,q)]
                    s.face(P if n>0 else P[::-1],m)
            if col:
                d=-thick*n
                if ax=='x': s.col(c,u0,v0,c+d,u1,v1,surf)
                else: s.col(u0,c,v0,u1,c+d,v1,surf)
        for i in range(len(cuts)-1):
            u0,u1=cuts[i],cuts[i+1]; ops=sorted([(o[2],o[3]) for o in openings if o[0]<=u0+1e-6 and o[1]>=u1-1e-6]); v=z0
            for (p,q) in ops: rect(u0,u1,v,p); v=q
            rect(u0,u1,v,z1)
    def floor(s,x0,y0,x1,y1,z,mat,up=True,col=True,seg=3.0,thick=.4,holes=()):
        nx=max(1,int(round((x1-x0)/seg))); ny=max(1,int(round((y1-y0)/seg)))
        xs=sorted({*[x0+(x1-x0)*i/nx for i in range(nx+1)],*[h[0] for h in holes],*[h[2] for h in holes]}); ys=sorted({*[y0+(y1-y0)*i/ny for i in range(ny+1)],*[h[1] for h in holes],*[h[3] for h in holes]})
        for i in range(len(xs)-1):
            for j in range(len(ys)-1):
                a,b,c,d=xs[i],ys[j],xs[i+1],ys[j+1]
                if any(h[0]-1e-5<=a and c<=h[2]+1e-5 and h[1]-1e-5<=b and d<=h[3]+1e-5 for h in holes): continue
                P=[(a,b,z),(c,b,z),(c,d,z),(a,d,z)]; s.face(P if up else P[::-1],mat)
        if col:
            hs=[h for h in holes]; surf=surf_of(mat); dz=-thick if up else thick
            if not hs: s.col(x0,y0,z,x1,y1,z+dz,surf)
            else:
                h=hs[0]
                for (a,b,c,d) in ((x0,y0,x1,h[1]),(x0,h[3],x1,y1),(x0,h[1],h[0],h[3]),(h[2],h[1],x1,h[3])):
                    if c-a>1e-3 and d-b>1e-3: s.col(a,b,z,c,d,z+dz,surf)
    def room(s,x0,y0,x1,y1,z0,z1,fl,wl,ce,ops=None,split=None,wl2=None,ceil=True,floor=True,seg=2.0):
        """ops: {'w':[(a0,a1,z0,z1)],...}"""
        ops=ops or {}
        if floor: s.floor(x0,y0,x1,y1,z0,fl)
        if ceil: s.floor(x0,y0,x1,y1,z1,ce,up=False)
        s.wall('x',x0,y0,y1,z0,z1,wl,ops.get('w',()),1,split,wl2,seg=seg); s.wall('x',x1,y0,y1,z0,z1,wl,ops.get('e',()),-1,split,wl2,seg=seg)
        s.wall('y',y0,x0,x1,z0,z1,wl,ops.get('s',()),1,split,wl2,seg=seg); s.wall('y',y1,x0,x1,z0,z1,wl,ops.get('n',()),-1,split,wl2,seg=seg)
    def trim(s,x0,y0,x1,y1,z,h,d,mat,gaps=None,bev=.01):
        """плинтус/карниз по периметру внутрь комнаты. gaps {'w':[(a,b)]}"""
        gaps=gaps or {}
        def runs(a,b,g):
            c=a; r=[]
            for (p,q) in sorted(g): 
                if p>c: r.append((c,p))
                c=max(c,q)
            if c<b: r.append((c,b))
            return r
        for (a,b) in runs(y0,y1,gaps.get('w',[])): s.box(x0,a,z,x0+d,b,z+h,mat,bev,skip='w')
        for (a,b) in runs(y0,y1,gaps.get('e',[])): s.box(x1-d,a,z,x1,b,z+h,mat,bev,skip='e')
        for (a,b) in runs(x0,x1,gaps.get('s',[])): s.box(a,y0,z,b,y0+d,z+h,mat,bev,skip='s')
        for (a,b) in runs(x0,x1,gaps.get('n',[])): s.box(a,y1-d,z,b,y1,z+h,mat,bev,skip='n')
    def frame(s,ax,c0,c1,a0,a1,z0,z1,mat,w=.16,d=.06,inner='conc_wall',sill=True):
        """проём между двумя стенами: откосы + наличники с обеих сторон"""
        c0,c1=min(c0,c1),max(c0,c1)
        if ax=='x':
            s.face([(c0,a0,z0),(c1,a0,z0),(c1,a0,z1),(c0,a0,z1)][::-1],inner); s.face([(c0,a1,z0),(c1,a1,z0),(c1,a1,z1),(c0,a1,z1)],inner)
            s.face([(c0,a0,z1),(c1,a0,z1),(c1,a1,z1),(c0,a1,z1)][::-1],inner)
            if sill: s.face([(c0,a0,z0),(c1,a0,z0),(c1,a1,z0),(c0,a1,z0)],'checker'); s.col(c0-.02,a0,z0,c1+.02,a1,z0-.4,'metal')
            s.col(c0,a0,z0,c1,a0-.3,z1); s.col(c0,a1,z0,c1,a1+.3,z1); s.col(c0,a0,z1,c1,a1,z1+.3)
            for (c,k) in ((c0,-1),(c1,1)):
                p,q=(c-d,c+.02) if k<0 else (c-.02,c+d)
                s.box(p,a0-w,z0,q,a0,z1+w,mat,.012); s.box(p,a1,z0,q,a1+w,z1+w,mat,.012); s.box(p,a0,z1,q,a1,z1+w,mat,.012)
        else:
            s.face([(a0,c0,z0),(a0,c1,z0),(a0,c1,z1),(a0,c0,z1)],inner); s.face([(a1,c0,z0),(a1,c1,z0),(a1,c1,z1),(a1,c0,z1)][::-1],inner)
            s.face([(a0,c0,z1),(a0,c1,z1),(a1,c1,z1),(a1,c0,z1)],inner)
            if sill: s.face([(a0,c0,z0),(a1,c0,z0),(a1,c1,z0),(a0,c1,z0)],'checker'); s.col(a0,c0-.02,z0,a1,c1+.02,z0-.4,'metal')
            s.col(a0,c0,z0,a0-.3,c1,z1); s.col(a1,c0,z0,a1+.3,c1,z1); s.col(a0,c0,z1,a1,c1,z1+.3)
            for (c,k) in ((c0,-1),(c1,1)):
                p,q=(c-d,c+.02) if k<0 else (c-.02,c+d)
                s.box(a0-w,p,z0,a0,q,z1+w,mat,.012); s.box(a1,p,z0,a1+w,q,z1+w,mat,.012); s.box(a0,p,z1,a1,q,z1+w,mat,.012)
    def tube_light(s,x,y,z,along='x',L=1.3,mat='em_white',color=(1,.93,.82),power=55,blink=0,rng=9,off=False,drop=0):
        w=.32; hx,hy=(L/2,w/2) if along=='x' else (w/2,L/2)
        if drop:
            for k in (-.35,.35): 
                px,py=(x+k*L,y) if along=='x' else (x,y+k*L); s.cyl((px,py,z),(px,py,z-drop),.012,'steel_plain',6,caps=False)
            z-=drop
        s.box(x-hx-.03,y-hy-.03,z-.09,x+hx+.03,y+hy+.03,z,'steel_grey',.015)
        m='black' if off else mat
        for k in (-.08,.08):
            if along=='x': s.cyl((x-hx+.05,y+k,z-.115),(x+hx-.05,y+k,z-.115),.03,m,8)
            else: s.cyl((x+k,y-hy+.05,z-.115),(x+k,y+hy-.05,z-.115),.03,m,8)
        for k in (-1,1):
            if along=='x': s.box(x+k*hx-.03,y-.13,z-.16,x+k*hx+.03,y+.13,z-.08,'steel_grey',.006)
            else: s.box(x-.13,y+k*hy-.03,z-.16,x+.13,y+k*hy+.03,z-.08,'steel_grey',.006)
        if not off: s.light(x,y,z-.17,color,power,L if along=='x' else .28,.28 if along=='x' else L,rng=rng,blink=blink)
    def railing(s,pts,z,h=1.05,mat='steel_yellow',col=True,step=1.5):
        for a,b in zip(pts[:-1],pts[1:]):
            A,B=Vector((*a,z)),Vector((*b,z)); d=B-A; L=d.length; u=d.normalized(); n=max(1,round(L/step))
            for i in range(n+1): p=A+d*i/n; s.cyl(p,p+Vector((0,0,h)),.022,mat,8,caps=False)
            for hh in (h,h*.55): s.cyl(A+Vector((0,0,hh)),B+Vector((0,0,hh)),.024 if hh==h else .016,mat,8)
            nrm=Vector((-u.y,u.x,0)); 
            M=Matrix.Translation(A.lerp(B,.5))@Matrix.Rotation(math.atan2(u.y,u.x),4,'Z')
            s.box(-L/2,-.01,.02,L/2,.01,.14,mat,0,M=M)
            if col: s.cols.append({'c':list(A.lerp(B,.5)+Vector((0,0,h/2))),'s':[L,.08,h],'q':list(M.to_quaternion()),'surf':'metal','nav':True})
    def stairs(s,x0,y0,x1,y1,z0,z1,n,mat='checker',dir='y',side='steel_yellow',rail=True):
        """лестница: по dir от z0 к z1; колайдер — наклонная плита"""
        for i in range(n):
            t0,t1=i/n,(i+1)/n; z=z0+(z1-z0)*(t1 if z1>z0 else t0)
            if dir=='y': s.box(x0,y0+(y1-y0)*t0,z-.05,x1,y0+(y1-y0)*t1,z,mat,.008)
            else: s.box(x0+(x1-x0)*t0,y0,z-.05,x0+(x1-x0)*t1,y1,z,mat,.008)
        run=(y1-y0) if dir=='y' else (x1-x0); L=math.hypot(run,z1-z0); ang=math.atan2(z1-z0,abs(run)); sg=1 if run>0 else -1
        cx,cy=(x0+x1)/2,(y0+y1)/2; W=abs(x1-x0) if dir=='y' else abs(y1-y0)
        yaw=(math.pi/2*sg) if dir=='y' else (0 if sg>0 else math.pi)
        M=Matrix.Translation((cx,cy,(z0+z1)/2))@Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(-ang,4,'Y')
        s.col(-L/2,-W/2,-.3,L/2,W/2,.0,'metal',M)
        for k in (-1,1):
            s.box(-L/2,k*W/2-.03,-.2,L/2,k*W/2+.03,.12,side,.008,M=M)
            if rail:
                a=M@Vector((-L/2,k*W/2,0)); b=M@Vector((L/2,k*W/2,0)); m=max(2,round(L/1.4))
                for i in range(m+1): p=a.lerp(b,i/m); s.cyl(p,p+Vector((0,0,1.0)),.02,side,8,caps=False)
                for hh in (1.0,.55): s.cyl(a+Vector((0,0,hh)),b+Vector((0,0,hh)),.022,side,8)
                q=max(2,round(L/.6)) # перила отвесными секциями: наклонная плита торчала бы за нижнюю ступень и запирала проход
                for i in range(q):
                    p0,p1=a.lerp(b,i/q),a.lerp(b,(i+1)/q); lo=(min(p0.x,p1.x),min(p0.y,p1.y)); hi=(max(p0.x,p1.x),max(p0.y,p1.y)); w=.04
                    s.col(lo[0]-(w if dir=='y' else 0),lo[1]-(0 if dir=='y' else w),min(p0.z,p1.z)-.1,hi[0]+(w if dir=='y' else 0),hi[1]+(0 if dir=='y' else w),(p0.z+p1.z)/2+1.05,'metal')
def hash_(n): return sum(ord(c)*(i+3) for i,c in enumerate(n))
def surf_of(m):
    if any(k in m for k in('steel','checker','grate','rust','factory','corrug','container','shutter','chrome','sheet','hazard','ship','hull','bilge')): return 'metal'
    if 'ice' in m or 'snow' in m: return 'snow'
    if 'tile' in m or 'metlah' in m: return 'tile'
    return 'concrete'
