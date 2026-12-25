"""npy лайтмапы → 16-bit EXR для Godot (через Blender numpy? — пишем простой EXR без сжатия)"""
import numpy as np,struct,sys,os,glob
sys.path.insert(0,os.path.dirname(__file__)); from oidn import denoise
def exr(path,a):
    h,w,_=a.shape; a=a.astype(np.float16)[::-1] if False else a.astype(np.float16)
    def attr(n,t,d): return n.encode()+b'\0'+t.encode()+b'\0'+struct.pack('<i',len(d))+d
    ch=b''.join(c.encode()+b'\0'+struct.pack('<iiii',1,0,1,1) for c in 'BGR')+b'\0'
    hd=struct.pack('<ii',20000630,2)+attr('channels','chlist',ch)+attr('compression','compression',b'\0')+attr('dataWindow','box2i',struct.pack('<iiii',0,0,w-1,h-1))+attr('displayWindow','box2i',struct.pack('<iiii',0,0,w-1,h-1))+attr('lineOrder','lineOrder',b'\0')+attr('pixelAspectRatio','float',struct.pack('<f',1))+attr('screenWindowCenter','v2f',struct.pack('<ff',0,0))+attr('screenWindowWidth','float',struct.pack('<f',1))+b'\0'
    row=8+w*6; off=len(hd)+8*h; 
    with open(path,'wb') as f:
        f.write(hd); f.write(struct.pack('<%dQ'%h,*[off+i*row for i in range(h)]))
        for y in range(h): f.write(struct.pack('<ii',y,w*6)); f.write(a[y,:,2].tobytes()+a[y,:,1].tobytes()+a[y,:,0].tobytes())
if __name__=='__main__':
    for z in sys.argv[1:] or [os.path.basename(p)[:-7] for p in glob.glob('work/blend/*_lm.npy')]:
        a=np.load(f'work/blend/{z}_lm.npy').astype(np.float32); a=np.nan_to_num(a); print(z,a.shape,'mean %.3f p50 %.3f p99 %.2f max %.1f'%(a.mean(),np.median(a),np.percentile(a,99),a.max())); a=np.minimum(a,40); a=np.clip(denoise(a),0,24)[::-1]; exr(f'game/level/{z}_lm.exr',a)
        import shutil; q=f'work/blend/{z}_pano.exr'; os.path.exists(q) and shutil.copyfile(q,f'game/level/{z}_pano.exr')
