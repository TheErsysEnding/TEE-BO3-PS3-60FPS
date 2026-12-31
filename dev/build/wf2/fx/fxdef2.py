"""fxdef2.py [n]: the pointers of the blood materials and what stands around them"""
from fxlib import *; import numpy as np, fxmat0
S=snap(); R=fxmat0.rows(); M={r[0]:r for r in R}; H=pickle.load(open(D+'x/mhits.pkl','rb'))
def tex(m):
    w=[int(x) for x in S.words(m,10)]; O=[]
    for k in range(((w[8] or w[9])-w[7])//24 if w[7] else 0): d=struct.unpack('>6I',S.rd(w[7]+24*k,24)); O.append(('%08x'%d[0],S.u32(d[3]+4) if S.ok(d[3],8) else 0))
    return O
B=[m for m in M if any(a in (0x430c700,0x31a9680,0x317eb80) for _,a in tex(m))]
for m in B: print('%x'%m,M[m][1],M[m][2],{v[0]:tuple(round(x,3) for x in v[1]) for v in M[m][3].values()},[('%s:%x'%t) for t in tex(m)])
HB=[(a,m) for a,m in H if m in B and 0x30000000<=a<0x3a000000 and S.u32(a-4)!=6]; print(len(HB),'pointers'); 
for a,m in HB[:int(sys.argv[1]) if len(sys.argv)>1 else 6]:
    print('%x -> %x %s'%(a,m,M[m][1])); w=S.words(a-0xe0,0x50)
    for i in range(0,0x50,8): print('   %+05x '%(4*i-0xe0)+' '.join('%08x'%int(x) for x in w[i:i+8]),' '.join('%.3g'%struct.unpack('>f',struct.pack('>I',int(x)))[0] if 0x30000000<int(x)<0x4b000000 or 0xb0000000<int(x)<0xcb000000 else '-' for x in w[i:i+8]))
