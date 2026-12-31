import numpy as np, sys, collections
a=np.fromfile(sys.argv[1],np.uint32).reshape(-1,8); print(len(a)); kind=a[:,0]&255; cyc=a[:,7].astype(np.int64)
lo,hi=int(sys.argv[2]),int(sys.argv[3])
for q in a[lo:hi]: print('%10.2f us k%d cmd %3x ls %5x ea %8x n %5x pc %5x lr %5x'%(q[7]/3192.,q[0]&255,q[1],q[2],q[3],q[4],q[5],q[6]))
c=collections.Counter((int(q[1]),int(q[5]),int(q[6]),int(q[4]) if q[4]<0x100 else 0) for q in a)
print('by place'); 
for k,v in sorted(c.items(),key=lambda x:-x[1])[:45]: print('cmd %x pc %x lr %x n %x: %d'%(k+(v,)))
