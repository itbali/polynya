"""шумодав Open Image Denoise из состава Blender, фильтр RT hdr (ctypes)"""
import ctypes as C,numpy as np
L=C.CDLL('/Applications/Blender.app/Contents/Resources/lib/libOpenImageDenoise.dylib')
V=C.c_void_p; Z=C.c_size_t
def sig(n,r,*a): f=getattr(L,n); f.restype=r; f.argtypes=list(a); return f
new=sig('oidnNewDevice',V,C.c_int); cdev=sig('oidnCommitDevice',None,V); nf=sig('oidnNewFilter',V,V,C.c_char_p); setb=sig('oidnSetFilterBool',None,V,C.c_char_p,C.c_bool)
buf=sig('oidnNewBuffer',V,V,Z); bdat=sig('oidnGetBufferData',V,V); sfi=sig('oidnSetFilterImage',None,V,C.c_char_p,V,C.c_int,Z,Z,Z,Z,Z); cf=sig('oidnCommitFilter',None,V); ex=sig('oidnExecuteFilter',None,V); err=sig('oidnGetDeviceError',C.c_int,V,C.POINTER(C.c_char_p)); rf=sig('oidnReleaseFilter',None,V); rb=sig('oidnReleaseBuffer',None,V)
_d=None
def denoise(a):
    """a: float32 HxWx3 → очищенный"""
    global _d
    if _d is None: _d=new(1); cdev(_d)   # 1 = CPU
    h,w,_=a.shape; n=h*w*12; bi,bo=buf(_d,n),buf(_d,n); src=np.ascontiguousarray(a,np.float32); C.memmove(bdat(bi),src.ctypes.data,n)
    f=nf(_d,b'RT'); setb(f,b'hdr',True); sfi(f,b'color',bi,3,w,h,0,0,0); sfi(f,b'output',bo,3,w,h,0,0,0); cf(f); ex(f); m=C.c_char_p()
    if err(_d,C.byref(m)): print('OIDN:',m.value)
    o=np.empty((h,w,3),np.float32); C.memmove(o.ctypes.data,bdat(bo),n); rf(f); rb(bi); rb(bo); return o
