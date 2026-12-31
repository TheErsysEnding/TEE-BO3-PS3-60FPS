import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_order4'); sys.argv=['x']; from h4 import *
for name,cur in (('r20',0),('fire',1)):
    sc=Scene(name,cur); m=sc.m; want={e[0]>>2 for e in sc.E}
    for st in (2,13):
        a=sc.cmd(st)[3]; w=[m.u(a+4*i) for i in range(12)]; print(name,cur,st,'struct %x'%a,['%x'%x for x in w])
        for p in w:
            if 0x1000000<p<0x3c000000:
                try: H_=m.arr(p,4096).astype('>u4').tobytes()
                except Exception: continue
                h=np.frombuffer(H_,'>u2').reshape(-1,4); hit=[(c,int(np.isin(h[:,c],list(want)).sum())) for c in range(4)]; print('   %x'%p,hit,[' '.join('%04x'%x for x in r) for r in h[:3]])
