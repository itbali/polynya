#!/usr/bin/env python3
# dens.py ZA ZB … — достижимо ли каждое логово и место появления: путь по сетке до точки обзора зоны. Печатает только тупики
import json,sys,subprocess,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); zs=sys.argv[2:]; act=sys.argv[1]; q=[]; names=[]
G=json.loads(os.environ.get('TO','{}'))
for z in zs:
    J=json.load(open(f'{R}/game/level/{z}.json')); E=J.get('ents') or J.get('entities'); 
    pts=[(e.get('id') or e.get('kind'),e['t'],e['p']) for e in E if e['t'] in('den','spawn')]
    to=G.get(z) or next((e['p'] for e in E if e['t']=='mark' and e.get('id','').endswith('_mid')),None) or next(e['p'] for e in E if e['t'] in('pickup','crate'))
    for n,t,p in pts: q.append(f"{p[0]:.2f},{p[1]+.1:.2f},{p[2]:.2f}>{to[0]:.2f},{to[1]+.1:.2f},{to[2]:.2f}"); names.append((z,t,n,to))
o=subprocess.run(['godot','--headless','--path',R+'/game','--',f'act={act}','--navq='+';'.join(q)],capture_output=True,text=True).stdout
L=[l for l in o.splitlines() if l.startswith('NAVQ')]; bad=0
import re
for l,(z,t,n,to) in zip(L,names):
    m=re.search(r'конец \(([-\d.]+), ([-\d.]+), ([-\d.]+)\)',l); e=[float(x) for x in m.groups()]; d=((e[0]-to[0])**2+(e[2]-to[2])**2)**.5+abs(e[1]-to[1])
    if d>2.2: bad+=1; print('ТУПИК',z,t,n,'→ дошёл до',e,'надо',[round(x,1) for x in to],l.split('>')[0])
print(len(L),'проверено, тупиков',bad)
