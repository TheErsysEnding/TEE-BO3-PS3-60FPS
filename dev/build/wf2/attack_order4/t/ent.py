import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_order4'); sys.argv=['x']; from h4 import *
def find(sc,vals):
    R=[]
    for f,a,n,o in sc.regs:
        if f=='-': continue
        w=np.memmap(f,'u1','r',offset=o,shape=(n//4*4,)).view('>u4')
        for i in np.flatnonzero(np.isin(w,vals)): R.append((a+4*int(i),int(w[i])))
    return R
for name,cur in (('r20',0),('r20',1)):
    sc=Scene(name,cur); m=sc.m; print(name,cur,'regions',[(hex(a),hex(n)) for f,a,n,o in sc.regs])
    for st in range(0,40):
        r=sc.rec(st); w=[m.u(r+4*i) for i in range(12)]
        if not 0x30000000<w[0]<0x3a000000: continue
        x=w[0]-0x30000000; hit=find(sc,[x|2,x|0x20000000]) if st in (1,2,3,13,14) else []
        print(st,'record',['%x'%q for q in w[:12]],'entered from',[('%x'%a,'%x'%v) for a,v in hit][:6])
