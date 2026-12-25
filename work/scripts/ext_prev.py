"""Экстерьер станции (меню, вступление, финал): центр x=400. Камеры смотрят на север (+y) с юга."""
import math,random,bmesh,os
from mathutils import Vector,Matrix,noise
from kit import *; from furn import *
WARM=(1,.74,.46); RED=(1,.15,.07); OX,OY=400,0
B=[(0,8,22,9,5,'corrug',0),(-17,2.5,9,7,4,'redsheet',18),(18,3.5,10,8,6.5,'factory',-14),(3,20,12,8,9,'steel_grey',0)]
ROAD=[(-.5,2),(-1,-10),(-2.5,-17),(-7,-28),(-15,-44),(-27,-70),(-40,-110)]
CAT=(9.6,-9.2,-32) # вездеход: x, y, поворот (модель смотрит вдоль −y)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
def seg(p,a,b):
    ax,ay=a; bx,by=b; dx,dy=bx-ax,by-ay; t=min(1,max(0,((p[0]-ax)*dx+(p[1]-ay)*dy)/(dx*dx+dy*dy))); return math.hypot(p[0]-ax-dx*t,p[1]-ay-dy*t)
def droad(x,y): return min(seg((x,y),a,b) for a,b in zip(ROAD[:-1],ROAD[1:]))
def dbox(x,y,b):
    a=math.radians(b[6]); dx,dy=x-b[0],y-b[1]; u=dx*math.cos(a)+dy*math.sin(a); v=-dx*math.sin(a)+dy*math.cos(a); qx,qy=abs(u)-b[2]/2,abs(v)-b[3]/2
    return math.hypot(max(qx,0),max(qy,0))+min(max(qx,qy),0)
def yard(x,y): # площадка перед станцией
    qx,qy=abs(x-1)-13,abs(y+4.5)-8.5; return math.hypot(max(qx+3,0),max(qy+3,0))+min(max(qx+3,qy+3),0)-3
def H(x,y):
    d=math.hypot(x,y); big=noise.fractal(Vector((x*.018,y*.018,3.3)),.9,2.1,5)*5.5*ss(24,70,d)
    wx,wy=x*.94+y*.34,-x*.34+y*.94 # ветер вдоль wx
    sas=(1-abs(noise.noise(Vector((wx*.085,wy*.30,7.7))))*1.6)*.34+noise.noise(Vector((wx*.24,wy*.8,1.2)))*.13+noise.noise(Vector((x*.09,y*.09,9)))*.35
    ys,rd=yard(x,y),droad(x,y); clr=min(ss(0,3.2,ys),ss(1.9,4.6,rd)); h=(big+sas+.12)*clr
    n=.55+.75*max(0,noise.noise(Vector((x*.42,y*.42,4.4)))+.35)
    berm=math.exp(-((ys-1.5)/1.05)**2)*.95*ss(2.6,5.0,rd)+math.exp(-((rd-3.5)/.8)**2)*.5*ss(1,5,ys); h+=berm*n
    db=min(dbox(x,y,b) for b in B); gate=1-math.exp(-((x)/3.6)**4) if y<5 else 1; h+=.95*math.exp(-max(0,db)/1.0)*(.35+.9*max(0,noise.noise(Vector((x*.33,y*.33,8.8)))+.4))*gate
    h+=noise.noise(Vector((x*.9,y*.9,2)))*.035; o=math.hypot(x+9.5,y+21); h*=ss(1.5,5.5,o); h-=1.6*ss(60,100,d)*0
    return h
def snowcap(Z,M,w,d,z,t=.42,seed=0,lip=.22,mat='snow'):
    """снежная шапка с карнизом на прямоугольной крыше"""
    nx,ny=max(6,int(w/.55)),max(5,int(d/.55)); G=[]
    for i in range(nx+1):
        row=[]
        for j in range(ny+1):
            u,v=-w/2+w*i/nx,-d/2+d*j/ny; e=min(u+w/2,w/2-u,v+d/2,d/2-v); q=Vector((u*.45+seed*3.1,v*.45,seed)); k=t*(1-math.exp(-e/.3))*(.8+.55*noise.noise(q))+.05
            if e<.01: # край: свес наружу
                s=lip*(.55+.9*max(0,noise.noise(q*2.3)+.3)); u+=s*(1 if u>w/2-.01 else -1 if u<-w/2+.01 else 0); v+=s*(1 if v>d/2-.01 else -1 if v<-d/2+.01 else 0); k=-.04+.05*noise.noise(q*3)
            row.append(M@Vector((u,v,z+k)))
        G.append(row)
    for i in range(nx):
        for j in range(ny): Z.face([G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1]],mat,smooth=True)
    for i in range(nx): Z.face([G[i+1][0],G[i][0],M@Vector((-w/2+w*i/nx,-d/2,z-.02)),M@Vector((-w/2+w*(i+1)/nx,-d/2,z-.02))],mat,smooth=True)
    for j in range(ny): Z.face([G[0][j],G[0][j+1],M@Vector((-w/2,-d/2+d*(j+1)/ny,z-.02)),M@Vector((-w/2,-d/2+d*j/ny,z-.02))],mat,smooth=True); Z.face([G[nx][j+1],G[nx][j],M@Vector((w/2,-d/2+d*j/ny,z-.02)),M@Vector((w/2,-d/2+d*(j+1)/ny,z-.02))],mat,smooth=True)
def icicles(Z,M,a,b,n,r,skip=None):
    a,b=Vector(a),Vector(b)
    for i in range(n):
        t=r.random(); p=a.lerp(b,t); 
        if skip and skip(p): continue
        q=noise.noise(Vector((p.x*.5,p.y*.5,3)))+.55; L=max(.1,(.12+.75*r.random()**2.2)*q*1.2); p=M@(p+Vector((0,r.uniform(-.03,.03),0))); Z.cyl(p,p-Vector((0,0,L)),.022+L*.045,'icicle',6,r1=.004,caps=False)
def window(Z,M,u,v,z,w,h,lit,r,snow=True):
    """окно с рамой, переплётом и шторкой; стена — плоскость y=v, наружу −y"""
    Z.box(u-w/2,v-.02,z,u+w/2,v+.01,z+h,'em_win' if lit else 'lens_dark',M=M)
    for q in ((u-w/2-.09,z-.09,u+w/2+.09,z),(u-w/2-.09,z+h,u+w/2+.09,z+h+.09),(u-w/2-.09,z,u-w/2,z+h),(u+w/2,z,u+w/2+.09,z+h)): Z.box(q[0],v-.13,q[1],q[2],v,q[3],'steel_dark',.015,M=M)
    Z.box(u-.025,v-.07,z,u+.025,v-.02,z+h,'steel_dark',M=M); Z.box(u-w/2,v-.07,z+h*.62,u+w/2,v-.02,z+h*.62+.04,'steel_dark',M=M)
    if lit and r.random()<.75:
        k=r.randint(3,7); [Z.box(u-w/2+.02,v-.045,z+h-.07*(i+1),u+w/2-.02,v-.028,z+h-.07*i-.022,'plaster_white',M=M) for i in range(k)]
    if lit and r.random()<.5: x0=u+r.uniform(-.3,.2)*w; Z.box(x0,v-.03,z,x0+.16,v-.024,z+r.uniform(.15,.3),'black',.01,M=M)
    if snow: Z.box(u-w/2-.14,v-.22,z-.14,u+w/2+.14,v,z-.09,'steel_dark',.01,M=M); Z.rock(M@Vector((u,v-.12,z-.08)),(w*.62,.12,.10),'snow',None,None,int(u*7+z),14,6,.25)
def bld(Z,b,r,win=None,ice=True,t=.42):
    x,y,w,d,h,m,rot=b; M=T(OX+x,OY+y,0,rot); Z.box(-w/2,-d/2,-1,w/2,d/2,h,m,.05,M=M); Z.box(-w/2-.07,-d/2-.07,-1,w/2+.07,d/2+.07,.42,'conc_dirty',.03,M=M)
    for sx in (-1,1):
        for sy in (-1,1): Z.box(sx*w/2-.09,sy*d/2-.09,.4,sx*w/2+.09,sy*d/2+.09,h,'steel_dark',.02,M=M)
    n=max(2,round(w/3.4)); [Z.box(-w/2+w*i/n-.05,-d/2-.06,.4,-w/2+w*i/n+.05,-d/2,h-.2,'steel_dark',.012,M=M) for i in range(1,n) if abs(-w/2+w*i/n)>2.8 or x!=0]
    Z.box(-w/2-.28,-d/2-.28,h-.16,w/2+.28,d/2+.28,h+.06,'steel_dark',.03,M=M); Z.box(-w/2-.05,-d/2-.05,h*.40,w/2+.05,-d/2,h*.40+.07,'steel_dark',.01,M=M,) if x!=0 else None
    snowcap(Z,M,w+.4,d+.4,h+.06,t,seed=int(abs(x)*3+h)); 
    if ice: icicles(Z,M,(-w/2-.2,-d/2-.27,h-.13),(w/2+.2,-d/2-.27,h-.13),int(w*3.4),r); icicles(Z,M,(-w/2-.27,-d/2,h-.13),(-w/2-.27,d/2,h-.13),int(d*2.2),r)
    for (u,z,ww,hh,lit) in win or (): 
        window(Z,M,u,-d/2,z,ww,hh,lit,r)
        if lit: p=M@Vector((u,-d/2-.55,z+hh*.4)); Z.light(p.x,p.y,p.z,WARM,34,ww*.8,hh*.8,(-80,0,rot),rng=6)
    return M
def lamp(Z,x,y,rot=0,h=5.4,w=250):
    z=H(x,y); M=T(OX+x,OY+y,z,rot); Z.box(-.22,-.22,-.6,.22,.22,.28,'conc_dirty',.03,M=M); Z.cyl(M@Vector((0,0,.2)),M@Vector((0,0,h)),.085,'steel_grey',12,r1=.055); Z.tube([M@Vector((0,-1.15*math.sin(t*math.pi/2/7),h-.05+.42*(1-math.cos(t*math.pi/2/7))**.7)) for t in range(8)],.04,'steel_grey',8)
    Z.box(-.17,-1.75,h+.28,.17,-1.0,h+.42,'steel_dark',.04,M=M); Z.box(-.13,-1.70,h+.262,.13,-1.06,h+.282,'em_warm',M=M); Z.rock(M@Vector((0,-1.38,h+.42)),(.24,.42,.11),'snow',None,None,int(x),12,6,.25); icicles(Z,M,(-.15,-1.72,h+.28),(.15,-1.72,h+.28),4,Z.rng)
    Z.box(-.11,-.13,1.2,.11,-.05,1.6,'steel_grey',.01,M=M); p=M@Vector((0,-1.38,h+.15)); Z.light(p.x,p.y,p.z,WARM,w,.28,.6,(0,0,rot),kind='spot',angle=128,rng=15)
def tanksnow(Z,M,k):
    n,m=22,8; G=[]
    for i in range(n+1):
        u=-2.42+4.84*i/n; row=[]
        for j in range(m+1):
            a=(j/m-.5)*math.radians(118+16*noise.noise(Vector((u*.8,k*5,1)))); t=.96+.17*max(0,math.cos(a*1.5))*(1-math.exp(-min(u+2.42,2.42-u)/.2))*(.8+.6*noise.noise(Vector((u,k*3,a)))); row.append(M@Vector((u,math.sin(a)*t,1.35+math.cos(a)*t)))
        G.append(row)
    for i in range(n):
        for j in range(m): Z.face([G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1]],'snow',smooth=True)
def radome(Z,c,R):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=R); c=Vector(c); cut=-R*.45
    for f in bm.faces:
        if f.calc_center_median().z>cut: Z.face([c+v.co*.985 for v in f.verts],'plaster_white')
    for e in bm.edges:
        a,b=e.verts[0].co,e.verts[1].co
        if (a.z+b.z)/2>cut: Z.cyl(c+a,c+b,.04,'steel_dark',5,caps=False)
    for f in bm.faces: # снег на верхних гранях
        q=f.calc_center_median()
        if q.z>R*.72: Z.face([c+v.co*1.012+Vector((0,0,.03)) for v in f.verts],'snow',smooth=True)
    bm.free(); Z.cyl(c-Vector((0,0,R*.95)),c-Vector((0,0,R*.38)),R*.93,'steel_grey',28); Z.cyl(c-Vector((0,0,R*.45)),c-Vector((0,0,R*.38)),R*.99,'steel_dark',28)
def dish(Z,c,az,el,R=1.1):
    c=Vector(c); M=Matrix.Translation(c)@Matrix.Rotation(math.radians(az),4,'Z')@Matrix.Rotation(math.radians(el),4,'X'); n=20; rr=[0,.35,.7,1]
    P=lambda i,k:M@Vector((math.cos(i*2*math.pi/n)*R*rr[k],-.32*R*rr[k]**2,math.sin(i*2*math.pi/n)*R*rr[k]))
    for i in range(n):
        for k in range(3):
            q=[P(i,k),P(i+1,k),P(i+1,k+1),P(i,k+1)] if k else [P(0,0),P(i+1,1),P(i,1)]; Z.face(q,'plaster_white',smooth=True); Z.face(q[::-1],'steel_grey',smooth=True)
    f=M@Vector((0,-R*.9,0)); [Z.cyl(P(i,3),f,.018,'steel_dark',5) for i in (0,7,13)]; Z.cyl(f,M@Vector((0,-R*.72,0)),.07,'steel_dark',10); Z.cyl(c+Vector((0,0,-1.3)),c,.08,'steel_dark',10); Z.box(c.x-.35,c.y-.35,c.z-1.45,c.x+.35,c.y+.35,c.z-1.25,'steel_dark',.02)
def zx():
    Z=Zone('ZX'); r=Z.rng
    # ---- земля: частая сетка у станции, дальше реже
    s=[0]; st=.40
    while s[-1]<112: s.append(s[-1]+st); st*=1.0 if s[-1]<19 else 1.075
    ax=[-a for a in s[:0:-1]]+s; n=len(ax); print('grid',n)
    ay=[a-6 for a in ax]; hh=[[H(x,y) for y in ay] for x in ax]
    for i in range(n-1):
        for j in range(n-1):
            cx,cy=(ax[i]+ax[i+1])/2,(ay[j]+ay[j+1])/2; d=math.hypot(cx,cy+6)
            if d<114 and not (dbox(cx,cy,B[0])<-1.2 or dbox(cx,cy,B[1])<-1.2 or dbox(cx,cy,B[2])<-1.2 or dbox(cx,cy,B[3])<-1.2): Z.face([Vector((OX+ax[a],OY+ay[b],hh[a][b])) for a,b in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))],'snow' if d<44 else 'snowfar',smooth=True)
    # ---- следы: колея вездехода и цепочки шагов
    def strip(tex,P,w,L,off=.03):
        acc=0
        for a,b in zip(P[:-1],P[1:]):
            a,b=Vector(a),Vector(b); D=(b-a); m=max(1,round(D.length/L)); D=D/m; nn=Vector((D.y,-D.x)).normalized()*w/2
            for k in range(m):
                p,q=a+D*k,a+D*(k+1); Z.decals.append((tex,[Vector((OX+c.x,OY+c.y,H(c.x,c.y)+off)) for c in (p-nn,p+nn,q+nn,q-nn)]))
    curve=lambda P,n:[tuple(sum((Vector(P[i])*(math.comb(len(P)-1,i)*(1-t/n)**(len(P)-1-i)*(t/n)**i) for i in range(len(P))),Vector((0,0)))) for t in range(n+1)]
    a=math.radians(CAT[2]); fx,fy=math.sin(a),-math.cos(a); strip('track',curve([(CAT[0]-fx*2.6,CAT[1]-fy*2.6),(CAT[0]+fx*7,CAT[1]+fy*7),(-3,-17),(-9,-30),(-16,-46),(-27,-70)],34),3.0,2.4)
    strip('steps',curve([(.4,2.6),(.6,-2),(-.9,-7),(-1.6,-16)],10),1.0,1.9); strip('steps',curve([(CAT[0]-2.2,CAT[1]+.4),(6,-4),(4.4,1.6)],7),.9,1.7); strip('steps',curve([(-12.5,-3.2),(-9,-6),(-3,-6),(-.2,-1)],9),.9,1.7)
    # ---- главное здание с воротами
    M0=bld(Z,B[0],r,[(-9,2.1,1.5,1.0,True),(-6.3,2.1,1.5,1.0,False),(-3.9,2.1,1.3,1.0,True),(6.6,2.1,1.5,1.0,True),(9.2,2.1,1.5,1.0,False)]); y0=OY+3.5
    Z.box(OX-2.5,y0-.62,0,OX-2.0,y0,3.55,'steel_yellow',.04); Z.box(OX+2.0,y0-.62,0,OX+2.5,y0,3.55,'steel_yellow',.04); Z.box(OX-2.5,y0-.62,3.1,OX+2.5,y0,3.55,'steel_yellow',.04); Z.box(OX-2.0,y0-.10,0,OX+2.0,y0-.02,3.1,'shutter',.0)
    for k in (-1,1): Z.box(OX+k*2.25-.27,y0-.645,.1,OX+k*2.25+.27,y0-.615,1.5,'hazard',M=None)
    Z.box(OX-2.7,y0-.95,3.6,OX+2.7,y0,3.72,'steel_dark',.02); snowcap(Z,T(OX,y0-.48,0),5.4,.95,3.72,.24,5,.1); icicles(Z,T(OX,y0,0),(-2.65,-.94,3.61),(2.65,-.94,3.61),26,r)
    for k in (-1.25,1.25): Z.box(OX+k-.3,y0-.72,3.42,OX+k+.3,y0-.62,3.56,'em_warm',.0); 
    Z.light(OX,y0-1.0,3.35,WARM,150,3.4,.25,(-14,0,0),rng=9); Z.decal('sign_main',(OX,y0-.02,4.32),(0,-1,0),7,1.0,off=.13)
    for u in (-2.2,2.2): Z.tube([(OX+u,y0,5.0),(OX+u,y0-.5,5.22),(OX+u,y0-.95,5.12)],.022,'steel_dark',7); Z.cyl((OX+u,y0-.95,5.14),(OX+u,y0-.88,5.0),.05,'steel_dark',12,r1=.17); Z.cyl((OX+u,y0-.885,5.012),(OX+u,y0-.88,5.0),.14,'em_warm',12); Z.light(OX+u,y0-.86,4.96,WARM,60,.3,.2,(38,0,0),rng=4)
    Z.box(OX+3.65,y0-.10,.42,OX+4.75,y0-.0,2.55,'steel_blue',.02); Z.box(OX+3.55,y0-.14,.42,OX+3.65,y0,2.65,'steel_dark',.01); Z.box(OX+4.75,y0-.14,.42,OX+4.85,y0,2.65,'steel_dark',.01); Z.box(OX+3.55,y0-.14,2.55,OX+4.85,y0,2.65,'steel_dark',.01); Z.box(OX+4.55,y0-.16,1.35,OX+4.60,y0-.1,1.55,'chrome',.005)
    Z.box(OX+4.0,y0-.115,1.75,OX+4.4,y0-.1,2.2,'em_win'); Z.box(OX+3.95,y0-.18,2.78,OX+4.45,y0,2.88,'steel_dark',.02); Z.box(OX+4.05,y0-.16,2.74,OX+4.35,y0-.04,2.78,'em_warm'); Z.light(OX+4.2,y0-.4,2.65,WARM,38,.3,.2,(-15,0,0),rng=5)
    for k in range(2): Z.box(OX+3.4,y0-.95+k*.35,-.2,OX+5.0,y0-.05,.18+k*.2,'grate',.01)
    Z.tube([(OX+3.35,y0-.95,0),(OX+3.35,y0-.95,1.15),(OX+3.35,y0-.1,1.5)],.025,'steel_yellow',8); Z.tube([(OX+5.05,y0-.95,0),(OX+5.05,y0-.95,1.15),(OX+5.05,y0-.1,1.5)],.025,'steel_yellow',8)
    Z.pipe([(OX-10.9,y0-.16,4.6),(OX-3.8,y0-.16,4.6),(OX-3.8,y0-.16,4.72)],.06,'steel_grey',10,3); Z.pipe([(OX+10.6,y0-.2,.2),(OX+10.6,y0-.2,4.75)],.09,'steel_grey',12,1.6); Z.pipe([(OX-10.6,y0-.2,.2),(OX-10.6,y0-.2,4.75)],.09,'steel_grey',12,1.6)
    for (u,z) in ((-7.7,3.6),(5.4,3.7)): Z.box(OX+u-.45,y0-.16,z,OX+u+.45,y0,z+.55,'steel_dark',.02); [Z.box(OX+u-.38,y0-.2,z+.06+k*.09,OX+u+.38,y0-.15,z+.09+k*.09,'steel_grey') for k in range(5)]
    # крыша: вентиляция, трубы, купол, антенны, ограждение
    for (u,v,w_,d_,h_) in ((-1.2,7.2,2.2,1.5,1.0),(3.0,9.0,1.6,1.6,1.2)):
        Z.box(OX+u-w_/2,OY+v-d_/2,5.1,OX+u+w_/2,OY+v+d_/2,5.4+h_,'steel_grey',.04); [Z.box(OX+u-w_/2+.1,OY+v-d_/2-.03,5.75+k*.13,OX+u+w_/2-.1,OY+v-d_/2,5.8+k*.13,'steel_dark') for k in range(int((h_-.45)/.13))]; snowcap(Z,T(OX+u,OY+v,0),w_,d_,5.4+h_,.26,int(u*5),.1)
    for (u,v,h_) in ((7.4,9.4,2.6),(8.3,9.6,1.9)): Z.cyl((OX+u,OY+v,5),(OX+u,OY+v,5+h_),.24,'steel_plain',16); Z.cyl((OX+u,OY+v,5+h_+.12),(OX+u,OY+v,5+h_+.42),.42,'steel_dark',16,r1=.05); Z.cyl((OX+u,OY+v,5+h_-.35),(OX+u,OY+v,5+h_-.25),.29,'steel_red',16)
    radome(Z,(OX-6.6,OY+8.2,8.0),2.75); dish(Z,(OX+5.4,OY+5.6,6.6),-24,-38,1.05); dish(Z,(OX+1.2,OY+5.0,6.2),20,-32,.62)
    Z.railing([(OX-10.8,OY+3.7),(OX-3.4,OY+3.7)],5.06,mat='steel_yellow',col=False)
    # ---- красный жилой блок
    M1=bld(Z,B[1],r,[(-2.6,1.5,1.4,1.0,True),(2.9,1.5,1.4,1.0,True)],t=.5); v=-3.5
    Z.box(-.55,v-.08,.42,.55,v,2.5,'steel_green',.02,M=M1); Z.box(-.65,v-.12,2.5,.65,v,2.6,'steel_dark',.01,M=M1); Z.box(-.9,v-1.1,2.75,.9,v,2.83,'steel_dark',.02,M=M1); snowcap(Z,M1@Matrix.Translation((0,v-.55,0)),1.8,1.1,2.83,.26,9,.08); icicles(Z,M1,(-.88,v-1.08,2.76),(.88,v-1.08,2.76),12,r); Z.box(-.75,v-.9,-.3,.75,v,.3,'grate',.02,M=M1)
    Z.box(-.14,v-.2,2.62,.14,v-.02,2.73,'em_warm',M=M1); p=M1@Vector((0,v-.5,2.6)); Z.light(p.x,p.y,p.z,WARM,42,.3,.3,(-15,0,18),rng=5); [Z.cyl(M1@Vector((u,1.2,4)),M1@Vector((u,1.2,5.5)),.13,'steel_dark',12) for u in (2.2,)]; Z.cyl(M1@Vector((2.2,1.2,5.55)),M1@Vector((2.2,1.2,5.8)),.24,'steel_dark',12,r1=.03)
    # ---- зелёный цех справа
    M2=bld(Z,B[2],r,[(-3.4,3.2,1.5,1.05,False),(-1.1,3.2,1.5,1.05,True),(1.2,3.2,1.5,1.05,True),(3.5,3.2,1.5,1.05,True)]); v=-4
    for k in range(3): Z.box(-4.2+k*2.7,v-.05,.42,-2.0+k*2.7,v,2.4,'steel_green',.02,M=M2); 
    Z.pipe([M2@Vector((-4.6,v-.25,.3)),M2@Vector((-4.6,v-.25,6.2)),M2@Vector((-4.6,1,6.95))],.16,'insul',14,1.5)
    bld(Z,B[3],r,[(-3.6,6.4,1.4,1.0,True),(.6,6.4,1.4,1.0,False)],ice=False)
    # ---- теплотрасса между корпусами
    for (o,zz) in ((0,3.9),(.42,3.9)): Z.pipe([(OX+10.9,OY+6+o,zz),(OX+13.6,OY+5.6+o,zz)],.17,'insul',14,1.6)
    Z.rock((OX+12.2,OY+6.0,4.12),(1.2,.3,.14),'snow',None,None,3,14,6,.2)
    # ---- мачта с растяжками
    bx,by=OX+11.5,OY+13
    for lv in range(11):
        f=lambda k:1.5*(1-k/12.5); w0,w1=f(lv),f(lv+1); za,zb=-.5+lv*2.6,-.5+(lv+1)*2.6; C=lambda w,z:[Vector((bx+a*w,by+b*w,z)) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]
        for k in range(4): Z.cyl(C(w0,za)[k],C(w1,zb)[k],.07,'steel_red' if lv%4<2 else 'plaster_white',6,caps=False); Z.cyl(C(w0,za)[k],C(w1,zb)[(k+1)%4],.035,'steel_dark',5,caps=False); Z.cyl(C(w1,zb)[k],C(w1,zb)[(k+1)%4],.035,'steel_dark',5,caps=False); Z.cyl(C(w0,za)[(k+1)%4],C(w1,zb)[k],.035,'steel_dark',5,caps=False)
    Z.cyl((bx,by,28),(bx,by,34),.06,'steel_red',6); Z.cyl((bx,by,34),(bx,by,34.28),.17,'em_red',12); Z.light(bx,by,34.1,RED,160,.4,.4,rng=20); Z.cyl((bx-1.0,by-1.0,13.9),(bx-1.0,by-1.0,14.12),.12,'em_red',10); Z.light(bx-1.2,by-1.2,14,RED,70,.3,.3,rng=12)
    dish(Z,(bx-.9,by-1.1,18.5),10,-4,.75); dish(Z,(bx+.8,by-1.1,21),-35,-4,.6)
    for (gx,gy) in ((-13,-1),(12,-9),(6,14)): Z.cable((bx,by,27),(bx+gx,by+gy,.2),.5,.018,'cable',8)
    # ---- освещение, столбики, контейнеры, баки
    lamp(Z,-8.6,-7.4,165); lamp(Z,7.0,-3.4,10,w=210); lamp(Z,-24,-6,200,w=190); lamp(Z,23.5,-7.5,150,w=190); lamp(Z,-10.2,-31,62,w=230)
    container(Z,OX-15.5,OY-5.2,0,25,'container_r'); snowcap(Z,T(OX-15.5,OY-5.2,0,25),6,2.44,2.55,.3,3,.1); container(Z,OX+20.5,OY-4.6,0,-30,'container_b'); snowcap(Z,T(OX+20.5,OY-4.6,0,-30),6,2.44,2.55,.3,4,.1)
    for k,(x,y) in enumerate(((-22,-14),(-24.4,-13.2))): M=T(OX+x,OY+y,H(x,y),70); Z.cyl(M@Vector((-2.4,0,1.35)),M@Vector((2.4,0,1.35)),.95,'steel_yellow' if k else 'steel_grey',26); [Z.box(u-.12,-.85,-.8,u+.12,.85,.7,'conc_dirty',.02,M=M) for u in (-1.5,1.5)]; tanksnow(Z,M,k); [Z.cyl(M@Vector((u,0,1.35)),M@Vector((u+.05,0,1.35)),.98,'steel_dark',26) for u in (-1.5,0,1.5)]
    for (x,y) in ((5.6,-.2),(6.3,.3),(5.9,.9),(-6.6,1.9)): Z.prop('barrel_03',OX+x,OY+y,H(x,y)-.05,r.random()*90); Z.rock((OX+x,OY+y,H(x,y)+.86),(.31,.31,.10),'snow',None,None,int(x*9),14,6,.18)
    for (x,y,q) in ((-7.6,1.4,12),(-8.9,1.7,-8)): Z.prop('wooden_military_crate',OX+x,OY+y,H(x,y)+.18,q)
    Z.prop('wooden_military_crate',OX-8.2,OY+1.6,H(-8.2,1.6)+.64,6); Z.prop('exterior_aircon_unit',OX+8.0,y0-.02,1.35,0); Z.prop('utility_box_02',OX-5.2,y0-.44,.62,0); Z.prop('concrete_road_barrier_02',OX-8.6,OY-12.2,.22,14); Z.prop('concrete_road_barrier_02',OX+3.6,OY-12.9,.22,-6)
    for i in range(14): # вехи вдоль дороги
        k=i//2; a_,b_=Vector(ROAD[2+k//3]),Vector(ROAD[3+k//3]); q=a_.lerp(b_,(k%3)/3+.1); nn=Vector(((b_-a_).y,-(b_-a_).x)).normalized()*(3.9 if i%2 else -3.9); x,y=q.x+nn.x,q.y+nn.y; z=H(x,y)
        if seg((x,y),(-12,-24.5),(-.6,-6.6))<2.4: continue
        Z.cyl((OX+x,OY+y,z-.5),(OX+x,OY+y,z+1.7),.035,'steel_red',7); Z.box(OX+x-.05,OY+y-.05,z+1.5,OX+x+.05,OY+y+.05,z+1.72,'em_red' if i%4<2 else 'plaster_white',.01)
    for i,(x,y,s_) in enumerate(((-30,-20,2.2),(26,-18,2.6),(31,-10,1.7),(-34,4,3),(33,12,3.4),(15,-27,2.0),(17.4,-26,1.2),(-20,-34,1.8),(38,-32,3.2),(-44,-30,3.6))): Z.rock((OX+x,OY+y,H(x,y)-.1),(s_*1.2,s_,s_*.75),'rock',None,None,i,26,16)
    if os.path.exists(ROOT+'/work/models/snowcat/snowcat.gltf'):
        x,y,q=CAT; Z.prop('snowcat',OX+x,OY+y,.0,q); M=T(OX+x,OY+y,0,q)
        for k in (-1,1): p=M@Vector((k*LAMP[0],LAMP[1],LAMP[2])); e=M@Vector((k*LAMP[0]*1.3,LAMP[1]-5.5,0)); D=(e-p).normalized(); rx=math.degrees(math.acos(-D.z)); rz=math.degrees(math.atan2(D.x,-D.y)); Z.light(p.x+D.x*.12,p.y+D.y*.12,p.z,(1,.90,.74),2600,.1,.1,(-rx,0,rz),kind='spot',angle=46,rng=18); Z.cyl(p,p+D*.05,.13,'em_warm',14)
    # ---- луна сбоку и сияние сзади
    m=Vector((.84,-.22,.44)).normalized()*170; Z.light(OX+m.x,OY+m.y,m.z,(.50,.68,1),150000,5,5,(math.degrees(math.acos(m.z/170)),0,math.degrees(math.atan2(m.x,-m.y))),rng=200,dyn=False)
    Z.light(OX-30,OY+80,60,(.16,.95,.55),13000,60,20,(-50,0,0),rng=200,dyn=False)
    return Z
LAMP=(.96,-2.70,1.55)
