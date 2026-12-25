"""rb/bin/python cut9.py <имя…> — work/concept9/<имя>.* → in/<имя>.png: вырезка нейросетью (фон с градиентом), 1024, по центру"""
import sys,glob,os,numpy as np
D=os.path.dirname(os.path.abspath(__file__)); os.environ['U2NET_HOME']=D+'/rembg'
from PIL import Image
from rembg import remove,new_session
s=new_session('isnet-general-use')
for k in sys.argv[1:]:
    im=Image.open(glob.glob(f'{D}/../concept9/{k}.*')[0]).convert('RGB'); c=remove(im,session=s); a=np.asarray(c)[...,3]; a=np.where(a>128,255,0).astype('u1') if '--hard' in sys.argv else a
    ys,xs=np.where(a>60); c.putalpha(Image.fromarray(a)); c=c.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1)); S=int(max(c.size)*1.12); q=Image.new('RGBA',(S,S),(0,0,0,0)); q.paste(c,((S-c.size[0])//2,(S-c.size[1])//2)); q.resize((1024,1024),Image.LANCZOS).save(f'{D}/in/{k}.png'); print(k,im.size,'→',c.size)
