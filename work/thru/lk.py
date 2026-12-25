from mk import *
import json
L=[]
def G(n,p,yaw,pit,zone,**k): L.append(dict(n=n,p=p,yaw=yaw,pitch=pit,zone=zone,f=10,**k))
G('l1',[2.05,0.2,-1.13],180,-8,'Z0'); G('l2',[-3.14,0.24,-2.07],90,-5,'Z0'); G('l3',[4.46,0.2,-2.2],270,0,'Z0'); G('l4',[-6.8,-8.8,-130.7],90,-5,'Z7')
json.dump(L,open('lk.json','w'))
