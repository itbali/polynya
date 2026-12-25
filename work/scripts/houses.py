"""Дома, в которые можно войти: толстые стены с проёмами, пол, потолок, окна, двери, лестницы — всё в осях дома (M)"""
import math
from mathutils import Vector,Matrix
from kit import surf_of
def cuts(a0,a1,seg,extra): n=max(1,round((a1-a0)/seg)); return sorted({round(a0+(a1-a0)*i/n,4) for i in range(n+1)}|{round(e,4) for e in extra if a0<e<a1})
def panel(Z,M,w,z0,z1,t,ops=(),mo='corrug',mi='plaster',col=True,seg=1.8,nav=True,outer=True,inset=(0,0)):
    """стена: вдоль +x от 0 до w, снаружи −y, толщина t внутрь (+y). ops: (u0,z0,u1,z1). inset — насколько внутренняя сторона короче у краёв"""
    U=cuts(0,w,99,[q for o in ops for q in (o[0],o[2])]); P=lambda x,y,z:M@Vector((x,y,z)); C=[]
    for a,b in zip(U[:-1],U[1:]): # столбцы между краями проёмов: без узких полос, на которых рвётся карта света
        v=z0
        for (c,d) in sorted([(o[1],o[3]) for o in ops if o[0]-1e-3<(a+b)/2<o[2]+1e-3])+[(z1,z1)]:
            if c-v>.01: C+=[(e,f,g,h_) for e,f in zip(cuts(a,b,seg,())[:-1],cuts(a,b,seg,())[1:]) for g,h_ in zip(cuts(v,c,2.6,())[:-1],cuts(v,c,2.6,())[1:])]
            v=d
    for (a,b,c,d) in C:
        if 1:
            if outer: Z.face([P(a,0,c),P(b,0,c),P(b,0,d),P(a,0,d)],mo,[(a/2,c/2),(b/2,c/2),(b/2,d/2),(a/2,d/2)])
            a2,b2=max(a,inset[0]),min(b,w-inset[1])
            if b2-a2>.01: Z.face([P(b2,t,c),P(a2,t,c),P(a2,t,d),P(b2,t,d)],mi,[(-b2/2,c/2),(-a2/2,c/2),(-a2/2,d/2),(-b2/2,d/2)])
    for (u0,c,u1,d) in ops: # откосы
        Z.face([P(u0,0,c),P(u0,0,d),P(u0,t,d),P(u0,t,c)][::-1],mi); Z.face([P(u1,0,c),P(u1,0,d),P(u1,t,d),P(u1,t,c)],mi)
        if d<z1-.01: Z.face([P(u0,0,d),P(u1,0,d),P(u1,t,d),P(u0,t,d)][::-1],mi)
        if c>z0+.01: Z.face([P(u0,0,c),P(u1,0,c),P(u1,t,c),P(u0,t,c)],mi)
    if col: # коллизии полосами между проёмами
        E=sorted({0,w,*[q for o in ops for q in (o[0],o[2])]}); s=surf_of(mo)
        for a,b in zip(E[:-1],E[1:]):
            h=sorted([(o[1],o[3]) for o in ops if o[0]-1e-3<(a+b)/2<o[2]+1e-3]); v=z0
            for (c,d) in h+[(z1,z1)]:
                if c-v>.02 and b-a>.02: Z.col(a,0,v,b,t,c,s,M,nav)
                v=d
def sides(M,w,d): # оси четырёх стен: s,e,n,w
    R=lambda x,y,a:M@Matrix.Translation((x,y,0))@Matrix.Rotation(math.radians(a),4,'Z'); return dict(s=(R(-w/2,-d/2,0),w),e=(R(w/2,-d/2,90),d),n=(R(w/2,d/2,180),w),w=(R(-w/2,d/2,270),d))
def frame(Z,M,o,t,mat='steel_dark',win=False,glass=None,w=.09):
    """коробка проёма o в стене толщиной t; win — переплёт и остатки стекла"""
    u0,c,u1,d=o
    for (y0,y1) in ((-.05,.03),(t-.03,t+.05)):
        for (a,b,e,f) in ((u0-w,c-(w if win else 0),u0,d+w),(u1,c-(w if win else 0),u1+w,d+w),(u0,d,u1,d+w))+(((u0,c-w,u1,c),) if win else ()): Z.box(a,y0,b,e,y1,f,mat,.0,M=M)
    if win:
        m=(u0+u1)/2; Z.box(m-.022,t/2-.02,c,m+.022,t/2+.02,d,mat,M=M); Z.box(u0,t/2-.02,d-.34,u1,t/2+.02,d-.30,mat,M=M)
        if glass:
            for (a,b) in ((u0,m-.022),(m+.022,u1)): Z.pane([M@Vector((a,t/2,d-.30)),M@Vector((b,t/2,d-.30)),M@Vector((b,t/2,d)),M@Vector((a,t/2,d))],glass)
            r=Z.rng
            for (a,b) in ((u0,m-.022),(m+.022,u1)): # осколки в нижнем углу
                h=r.uniform(.12,.34); k=r.uniform(.3,.8); Z.pane([M@Vector((a,t/2,c)),M@Vector((a+(b-a)*k,t/2,c)),M@Vector((a+(b-a)*k*.4,t/2,c+h*.5)),M@Vector((a,t/2,c+h))],glass)
def leaf(Z,M,o,t,ang,mat='steel_green',inside=True,hinge=0):
    """распахнутая створка двери"""
    u0,c,u1,d=o; w=u1-u0; x=u0 if hinge==0 else u1; D=M@Matrix.Translation((x,t if inside else 0,0))@Matrix.Rotation(math.radians(ang),4,'Z'); s=1 if hinge==0 else -1
    Z.box(min(0,s*w),-.025,c+.02,max(0,s*w),.025,d-.02,mat,.01,M=D,col=True); Z.box(min(s*w-.16*s,s*w-.1*s),-.06,c+1.0,max(s*w-.16*s,s*w-.1*s),.06,c+1.16,'chrome',.006,M=D); [Z.box(min(.12*s,s*(w-.12)),-.04,a,max(.12*s,s*(w-.12)),.04,b,mat,.01,M=D) for a,b in ((c+.22,c+.95),(c+1.25,d-.2))]
def plate(Z,M,x0,y0,x1,y1,z,mat,up=True,col=True,th=.25,seg=1.6,holes=()):
    X=cuts(x0,x1,seg,[q for h in holes for q in (h[0],h[2])]); Y=cuts(y0,y1,seg,[q for h in holes for q in (h[1],h[3])]); t=2.2
    for a,b in zip(X[:-1],X[1:]):
        for c,d in zip(Y[:-1],Y[1:]):
            if any(h[0]<(a+b)/2<h[2] and h[1]<(c+d)/2<h[3] for h in holes): continue
            q=[(a,c),(b,c),(b,d),(a,d)]; q=q if up else q[::-1]; Z.face([M@Vector((x,y,z)) for x,y in q],mat,[(x/t,y/t) for x,y in q])
    if col and not holes: Z.col(x0,y0,z-th if up else z,x1,y1,z if up else z+th,surf_of(mat),M)
def steps(Z,M,x0,x1,y0,y1,z0,z1,n,mat='grate',rail=(0,1)):
    """лестница вдоль +y в осях M; коллизия — наклонная плита"""
    for i in range(n): a,b=y0+(y1-y0)*i/n,y0+(y1-y0)*(i+1)/n; z=z0+(z1-z0)*(i+1)/n; Z.box(x0,min(a,b),z-.05,x1,max(a,b),z,mat,.006,M=M)
    L=math.hypot(y1-y0,z1-z0); a=math.atan2(z1-z0,abs(y1-y0)); sg=1 if y1>y0 else -1; S=M@Matrix.Translation(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2))@Matrix.Rotation(math.pi/2*sg,4,'Z')@Matrix.Rotation(-a,4,'Y'); w=(x1-x0)/2; Z.col(-L/2,-w,-.3,L/2,w,0,'metal',S)
    for k,s in enumerate((-w,w)):
        Z.box(-L/2,s-.03,-.2,L/2,s+.03,.10,'steel_yellow',.0,M=S)
        if k in rail:
            p,q=S@Vector((-L/2,s,0)),S@Vector((L/2,s,0)); up=Vector((0,0,1)); m=max(2,round(L/1.3)); [Z.cyl(p.lerp(q,i/m),p.lerp(q,i/m)+up,.02,'steel_yellow',7,caps=False) for i in range(m+1)]; [Z.cyl(p+up*h,q+up*h,.022,'steel_yellow',7) for h in (1.0,.55)]; [Z.col((x0+x1)/2+s*sg*-1-.04,min(y0+(y1-y0)*i/8,y0+(y1-y0)*(i+1)/8),min(z0+(z1-z0)*i/8,z0+(z1-z0)*(i+1)/8)-.1,(x0+x1)/2+s*sg*-1+.04,max(y0+(y1-y0)*i/8,y0+(y1-y0)*(i+1)/8),z0+(z1-z0)*(i+.5)/8+1.05,'metal',M) for i in range(8)]
def rail(Z,M,pts,z,h=1.0,mat='steel_yellow'):
    for a,b in zip(pts[:-1],pts[1:]):
        A,B=M@Vector((*a,z)),M@Vector((*b,z)); up=M.to_3x3()@Vector((0,0,1)); d=B-A; L=d.length; n=max(1,round(L/1.3)); [Z.cyl(A+d*i/n,A+d*i/n+up*h,.022,mat,7,caps=False) for i in range(n+1)]; [Z.cyl(A+up*k,B+up*k,.022,mat,7) for k in (h,h*.55)]
        Q=Matrix.Translation(A)@Matrix.Rotation(math.atan2(d.y,d.x),4,'Z'); Z.col(0,-.04,0,L,.04,h,'metal',Q)
def bulk(Z,M,x,y,z,mat='em_warm',col=(1,.74,.46),w=60,rng=7,down=True): # лампа-плафон под потолком
    Z.box(x-.32,y-.07,z-.10,x+.32,y+.07,z-.02,'steel_dark',.01,M=M); Z.box(x-.28,y-.05,z-.125,x+.28,y+.05,z-.10,mat,M=M); p=M@Vector((x,y,z-.2)); Z.light(p.x,p.y,p.z,col,w,.5,.16,rng=rng)
def bunk(Z,M,x,y,z,rot=0,r=None):
    """двухъярусная койка"""
    Q=M@Matrix.Translation((x,y,z))@Matrix.Rotation(math.radians(rot),4,'Z')
    for (a,b) in ((-.95,-.4),(.95,-.4),(-.95,.4),(.95,.4)): Z.cyl(Q@Vector((a,b,0)),Q@Vector((a,b,1.75)),.025,'steel_grey',7)
    for h in (.42,1.25):
        Z.box(-.95,-.40,h-.05,.95,.40,h,'steel_dark',M=Q); Z.box(-.92,-.38,h,.92,.38,h+.13,'shirt' if h<1 else 'plaster_white',.05,M=Q); Z.box(-.90,-.26,h+.13,-.52,.26,h+.23,'plaster_white',.05,M=Q); Z.box(-.3,-.41,h+.06,.94,.41,h+.17,'suit' if h>1 else 'glove',.05,M=Q)
    Z.col(-.97,-.42,0,.97,.42,1.5,'wood',Q)
def stove(Z,M,x,y,z,top):
    """печка-буржуйка с трубой в крышу"""
    P=lambda a,b,c:M@Vector((x+a,y+b,z+c)); Z.cyl(P(0,0,.18),P(0,0,.85),.30,'steel_dark',18); [Z.cyl(P(a,b,0),P(a*.8,b*.8,.2),.025,'steel_dark',6) for a,b in ((.22,.22),(-.22,.22),(.22,-.22),(-.22,-.22))]; Z.cyl(P(0,0,.85),P(0,0,.89),.34,'black',18); Z.cyl(P(0,.12,.88),P(0,.12,top-z),.075,'rust',12); Z.box(x-.14,y-.32,z+.34,x+.14,y-.28,z+.60,'black',.01,M=M); Z.box(x-.10,y-.335,z+.38,x+.10,y-.318,z+.54,'em_amber',M=M); Z.col(x-.32,y-.32,z,x+.32,y+.32,z+.9,'metal',M); p=P(0,-.6,.45); Z.light(p.x,p.y,p.z,(1,.42,.12),45,.3,.3,rng=6)
def table(Z,M,x,y,z,w=1.6,d=.8,h=.76,mat='planks'):
    Z.box(x-w/2,y-d/2,z+h-.05,x+w/2,y+d/2,z+h,mat,.012,M=M,col=False); [Z.box(x+a*(w/2-.08)-.03,y+b*(d/2-.08)-.03,z,x+a*(w/2-.08)+.03,y+b*(d/2-.08)+.03,z+h-.05,mat,M=M) for a in (-1,1) for b in (-1,1)]; Z.col(x-w/2,y-d/2,z,x+w/2,y+d/2,z+h,'wood',M)
