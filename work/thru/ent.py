from mk import *
A=dict(force=['ZT','ZO','ZU','ZV']); L=[]
for b in 'ABC':
    L.append(V(f'{b}_out',W(b,0,-2.2,1.9),W(b,0,1.5,.6),**A)); 
    if b!='C': L.append(V(f'{b}_in',W(b,0,2.6,2.6),W(b,0,-1.5,.3),**A)); L.append(V(f'{b}_floor',W(b,.3,1.4,1.9),W(b,-.2,.2,.1),**A))
L+=[V('sch_out',(-18.5,-2,1.8),(-23,-2,.8),**A),V('sch_in',(-26,-2,2.2),(-20,-2,.4),**A),V('boi_out',(14,49.5,1.8),(14,54,.6),**A),V('boi_in',(14,55.5,1.8),(14,50,.4),**A)]
json.dump(L,open('ent.json','w'))
