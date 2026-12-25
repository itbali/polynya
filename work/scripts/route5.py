"""work/ml/env/bin/python work/scripts/route5.py — путь по льдинам: щели между соседними льдинами маршрута и ступени айсберга против прыжка игрока (бег 5,6 м/с, прыжок 7,2 м/с)"""
import json,math,sys,os
R=os.path.dirname(os.path.abspath(__file__))+'/../../'; F=json.load(open(R+'work/floes.json')); D=json.load(open(R+'game/level/ZO.json')); M={e['id']:e['p'] for e in D['ents'] if (e.get('type') or e.get('t'))=='mark'}
G=lambda y:20*max(.03,min(1,(abs(24-(y+.9))/12)**1.25)); t=2*7.2/G(12.5); REACH=5.6*t; UP=7.2**2/2/G(12.9); print('дальность прыжка %.1f м, высота %.2f м'%(REACH,UP)); bad=0
def seg(p,a,b): dx,dy=b[0]-a[0],b[1]-a[1]; u=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/(dx*dx+dy*dy+1e-9))); return math.hypot(p[0]-a[0]-u*dx,p[1]-a[1]-u*dy)
def gap(A,B): return min(min(seg(p,a,b) for p in A for a,b in zip(B,B[1:]+B[:1])),min(seg(p,a,b) for p in B for a,b in zip(A,A[1:]+A[:1])))
for i in range(8):
    g=gap(F[i],F[i+1]); ok=(.3 if i<7 else 0)<=g<=REACH*.72; bad+=not ok; print(f'льдина {i} → {i+1 if i<7 else "айсберг"}: {g:.2f} м','' if ok else '← НЕ ГОДИТСЯ')
S=[M['ice0'][1] and 12.4]+[48-M[f'bs{k}'][1] for k in range(4) if f'bs{k}' in M]+[48-M['berg'][1]]
P=[(M[f'bs{k}'][0],M[f'bs{k}'][2]) for k in range(4) if f'bs{k}' in M]+[(M['berg'][0],M['berg'][2])]
for k,(a,b) in enumerate(zip(S,S[1:])): ok=b-a<UP*.86; bad+=not ok; print(f'ступень {k}: подъём {b-a:.2f} м, шаг вбок {math.dist(P[k-1],P[k]) if k else 0:.1f} м','' if ok else '← ВЫСОКО')
sys.exit(bool(bad))
