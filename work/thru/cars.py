from mk import *
A=dict(force=['ZT','ZO','ZU','ZV'])
C=((-14,-29.8,95),(-6.4,-31.0,88),(9.6,-29.4,100),(24.6,4.6,4),(25.4,22.6,-6),(-38,31.0,92)); L=[]
def P(i,d,az,h):
    x,y,r=C[i]; a=math.radians(r+az); return (x+math.cos(a)*d,y+math.sin(a)*d,h)
for n,i,d,az,h,t in (('c0_f',0,4.6,40,1.7,.7),('c0_b',0,4.6,220,1.7,.7),('c1_side',1,4.2,95,1.65,.8),('c2_top',2,4.4,150,3.6,.6),('c2_near',2,2.4,70,1.65,1.0),('c3_f',3,5,-30,1.7,.7),('c4_b',4,5,170,1.7,.7),('c5',5,5,130,1.7,.7)):
    L.append(V(n,P(i,d,az,h),(C[i][0],C[i][1],t),**A))
json.dump(L,open('cars.json','w'))
