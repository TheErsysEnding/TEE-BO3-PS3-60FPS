"""registers of the blended surfaces of step 31 (from the recorded pictures)"""
import sys, numpy as np, collections
sys.stdout.reconfigure(encoding='utf8',errors='replace')
D='@BO3@/build/wf2/mem/'
for r in ('frame2','frame3'):
    try: z=np.load(D+r+'.npz',allow_pickle=True); R=np.load(D+r+'_reg.npy',mmap_mode='r')
    except FileNotFoundError as e: print(r,'missing',e); continue
    print(r,z.files,R.shape)
    st=z['step']; g=lambda i,m:int(R[i][m>>2])
    C=collections.Counter(); K=(0x304,0x308,0x30c,0x310,0x314,0x318,0x320,0x324,0x328,0x32c,0x330,0x334,0x338,0x33c,0x340,0x344,0x348,0xa6c,0xa70,0xa74,0x1d84,0x1ea4,0x1ea8,0x1eac,0x183c,0x1fe8,0x1fec,0x380,0x300,0x1d60,0xa68,0x1d78,0x208)
    for i in np.nonzero((st>=30)&(st<=37))[0]:
        C[(int(st[i]),)+tuple(g(i,k) for k in K)]+=1
    for k,n in sorted(C.items()): print(n,'step',k[0],' '.join('%x=%x'%(a,v) for a,v in zip(K,k[1:])))
