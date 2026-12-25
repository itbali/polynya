"""blender -b --factory-startup -P tools/sh.py — SH-L2 рассеянного света каждой зоны из панорам → game/data/sh.json"""
import bpy,numpy as np,json,glob,os
R=(__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+''; out={}
for p in sorted(glob.glob(R+'/game/level/*_pano.exr')):
    im=bpy.data.images.load(p); im.colorspace_settings.name='Non-Color'; w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(h,w,4)[::-1,:,:3].astype(np.float64); a=np.minimum(a,60)
    v=(np.arange(h)+.5)/h; u=(np.arange(w)+.5)/w; th=v[:,None]*np.pi; ph=(u[None,:]-.5)*2*np.pi; x=np.sin(th)*np.sin(ph); y=np.cos(th)*np.ones_like(ph); z=-np.sin(th)*np.cos(ph); dw=np.sin(th)*(np.pi/h)*(2*np.pi/w)
    Y=[.282095*np.ones_like(x),.488603*y,.488603*z,.488603*x,1.092548*x*y,1.092548*y*z,.315392*(3*z*z-1),1.092548*x*z,.546274*(x*x-y*y)]; A=[1,2/3,2/3,2/3,.25,.25,.25,.25,.25]; K=[.282095,.488603,.488603,.488603,1.092548,1.092548,.315392,1.092548,.546274]
    out[os.path.basename(p)[:-9]]=[[round(float((a[...,c]*Yi*dw).sum()*Ai*k),5) for c in range(3)] for Yi,Ai,k in zip(Y,A,K)]
json.dump(out,open(R+'/game/data/sh.json','w')); print('SH',list(out))
