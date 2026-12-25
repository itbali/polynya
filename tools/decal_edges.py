"""Плавный край у пятен: чтобы на полу не читался квадрат наклейки. Запускать после tools/decals.py"""
from PIL import Image,ImageFilter; import numpy as np
R='game/tex/decals/'
for k,(n,w,ax) in enumerate((('oil',.20,'xy'),('scorch',.14,'xy'),('grime1',.16,'xy'),('grime_floor',.16,'xy'),('track',.12,'y'))):
    im=np.asarray(Image.open(f'work/bak_decals/{n}.png').convert('RGBA')).astype(float); h,wd=im.shape[:2]; r=np.random.default_rng(k); v,u=np.mgrid[0:h,0:wd]; u=(u+.5)/wd; v=(v+.5)/h
    d=np.minimum(v,1-v) if ax=='y' else np.minimum(np.minimum(u,1-u),np.minimum(v,1-v)); q=lambda s:np.asarray(Image.fromarray((r.random((s,s))*255).astype('uint8')).resize((wd,h),Image.BICUBIC)).astype(float)/255-.5
    if ax=='xy': c=.5-np.hypot(u-.5,v-.5); d=np.minimum(d,c+.06)   # скругляем углы
    nz=q(7)*.6+q(17)*.3+q(41)*.15; t=np.clip((d-.012)/w+nz*np.clip(d/.05,0,1)*.9,0,1); im[...,3]*=t*t*(3-2*t)*np.clip((d-.004)/.02,0,1); Image.fromarray(im.clip(0,255).astype('uint8')).save(f'{R}{n}.png')
