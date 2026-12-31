"""shot2.py snap: server frame, then two user commands with shots, server frame ..: pose calculations: which object, who, how often again for the same object within one server frame"""
import sys; sys.path.insert(0,'@BO3@/build/wf1/r2_server'); import sv, collections, struct; from shot import *
snap=sys.argv[1]; m,cl=setup(snap); g=m.r32(0x17bb2e8+468); L=[]
def h(name,na):
    def f(m):
        c=[m.name(x) for x in m.chain(m.regs)[1:9]]; L.append((name,[x&0xffffffff for x in m.regs.r[3:3+na]],c)); return 'original'
    return f
for a,na in ((0x631bbc,4),(0x5f0c58,8),(0x5f0e50,6),(0x2a54b0,8),(0x38bec4,4)): m.hook(a,py=h('%x'%a,na),log=False)
lt=m.r32(0x1744a00+2412); m.w32(g+4,lt-30)
def out(t):
    C=collections.Counter(x[0] for x in L); print('==',t,dict(C)); 
    D=collections.Counter((x[1][0]) for x in L if x[0]=='631bbc'); print('  pose calculations %d for %d objects, by %s'%(sum(D.values()),len(D),collections.Counter(next((y for y in x[2] if y in('2a5910','3b5740','3ab5d8','6c6918','35c9e8')),x[2][3]) for x in L if x[0]=='631bbc').most_common(8))); print('  ',[('%x'%o,n) for o,n in D.items()]); L.clear()
T=lt-30
for fr in range(3):
    r=m.call(0x328340,lt+50*(fr+1),limit=10**8,check=False); print(m.where(r)[:60]); out('server frame %d'%fr)
    for j in range(2):
        T+=25; m.w32(cl+19548,T); r=m.call(0x2aa9f8,0,limit=10**8,check=False); print('cmd',r.n,m.where(r)[:60],'time',m.r32(g+4),'level',m.r32(0x1744a00+2412)); out('command')
