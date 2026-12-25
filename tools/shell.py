"""собирает game/web/shell.html: картина загрузки и шрифты внутри файла (base64), чтобы экспорт оставался самодостаточным. Запуск: ACE venv (fonttools + PIL)"""
import base64,io,os,subprocess,sys
from PIL import Image
from fontTools import subset
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def b64(b): return base64.b64encode(b).decode()
im=Image.open(R+'/work/art/keyart.png').convert('RGB'); b=io.BytesIO(); im.resize((1672,941)).save(b,'JPEG',quality=84,optimize=True,progressive=True); art=b64(b.getvalue())
def font(n,t):
    o=subset.Options(); o.flavor=None; o.layout_features=['*']; f=subset.load_font(f'{R}/game/fonts/{n}.ttf',o); s=subset.Subsetter(o); s.populate(text=t); s.subset(f); b=io.BytesIO(); f.save(b); return b64(b.getvalue())
ru=''.join(chr(c) for c in range(0x410,0x450))+'Ёё'+''.join(chr(c) for c in range(32,127))+'«»—–·…°№'
H=open(R+'/tools/shell.tpl.html').read().replace('@@ART@@',art).replace('@@F1@@',font('Russo',ru)).replace('@@F2@@',font('Exo2',ru))
open(R+'/game/web/shell.html','w').write(H); print(len(H)//1024,'КБ')
