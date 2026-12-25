import json
L=[dict(n='b1',p=[1199.84,8.2,-158.04],yaw=90,pitch=0,zone='ZE',f=10),dict(n='b2',p=[1210.1,8.2,-122.8],yaw=0,pitch=-5,zone='ZE',f=10),dict(n='b3',p=[1192.6,-1.1,-93.47],yaw=90,pitch=0,zone='ZC',f=10)]
json.dump(L,open('br.json','w'))
