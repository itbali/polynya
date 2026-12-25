"""work/ml/env/bin/python work/scripts/floes.py — контуры льдин (work/floes.json) → game/tex/floes.png: расстояние до льда по воде, 150×150 м вокруг (1700,0); 0 — подо льдом, 255 — дальше 4 м"""
import json,os,numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import distance_transform_edt as edt
R=os.path.dirname(os.path.abspath(__file__))+'/../../'; N=2048; S=150.; F=json.load(open(R+'work/floes.json')); im=Image.new('L',(N,N),0); d=ImageDraw.Draw(im)
for P in F: d.polygon([((x/S+.5)*N,(y/S+.5)*N) for x,y in P],fill=255)
a=np.asarray(im)>0; q=edt(~a)*S/N; o=np.clip(q/4.,0,1); Image.fromarray((o*255).astype('u1')).resize((1024,1024),Image.LANCZOS).save(R+'game/tex/floes.png'); print('льдин',len(F),'лёд %.0f%%'%(a.mean()*100))
