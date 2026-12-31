import sys; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *
m=M('frame1'); Q=np.load('@BO3@/build/wf2/shadow/frame1_maps.npz'); S=np.fromfile('@BO3@/build/wf2/shadow/sim/zmem.bin','>u4')
fl=lambda r:((r>>8).astype(np.uint32)<<7).astype(np.uint32).view(np.float32)
for k,(off,y0,n,p) in enumerate(((0x1bb0000,0,1024,4096),(0x1bb0000,1024,1024,4096),(0x17b0000,0,512,2048),(0x18b0000,0,512,2048),(0x19b0000,0,512,2048),(0x1ab0000,0,512,2048))):
    c=fl(m.arr(0xc0000000+off+y0*p,n*p//4,'>u4').reshape(n,p//4)[:,:n]); o=(off+y0*p-0x1780000)//4; s=fl(S[o:o+n*p//4].reshape(n,p//4)[:,:n]); z=Q['z%d'%k].astype(np.float32); e=1e-4
    print('map',k,'sim=chip %.4f  mine=chip %.4f  sim=mine %.4f'%((abs(s-c)<e).mean(),(abs(z-c)<e).mean(),(abs(s-z)<e).mean()),'zero sim %.3f chip %.3f mine %.3f'%((s==0).mean(),(c==0).mean(),(z==0).mean()), 'sim>chip %.4f sim<chip %.4f'%((s>c+e).mean(),(s<c-e).mean()))
