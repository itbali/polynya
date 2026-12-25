import json
from mk import *
L=[]; F=['ZT','ZO','ZU','ZV']
def G(n,p,yaw,pit,zone,force=F): L.append(dict(n=n,p=p,yaw=yaw,pitch=pit,zone=zone,force=force,f=12))
G('c1',[1740.73,1.2,-12.3],270,0,'ZU'); G('c2',[1741.1,9.9,-13.47],180,0,'ZU'); G('c3',[1706.37,12.93,36.42],0,0,'ZU'); G('c4',[1674.42,0.75,-46.5],180,0,'ZU')
json.dump(L,open('cu.json','w'))
L=[]; F6=['ZI','ZH']
G('s1',[2203.07,0.13,-153.3],315,52,'ZI',F6); G('s2',[2195.27,0.13,-160.4],0,52,'ZI',F6); G('s3',[2203.9,0.17,-191.2],90,52,'ZI',F6)
json.dump(L,open('gy.json','w'))
