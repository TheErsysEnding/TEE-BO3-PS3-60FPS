"""pure.py snap: calls that change no memory (outermost ones), by function: what is only asked, not done"""
import sys, os, collections, json; os.environ['OPENBLAS_NUM_THREADS']='1'; import numpy as np
snap=sys.argv[1]; R=np.load('@BO3@/build/wf1/r2_server/%s_%s.npy'%(sys.argv[3] if len(sys.argv)>3 else 'redun',snap)); MS=3192e3; ids={int(x):i for i,x in enumerate(R['id'])}; P=[ids.get(int(p),-1) for p in R['parent']]
J=json.load(open('@BO3@/build/patch/zm_t35s.parts.json')); NM={}
for n,q in J['parts'].items():
    for k,v in (q.get('sym') or {}).items(): NM.setdefault(int(v,16) if isinstance(v,str) else v,n.split('_')[-1]+':'+k.lstrip('.'))
C=collections.defaultdict(lambda:[0,0.,collections.Counter()]); T=0
for i in range(len(R)):
    if R['nch'][i]==0 and not (P[i]>=0 and R['nch'][P[i]]==0):
        q=C[int(R['fn'][i])]; q[0]+=1; q[1]+=R['c'][i]/MS; T+=R['c'][i]/MS
        if P[i]>=0: q[2]['%x'%int(R['fn'][P[i]])]+=R['c'][i]/MS
print('pure calls together %.3f ms of %.3f'%(T,sum(R['c'][i] for i in range(len(R)) if P[i]<0)/MS))
for f,q in sorted(C.items(),key=lambda x:-x[1][1])[:int(sys.argv[2]) if len(sys.argv)>2 else 60]: print('%7.3f ms %5d x %6.2f us  %x %s | %s'%(q[1],q[0],q[1]*1000/q[0],f,NM.get(f,''),' '.join('%s %.3f'%x for x in q[2].most_common(5))))
