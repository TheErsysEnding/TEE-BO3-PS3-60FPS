"""t0mat.py: which materials have the first pictures of the recorded effect draws (offsets), with the marks of version 20"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import sys,struct,collections,pickle,json; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/fpload','@BO3@/src','@BO3@/build/wf2/fx/flat']; sys.stdout.reconfigure(encoding='utf8',errors='replace')
from snapmem import Snap
F='@BO3@/build/wf2/fx/'; M,IM=pickle.load(open(F+'flat/mats2.pkl','rb')); K={n:(w,o,b) for m,n,a,w,o,b,same in pickle.load(open('@BO3@/build/wf2/attack_fx/x/live2.pkl','rb'))}
S=Snap('r20c'); OFF=collections.defaultdict(set)
for m in M:
    for h,im in m['T']:
        w=[int(x) for x in S.words(im,14)]
        for x in w[:14]: OFF[x & 0x7fffffff].add((im,)); 
R=collections.defaultdict(list)
for k in (2,3):
    J=json.load(open(F+'x/mk%d.json'%k)); C=collections.Counter()
    for st,no,h,n,w,one,f0,t2,t0,tw,th in J['draws']:
        if st==36 and n: C[h[:8],t0]+=n
    print('frame',k)
    for (h,t0),n in C.most_common(20):
        ims={q[0] for q in OFF.get(int(t0,16),())}; mm=[m['name'] for m in M if any(im in ims for _,im in m['T'])]; print(n,h,t0,[IM.get(i) for i in ims],[(x,K.get(x)) for x in mm if x in K][:6])
