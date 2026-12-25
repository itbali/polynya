import json
L=[dict(n='a',p=[-7.2,-8.8,-106.7],yaw=95,pitch=-3,zone='Z6',f=10),dict(n='b',p=[-13.5,-8.5,-108.6],yaw=100,pitch=0,zone='Z6',f=10),dict(n='c',p=[-16.4,-8.0,-113.5],yaw=20,pitch=0,zone='Z6',f=10),dict(n='d',p=[-17.44,-8.2,-110.09],yaw=90,pitch=0,zone='Z6',f=10)]
json.dump(L,open('z6.json','w'))
