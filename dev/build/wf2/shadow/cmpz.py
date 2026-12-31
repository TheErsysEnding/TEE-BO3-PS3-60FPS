"""compares the calculated shadow maps with the ones the chip left in its memory (frame1)"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *
m=M(sys.argv[1] if len(sys.argv)>1 else 'frame1'); Q=np.load('@BO3@/build/wf2/shadow/%s_maps.npz'%(sys.argv[1] if len(sys.argv)>1 else 'frame1'))
def zf(v):                                  # 24 bit float of the chip -> number
    e=v>>16&0xff if False else (v>>17); return None
for k,(off,y0,n,p) in enumerate(((0x1bb0000,0,1024,4096),(0x1bb0000,1024,1024,4096),(0x17b0000,0,512,2048),(0x18b0000,0,512,2048),(0x19b0000,0,512,2048),(0x1ab0000,0,512,2048))):
    r=m.arr(0xc0000000+off+y0*p,n*p//4,'>u4').reshape(n,p//4)[:,:n]; d=(r>>8).astype(np.uint32); f=(d<<7).astype(np.uint32).view(np.float32)
    z=Q['z%d'%k]; print('map',k,'raw',['%08x'%x for x in r[n//2,n//2:n//2+6]],'float min/max %.4f %.4f'%(np.nanmin(f),np.nanmax(f)),'mine %.4f %.4f'%(z.min(),z.max()),'zero mine %.3f chip %.3f'%((z==0).mean(),(d==0).mean()))
    a=np.abs(f-z); print('    share equal within 1e-4: %.4f, 1e-3: %.4f; both non zero: %.4f'%((a<1e-4).mean(),(a<1e-3).mean(),((a<1e-3)&(z>0)).sum()/max(1,(z>0).sum())))
