import sys,numpy as np
from scipy import ndimage as nd
from PIL import Image
k=sys.argv[1]; c=np.load(f'dec/{k}_shape.npz')['coordinates'][:,1:4][:,::-1]; q=4; g=c//q; mn=g.min(0)-14; g=g-mn; occ=np.zeros(g.max(0)+15,bool); occ[tuple(g.T)]=True
for r in (0,1,2,3,4,6):
    d=nd.distance_transform_edt(~occ)<=r+.01; f=nd.binary_fill_holes(d); print(r,'dil',int(d.sum()),'inside',int((f&~d).sum()))
Y=occ.shape[1]//2; ims=[]
for y in (Y-10,Y,Y+10): ims.append(np.flipud(occ[:,y,:].T))
for z in (.3,.55,.7): ims.append(np.pad(np.flipud(occ[:,:,int(occ.shape[2]*z)].T),((0,occ.shape[2]-occ.shape[1]),(0,0))))
Image.fromarray((np.concatenate(ims,1)*255).astype('u1')).resize((sum(i.shape[1] for i in ims)*2//1,ims[0].shape[0]*2)).save('../shots/_occ.png')
