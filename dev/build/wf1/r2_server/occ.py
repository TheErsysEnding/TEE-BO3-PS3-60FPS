"""occ.py snap: the occluders of the world and what 3ee3a8 does with them in the main thread's picture"""
import sys, os; sys.path.insert(0,'@BO3@/build/wf1/r2_server'); import sv, collections, struct
snap=sys.argv[1]; m=sv.mk(snap,who='main'); w=m.r32(0xe10000-18288); n=m.r32(w+996); L=m.r32(w+1000); print(snap,'world %x occluders %d at %x'%(w,n,L))
fl=collections.Counter(m.r32(L+68*i) for i in range(n)); print('flags',{hex(k):v for k,v in fl.items()})
for i in range(3): b=m.read(L+68*i,68); print([hex(x) for x in struct.unpack('>5I',b[:20])],[round(x,2) for x in struct.unpack('>12f',b[20:])])
C=collections.Counter()
P={0x3ee770:'loop corner',0x3ee7f8:'not behind near',0x3eea54:'planes',0x3eec50:'after planes',0x3eec68:'kept',0x3eed0c:'stored',0x3eed9c:'replaced',0x3ee984:'clip a',0x3ee9c8:'clip b',0x3eea00:'edge visible',0x3ee758:'occluder'}
def h(k):
    def f(m): C[k]+=1; return 'original'
    return f
for a,k in P.items(): m.hook(a,py=h(k),log=False)
S={}
def pre(m): S['r']=(m.reg(3) if hasattr(m,'reg') else None); return 'original'
r=m.call(0x1e4de4,limit=10**8,check=False); print(r.n,m.where(r)[:60]); print(dict(C)); print('count',m.r32((407<<16)+12928))
V=(407<<16)+6588; k=m.r32((450<<16)+12928)>>24; print('view nr',k,'planes',m.r32(V+864*k+284))
