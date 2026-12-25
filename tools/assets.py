"""копирует текстуры материалов и пропсов в игру (пропсы — 512/1024)"""
import json,os,shutil,glob
from PIL import Image
M=json.load(open('game/data/materials.json')); T='work/tex/'; O='game/tex/pbr/'
for n in {d['tex'] for d in M.values() if 'tex' in d and d['tex'][0]!='@'}:
    for k in('diff','nor','arm'):
        o=f'{O}{n}_{k}.jpg'
        if not os.path.exists(o): shutil.copy(f'{T}{n}/{k}.jpg',o)
used={}
for f in glob.glob('game/level/*.json')+glob.glob('game/models/*.json'): used.update(json.load(open(f)).get('propmats',{}))
for n,d in used.items():
    for k,f in d['tex'].items():
        src=f"work/models/{d['model']}/textures/{f}"
        if k=='x': continue
        if not os.path.exists(src): src=src.rsplit('.',1)[0]+'.png'
        if not os.path.exists(src): print('нет',src); continue
        o=f'game/tex/props/{n}_{k}'+('.png' if k=='diff' and d.get('alpha') else '.jpg')
        if os.path.exists(o): continue
        im=Image.open(src); im=im.resize((512,512),Image.LANCZOS) if im.width>512 else im; im.convert('RGBA' if o.endswith('png') else 'RGB').save(o,quality=93)
json.dump(used,open('game/data/propmats.json','w')); print(len(used),'материалов пропсов',len(os.listdir(O)),len(os.listdir('game/tex/props')))
