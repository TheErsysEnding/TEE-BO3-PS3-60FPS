"""redun.py snap [frames]: which calls of one server frame get exactly the same inputs a second time (same frame, or the frame before)"""
import sys, os; os.environ['PPCDEV']='@BO3@/build/wf1/r2_server/ppc'; sys.path.insert(0,'@BO3@/build/wf1/r2_server'); import sv, collections, numpy as np
T=np.dtype([('fn','<u4'),('site','<u4'),('id','<u4'),('parent','<u4'),('nin','<u4'),('nw','<u4'),('nch','<u4'),('depth','<u4'),('hin','<u8'),('hout','<u8'),('a','<u8',6),('n','<u8'),('c','<f8')])
MS=3192e3
def take(m, fr=1, dump=0):
    m.costs('game'); m.option('mode',2); m.option('coldcache'); m.option('rminn',60); m.option('rdumpfn',dump); m.option('redun',1); r=sv.frame(m); m.option('redun',0); return r, np.frombuffer(m.redun(),T)
if __name__=='__main__':
    snap=sys.argv[1]; m=sv.mk(snap); r,R=take(m); print(r.n, m.where(r)[:80], len(R),'calls'); np.save('@BO3@/build/wf1/r2_server/redun_%s.npy'%snap,R)
    seen=set(); rep=np.zeros(len(R),bool); o=np.argsort(R['id'])
    for i in o:
        k=(int(R['fn'][i]),int(R['hin'][i]))
        if k in seen: rep[i]=True
        seen.add(k)
    C=collections.defaultdict(lambda:[0,0.,0,0.,0,0]); 
    for i in range(len(R)):
        q=C[int(R['fn'][i])]; q[0]+=1; q[1]+=R['c'][i]; 
        if rep[i]: q[2]+=1; q[3]+=R['c'][i]; q[4]+=int(R['nw'][i]); q[5]+=int(R['nch'][i])
    print('  calls  incl ms | repeated  ms   | writes changing writes per repeated call')
    for f,q in sorted(C.items(),key=lambda x:-x[1][3])[:70]: print('%7d %8.3f | %6d %8.3f | %6.0f %6.0f  %s'%(q[0],q[1]/MS,q[2],q[3]/MS,q[4]/max(1,q[2]),q[5]/max(1,q[2]),m.name(f)))
    # outermost repeated calls
    ids={int(R['id'][i]):i for i in range(len(R))}; out=collections.defaultdict(lambda:[0,0.])
    for i in np.nonzero(rep)[0]:
        p=int(R['parent'][i]); bad=False
        while p in ids:
            j=ids[p]
            if rep[j]: bad=True; break
            p=int(R['parent'][j])
        if not bad: q=out[int(R['fn'][i])]; q[0]+=1; q[1]+=R['c'][i]
    print('outermost repeated calls: %.3f ms'%(sum(q[1] for q in out.values())/MS))
    for f,q in sorted(out.items(),key=lambda x:-x[1][1])[:50]: print('%6d %8.3f  %s'%(q[0],q[1]/MS,m.name(f)))
