import sys; sys.path.insert(0,'@BO3@/build/wf1/r2_server'); import sv, collections
snap=sys.argv[1]; m=sv.mk(snap); L=[]
def h(name,na):
    def f(m):
        c=[m.name(x) for x in m.chain(m.regs)[1:9]]; L.append((name,[x&0xffffffff for x in m.regs.r[3:3+na]],c)); return 'original'
    return f
m.hook(0x631bbc,py=h('631bbc',6),log=False); m.hook(0x38bec4,py=h('38bec4',4),log=False)
r=sv.frame(m); print(r.n,m.where(r)[:60])
for x in L: print(x[0],' '.join('%x'%y for y in x[1]),'|',' < '.join(x[2]))
