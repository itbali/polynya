"""Боковые комнаты станции: проёмы в стенах залов, тёмные кладовые, короба вентиляции, открытые контейнеры и логова врагов"""
import math
from mathutils import Vector,Matrix
from kit import surf_of
from furn import T
def rot_of(nx,ny): return math.degrees(math.atan2(nx,-ny)) # поворот предмета игры лицом вдоль (nx,ny)
def side(Z,ax,c,n,a0,a1,dep,z0,h,ops,fl='conc_dirty',wl='conc_wall',ce='conc_layers',k=1.0,soft=.5,split=None,wl2=None,mat='steel_yellow',extra=None):
    """комната за стеной зала: ax,c,n — стена зала и её нормаль внутрь зала; ops — проёмы (a,b,низ,верх), те же нужны в самой стене"""
    o=-n; p=c+.3*o; q=p+dep*o; lo,hi=min(p,q),max(p,q); R=(lo,a0,hi,a1) if ax=='x' else (a0,lo,a1,hi); key=('w' if o>0 else 'e') if ax=='x' else ('s' if o>0 else 'n')
    Z.room(*R,z0,z0+h,fl,wl,ce,ops={key:list(ops),**(extra or {})},split=split,wl2=wl2)
    for (a,b,u,v) in ops:
        win=u>z0+.05; Z.frame(ax,c,p,a,b,u,v,mat,.09,.04,'conc_wall',sill=not win)
        if win: s=(c+.05*n,p+.05*o); Z.box(*( (min(s),a-.06,u-.05,max(s),b+.06,u) if ax=='x' else (a-.06,min(s),u-.05,b+.06,max(s),u)),'steel_grey',.01); Z.col(*((min(c,p),a,z0,max(c,p),b,u) if ax=='x' else (a,min(c,p),z0,b,max(c,p),u)))
    m=c+.12*o; L=sorted((m,q)); s=[.1,.1,.1,.1]; s[(0 if o>0 else 1)+(0 if ax=='x' else 2)]=soft
    if k: Z.dark(*((L[0],a0,z0-.2,L[1],a1,z0+h-.02) if ax=='x' else (a0,L[0],z0-.2,a1,L[1],z0+h-.02)),tuple(s),k)
    L=sorted((c+.02*o,q)); Z.rooms.append((L[0],a0,z0-.5,L[1],a1,z0+h) if ax=='x' else (a0,L[0],z0-.5,a1,L[1],z0+h)); return R
def shut(Z,id_,x,y,z,nx,ny,w=1.2,h=2.2,mat='steel_grey'): Z.ent('burst',x,y,z,rot_of(nx,ny),id=id_,kind='door',w=w,h=h,mat=mat) # дверь, которую вышибут изнутри
def duct(Z,id_,x,y,z,nx,ny,w=1.0,h=.7,dep=.55,mat='steel_grey',air=False):
    """короб вентиляции из стены: внутри черно, решётку вышибают изнутри"""
    M=T(x,y,z,math.degrees(math.atan2(ny,nx))); t=.045
    for (a,b,c,d) in ((-w/2-t,-t,-w/2,h+t),(w/2,-t,w/2+t,h+t),(-w/2,-t,w/2,0),(-w/2,h,w/2,h+t)): Z.box(-.02,a,b,dep,c,d,mat,.0,M=M)
    for (a,b,c,d) in ((-w/2-.12,-.12,-w/2-t,h+.12),(w/2+t,-.12,w/2+.12,h+.12),(-w/2-t,-.12,w/2+t,-t),(-w/2-t,h+t,w/2+t,h+.12)): Z.box(-.01,a,b,.03,c,d,'steel_dark',.0,M=M)
    Z.box(.0,-w/2,0,.02,w/2,h,'black',M=M); Z.col(-.1,-w/2-t,-t,dep,w/2+t,h+t,'metal',M,nav=False); p=M@Vector((dep,0,0)); q=M@Vector((dep+.22,0,h*.35 if air else .02))
    Z.ent('burst',p.x,p.y,p.z,rot_of(nx,ny),id=id_,kind='vent',w=w,h=h,mat=mat); Z.den(id_,q.x,q.y,q.z,via='vent')
def can(Z,x,y,z,rot,mat,id_=None,L=6.0,k=1.0):
    """грузовой контейнер с распахнутыми дверями: внутрь можно зайти"""
    from furn import container
    container(Z,x,y,z,rot,mat,L,open_=True); M=T(x,y,z,rot); w,h=2.4,2.55
    for s in (-1,1):
        Z.col(-L/2,s*w/2-(.12 if s>0 else 0),0,L/2,s*w/2+(.12 if s<0 else 0),h,'metal',M); n=4
        for i in range(n): a,b=-L/2+.07+(L-.15)*i/n,-L/2+.07+(L-.15)*(i+1)/n; P=[M@Vector((a,s*(w/2-.10),.13)),M@Vector((b,s*(w/2-.10),.13)),M@Vector((b,s*(w/2-.10),h-.05)),M@Vector((a,s*(w/2-.10),h-.05))]; Z.face(P if s>0 else P[::-1],mat)
        for (u0,u1) in ((L/2-.08,L/2-.07),): P=[M@Vector((u1,s*(w/2-.10),.13)),M@Vector((u1,s*(w/2-.02),.13)),M@Vector((u1,s*(w/2-.02),h-.1)),M@Vector((u1,s*(w/2-.10),h-.1))]; Z.face(P if s<0 else P[::-1],mat)
        D=M@Matrix.Translation((L/2-.02,s*(w/2-.03),0))@Matrix.Rotation(math.radians(s*(62 if s>0 else 38)),4,'Z'); Z.box(0 if False else -.02,min(0,-s*0)-.025,.12,w/2-.06,.025,h-.12,mat,.01,M=D,col=True); [Z.cyl(D@Vector((u,.05*s,.15)),D@Vector((u,.05*s,h-.15)),.022,'chrome',8) for u in (.35,.85)]
    Z.col(-L/2,-w/2,h-.1,L/2,w/2,h,'metal',M); Z.col(-L/2,-w/2,0,-L/2+.12,w/2,h,'metal',M); Z.col(-L/2,-w/2,0,L/2,w/2,.13,'metal',M)
    if k: Z.dark(-L/2,-w/2+.08,z,L/2-.05,w/2-.08,z+h-.03,(.1,1.6,.05,.05),k,rot,(x,y))
    if id_: p=M@Vector((-L/2+1.0,0,.15)); Z.den(id_,p.x,p.y,p.z)
    return M
