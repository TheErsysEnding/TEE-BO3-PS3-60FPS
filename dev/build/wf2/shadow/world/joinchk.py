"""joinchk.py a b: do the lists of two versions of the job draw exactly the same triangles in the same order with the same state, when neighbouring draws with the same state and consecutive indices count as one? (files run/out/<a>_<list>_0.bin); lists 29 / 30 (depth pass) must be the same byte for byte"""
import sys; NM_=sys.argv[1:]; sys.argv=['x']; sys.path.insert(0,'@BO3@/build/wf2/shadow/world'); from cmpcut import *
P='@BO3@/build/wf2/shadow/world/run/out/'; bad=0
def norm(D):
    O=[]
    for d in D:
        if O and O[-1][0]==d[0] and O[-1][1]+2*O[-1][2]==d[1]: O[-1][2]+=d[2]
        else: O.append([d[0],d[1],d[2]])
    return O
for t in range(23,29):
    a,b=run(P+'%s_%d_0.bin'%(NM_[0],t),t),run(P+'%s_%d_0.bin'%(NM_[1],t),t); x,y=norm(a[1]),norm(b[1]); ok=x==y; bad+=not ok
    print('  list %d: draws %d -> %d, words %d -> %d, indices %d / %d, the same when joined: %s'%(t,len(a[1]),len(b[1]),a[2],b[2],sum(d[2] for d in a[1]),sum(d[2] for d in b[1]),ok))
for t in (29,30):
    a,b=Mem(P+'%s_%d_0.bin'%(NM_[0],t)),Mem(P+'%s_%d_0.bin'%(NM_[1],t)); ok=a.P==b.P; bad+=not ok; print('  depth pass list %d: %d blocks of 16 bytes, equal: %s'%(t,len(a.P),ok))
print('JOIN:','all right' if not bad else '%d WRONG'%bad)
