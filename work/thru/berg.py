from mk import *
A=dict(force=['ZT','ZO','ZU','ZV'],flip=True,zone='ZO'); L=[]
BERG=[(9.5,40.5,6.2,17.5,3),(-25,-41,7.0,17.6,5),(43,-26,5.2,17.4,8)]
def S(i,k): x,y,q,z,sd=BERG[i]; a=sd+.54*k; return (x+math.cos(a)*(q*.9-k*.3),y+math.sin(a)*(q*.9-k*.3),12.45+1.05*(k+1))
for i in range(3):
    x,y,q,z,sd=BERG[i]
    for n,a,d,h in (('ft',sd-.55,q*.9+3.2,14.1),('sd',sd+.8,q+6.5,14.6)):
        e=(x+math.cos(a)*d,y+math.sin(a)*d,h); t=S(i,1); L.append(V(f'b{i}_{n}',e,(t[0],t[1],t[2]+.6),**A))
    s=S(i,0); t=S(i,2); L.append(V(f'b{i}_s0',(s[0],s[1],s[2]+1.6),(t[0],t[1],t[2]+.3),**A))
json.dump(L,open('berg.json','w'))
