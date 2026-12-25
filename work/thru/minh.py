import re,math
from mathutils import Vector,noise
s=open((__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+'/work/scripts/town.py').read()
i=s.index('SCH=(-50'); j=s.index('# ---------------------------------------------------------------- стены'); ns=dict(math=math,Vector=Vector,noise=noise)
src=open((__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+'/work/scripts/build.py').read()
ns['ss']=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
def sdist(p,a,b):
    ax,ay=a;bx,by=b;dx,dy=bx-ax,by-ay;t=max(0,min(1,((p[0]-ax)*dx+(p[1]-ay)*dy)/(dx*dx+dy*dy)));return math.hypot(p[0]-ax-t*dx,p[1]-ay-t*dy)
ns['sdist']=sdist; exec(s[i:j],ns); H=ns['H']
for n,(x0,y0,x1,y1) in zip(('A','B','C','SCH','BOI'),ns['FOOT']):
    pts=[(x0+(x1-x0)*k/80,y) for k in range(81) for y in (y0,y1)]+[(x,y0+(y1-y0)*k/80) for k in range(81) for x in (x0,x1)]
    h=[H(*p) for p in pts]; print(n,round(min(h),3),round(max(h),3),sum(v<-.01 for v in h),len(h))
