import sys; sys.path.insert(0,'@BO3@/build/wf1/r2_server'); import sv, mk, cmpsv, collections
snap=sys.argv[1]; sets=int(sys.argv[2]); at=0xd3ed00; X,y0,n=mk.patch('ik',at); at+=n+127&~127; P,y,n=mk.patch('pose2',at,cdefs=['-DSETS=%du'%sets],WORK=0x2c9b680 if sets==16 else 0x2c9eb00,STAT=1); WK=0x2c9b680 if sets==16 else 0x2c9eb00
m=sv.mk(snap,extra=X+P); C=collections.Counter(); cur=['']
def h(n):
    def f(m): C[n+' < '+m.name(m.chain(m.regs)[1])]+=1; return 'original'
    return f
for n in ('.o_hit','.o_geo','.look','.store','.find','.same'): m.hook(y[n],py=h(n),log=False)
m.hook(y['ik'] if 'ik' in y else 0x68c7d0,py=h('ik slow'),log=False); m.hook(y0['ik_ask'],py=h('ik'),log=False)
for n,r in cmpsv.steps(m,snap): print(n,r.n,dict(C)); print('    on lock hits misses merged busy parents turn out',m.r32(WK,9)); C.clear()
