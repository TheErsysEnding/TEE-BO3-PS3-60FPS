"""why do the pixels of the blood sprites change nothing? alpha of 8 bits, corner alpha, texture alpha that would be needed"""
import numpy as np, sys
T=np.fromfile('px3.tri','<f4').reshape(-1,40); H=T[:,:4].copy().view('<u4'); P=np.memmap('px3.pix','<u8',mode='r'); print(len(P),'pixels',len(T),'triangles; draws',sorted(set(H[:,1]))[:80])
tri=(P>>np.uint64(37)).astype(np.int64); ch=(P>>np.uint64(16)&np.uint64(1)).astype(np.int32); al=(P>>np.uint64(8)&np.uint64(255)).astype(np.int32); mx=(P&np.uint64(255)).astype(np.int32)
dr=H[tri,1]
inst={}
for l in open('a_frame3_draws.txt'):
    q=l.split()
    if q[1]=='36': inst[int(q[2])]=(q[24],int(q[17]),int(q[20]))
for d in np.unique(dr):
    m=dr==d; n=m.sum()
    if n<20000: continue
    a=al[m]; c=ch[m]; t=np.nonzero(H[:,1]==d)[0]; A=T[t][:,[4+12*k+8+3 for k in range(3)]]
    print('draw %d (table %s) pixels %d: changed %.1f%%; alpha8 = 0: %.1f%%, 1: %.1f%%, 2-3: %.1f%%, 4-15: %.1f%%, more: %.1f%%; unchanged with alpha8 >= 1: %.1f%%; corner alpha %s'%(d,inst.get(int(d)),n,100*c.mean(),100*(a==0).mean(),100*(a==1).mean(),100*((a>1)&(a<4)).mean(),100*((a>3)&(a<16)).mean(),100*(a>15).mean(),100*((a>0)&(c==0)).mean(),np.round(np.unique(np.round(A,3)),3)[:12]))
