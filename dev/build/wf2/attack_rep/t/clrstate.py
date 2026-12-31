"""clrstate.py rec..: register state at every clear of a recorded picture and at the place where rep_fill writes its table (in front of the scene's target set-up) """
import sys, collections; sys.path.insert(0,'@BO3@/build/wf2/mem')
from frame import *
REG=[0x194,0x200,0x204,0x208,0x20c,0x210,0x218,0x220,0x22c,0x234,0x2b8,0x2b4,0x2bc,0x2c0,0x2c4,0x324,0x8c0,0x8c4,0x1d7c,0x1d80,0x1d88,0x1d8c,0x1d90,0x1d98,0x1d9c,0x304,0x308,0x310,0x1e94,0x328,0xa6c,0xa74,0x348,0x350,0x370,0x374,0x1428]
for rec in sys.argv[1:]:
    m=Mem(rec); H=starts(m); base,slot=m.h[14],m.h[15]; G={}; W={}; st=[]; ng=len(NAMES); print('=====',rec)
    n=0; last=None; every=collections.Counter()
    for a,me,V in walk(m,H[0]):
        if isinstance(me,str): print('end',hex(a),me); break
        if me>=0x20000: continue
        non=me>>16; me&=0xffff
        if me==0x1800:
            k=(V[0]>>4&0xfffff)-base-slot*2*ng
            if 0<=k<2*ng:
                if k&1:
                    if st and st[-1]==k>>1: st.pop()
                    if k in(1,3): print('picture ends at',hex(a)); break
                else: st.append(k>>1)
                continue
            if (V[0]>>4&0xfffff)<8192: print('   report %08x at %x step %s'%(V[0],a,st[-1:]))
        if me>=0x2000: continue
        for i,v in enumerate(V):
            x=me if non else me+4*i
            if x>=0x2000: break
            if x in REG and G.get(x)!=v and x in (0x2b8,0x2b4,0x2bc,0x2c0,0x2c4,0x1d7c,0x1d98,0x1d9c,0x1d80,0x1d88): every[(x,v,tuple(st[-1:]))]+=1
            G[x]=v; W[x]=a
            if x==0x1d94:
                n+=1; print('clear %d %08x at %x step %s : '%(n,v,a,st[-1:])+' '.join('%x=%x'%(r,G.get(r,0xdeadbeef)) for r in REG if r in G))
    for k,v in sorted(every.items(),key=str): print('   set %x = %08x in step %s: %d times'%(k[0],k[1],k[2],v))
