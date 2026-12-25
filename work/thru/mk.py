# вид из точки e в точку t (оси Blender, x относительно 1700) → json для snap2.sh
import json,math,sys
O=1700; FL=lambda k:1+2.9*k
def V(n,e,t,**k):
    dx,dy,dz=t[0]-e[0],t[1]-e[1],t[2]-e[2]; yaw=math.degrees(math.atan2(-dx,dy)); pit=math.degrees(math.atan2(dz,math.hypot(dx,dy)))
    return dict(n=n,p=[O+e[0],e[2]-1.6,-e[1]],yaw=yaw,pitch=pit,zone=k.pop('zone','ZT'),f=k.pop('f',10),**k)
SEC=dict(A=((-23.5,34),0),B=((30,14.5),-90),C=((2.5,-34),180))
def W(b,x,y,z):
    (ox,oy),a=SEC[b]; a=math.radians(a); return (ox+x*math.cos(a)-y*math.sin(a),oy+x*math.sin(a)+y*math.cos(a),z)
