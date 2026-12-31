"""redan.py snap [min]: evaluates redm0 / redm1: outermost calls of the second picture whose inputs were all the same in the first"""
import sys, os, json, collections; os.environ['OPENBLAS_NUM_THREADS']='1'; import numpy as np
snap=sys.argv[1]; D='@BO3@/build/wf1/r2_server/'; MS=3192e3; A=np.load(D+'redm0_%s.npy'%snap); B=np.load(D+'redm1_%s.npy'%snap)
J=json.load(open('@BO3@/build/patch/zm_t35s.parts.json')); NM={}
for n,q in J['parts'].items():
    for k,v in (q.get('sym') or {}).items(): NM.setdefault(int(v,16) if isinstance(v,str) else v,n.split('_')[-1]+':'+k.lstrip('.'))
S={(int(a),int(b)):(int(h),int(n)) for a,b,h,n in zip(A['fn'],A['hin'],A['hout'],A['nch'])}; ids={int(x):i for i,x in enumerate(B['id'])}
rep=np.array([(int(a),int(b)) in S for a,b in zip(B['fn'],B['hin'])]); C=collections.defaultdict(lambda:[0,0.,0,0.,collections.Counter()])
tot=sum(B['c'][i] for i in range(len(B)) if int(B['parent'][i]) not in ids)/MS
for i in range(len(B)):
    q=C[int(B['fn'][i])]; q[0]+=1; q[1]+=B['c'][i]/MS
    if rep[i]:
        p=int(B['parent'][i])
        if p in ids and rep[ids[p]]: continue
        # any ancestor repeated?
        ok=True
        while p in ids:
            if rep[ids[p]]: ok=False; break
            p=int(B['parent'][ids[p]])
        if ok: q[2]+=1; q[3]+=B['c'][i]/MS; pp=int(B['parent'][i]); q[4]['%x'%int(B['fn'][ids[pp]]) if pp in ids else '-']+=B['c'][i]/MS
print('second picture %.3f ms (calls of 60 instructions and more), outermost repeated %.3f ms'%(tot,sum(q[3] for q in C.values())))
for f,q in sorted(C.items(),key=lambda x:-x[1][3])[:int(sys.argv[2]) if len(sys.argv)>2 else 60]: print('%6d calls %7.3f ms | same %5d %7.3f ms %x %s | %s'%(q[0],q[1],q[2],q[3],f,NM.get(f,''),' '.join('%s %.3f'%x for x in q[4].most_common(4))))
