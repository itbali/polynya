import sys,numpy as np
a=np.load('work/blend/Z9_lm.npy'); print(a.shape)
for s in sys.argv[1:]:
    u,v=map(float,s.split(',')); N=a.shape[0]
    for nm,y in (('v',v*N),('1-v',(1-v)*N)): x=int(u*N); y=int(y); print(s,nm,np.round(a[max(0,y-3):y+4,max(0,x-3):x+4].mean(-1),3).tolist()[3])
