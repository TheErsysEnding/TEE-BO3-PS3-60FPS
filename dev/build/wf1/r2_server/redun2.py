"""redun2.py snap skip: inputs of the calls of server frame n+1 compared with frame n (after `skip` frames)"""
import sys, os; os.environ['PPCDEV']='@BO3@/build/wf1/r2_server/ppc'; sys.path.insert(0,'@BO3@/build/wf1/r2_server'); import sv, collections, numpy as np
from redun import T, MS
snap=sys.argv[1]; skip=int(sys.argv[2]); m=sv.mk(snap); t0=m.r32(0x1744a00+2412)
for i in range(skip):
    r=sv.frame(m,dt=50*1); print(i, r.n, m.where(r)[:60], m.r32(0x1744a00+2412))
m.costs('game'); m.option('mode',2); m.option('coldcache'); m.option('rminn',60)
RR=[]
for i in range(2):
    m.option('redun',1); c0=m.r32(0x1744a00+2412); r=sv.frame(m); m.option('redun',0); RR.append(np.frombuffer(m.redun(),T)); print('frame',r.n, r.cyc/MS, m.where(r)[:60])
A,B=RR; S={(int(a),int(b)) for a,b in zip(A['fn'],A['hin'])}; rep=np.array([(int(a),int(b)) in S for a,b in zip(B['fn'],B['hin'])]); R=B
ids={int(R['id'][i]):i for i in range(len(R))}; C=collections.defaultdict(lambda:[0,0.,0,0.,0,0,0,0.])
for i in range(len(R)):
    q=C[int(R['fn'][i])]; q[0]+=1; q[1]+=R['c'][i]
    if rep[i]:
        q[2]+=1; q[3]+=R['c'][i]; q[4]+=int(R['nw'][i]); q[5]+=int(R['nch'][i]); p=int(R['parent'][i]); bad=False
        while p in ids:
            j=ids[p]
            if rep[j]: bad=True; break
            p=int(R['parent'][j])
        if not bad: q[6]+=1; q[7]+=R['c'][i]
print('outermost repeated: %.3f ms of %.3f'%(sum(q[7] for q in C.values())/MS, r.cyc/MS))
print('  calls  incl ms | repeated  ms   | writes changing writes per repeated call | outermost ms')
for f,q in sorted(C.items(),key=lambda x:-x[1][3])[:60]: print('%7d %8.3f | %6d %8.3f | %6.0f %6.0f | %6d %8.3f %s'%(q[0],q[1]/MS,q[2],q[3]/MS,q[4]/max(1,q[2]),q[5]/max(1,q[2]),q[6],q[7]/MS,m.name(f)))
