"""work/ml/env/bin/python work/ml/cut.py <имя…> — концепт на ровном фоне → work/ml/in/<имя>.png с прозрачностью, 1024, по центру"""
import sys,glob
from PIL import Image
import numpy as np
from scipy import ndimage as nd
for k in sys.argv[1:]:
    im=Image.open(glob.glob(f'work/art/{k}.*')[0]).convert('RGB'); a=np.asarray(im).astype('f4'); bg=np.median(np.concatenate([a[:8].reshape(-1,3),a[-8:].reshape(-1,3),a[:,:8].reshape(-1,3),a[:,-8:].reshape(-1,3)]),0)
    d=np.abs(a-bg).max(-1); near=d<14; lb,n=nd.label(near); edge=set(np.unique(np.r_[lb[0],lb[-1],lb[:,0],lb[:,-1]]))-{0}; out=np.isin(lb,list(edge)); sz=nd.sum(near,lb,range(1,n+1)); out|=np.isin(lb,[i+1 for i,s in enumerate(sz) if s>900 and np.abs(a[lb==i+1]-bg).mean()<5])
    fg=nd.binary_erosion(~out,iterations=1); L,m=nd.label(fg); s=nd.sum(fg,L,range(1,m+1)); fg=np.isin(L,[i+1 for i,v in enumerate(s) if v>400])
    al=nd.gaussian_filter(fg.astype('f4'),.8); ys,xs=np.where(fg); y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max(); c=im.convert('RGBA'); c.putalpha(Image.fromarray((np.clip(al*255,0,255)).astype('u1'))); c=c.crop((x0,y0,x1,y1)); S=int(max(c.size)*1.12); q=Image.new('RGBA',(S,S),(0,0,0,0)); q.paste(c,((S-c.width)//2,(S-c.height)//2)); q.resize((1024,1024),Image.LANCZOS).save(f'work/ml/in/{k}.png'); print(k,im.size,bg,'доля',round(float(fg.mean()),3))
