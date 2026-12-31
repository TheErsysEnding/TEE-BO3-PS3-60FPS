"""twelve.py: on the console 12 lists with 7,924 -> 1,798 triangles were made between the copies of the shadow maps, after everything had been filled. Which things can that be? From the run on the snapshot r20: every
draw with a short list (triangles before and after), put together by thing (same placement in the world), in all six maps. Looks for one or two things whose lists give exactly these three numbers"""
import os,sys,collections,itertools; os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); sys.argv=['x']; sys.path.insert(0,'@BO3@/build/wf2/shadow/cut'); import numpy as np
from cmpcut import *
P='@BO3@/build/wf2/shadow/cut/run/out/'; O=[]; f4=lambda v: struct.unpack('>f',struct.pack('>I',v))[0]
for t in range(23,29):
    a=run(P+'ref_%d_0.bin'%t,t)[1]; b=run(P+'fin_%d_109.bin'%t,t)[1]; j=0
    for d in a:
        n=d[2]//3; C=d[5]; pl=tuple(C.get(4*k+i,0) for k in (376,377,378,379) for i in range(3)); of=tuple(C.get(4*392+i,0) for i in range(4)); kind=None
        if j<len(b) and b[j][0]==d[0]:
            e=b[j]
            if e[1]==d[1] and e[2]==d[2]: kind=('game',n); j+=1
            elif e[2]<d[2]: 
                kn=e[3].reshape(-1,3); ko=d[3].reshape(-1,3); k=0
                for x in ko:
                    if k<len(kn) and (kn[k]==x).all(): k+=1
                if k==len(kn): kind=('short',e[2]//3); j+=1
        if kind is None: kind=('gone',0)
        O.append((t,d[1]&0x7fffffff,n,kind,pl,of,'%x'%d[9]))
    print('list',t,collections.Counter(o[3][0] for o in O if o[0]==t),'lists made',sum(o[3][0]=='short' for o in O if o[0]==t),'triangles %d -> %d'%(sum(o[2] for o in O if o[0]==t and o[3][0]=='short'),sum(o[3][1] for o in O if o[0]==t and o[3][0]=='short')))
import pickle; pickle.dump(O,open('@BO3@/build/wf2/shadow/cut/run/twelve.pkl','wb'))
G=collections.defaultdict(list)
for o in O:
    if o[3][0]=='short': G[(o[0],)+tuple(round(f4(x),1) for x in o[4])].append(o)
S=[(len(v),sum(o[2] for o in v),sum(o[3][1] for o in v),k[0],k[10:13],[hex(o[1]) for o in v][:3]) for k,v in G.items()]
print(len(S),'things with short lists (per map)')
for r in (1,2,3):
    H=0
    for c in itertools.combinations([s for s in S if s[0]<=12],r):
        if sum(x[0] for x in c)==12 and sum(x[1] for x in c)==7924 and sum(x[2] for x in c)==1798: print('EXACT',c); H+=1
        if H>5: break
