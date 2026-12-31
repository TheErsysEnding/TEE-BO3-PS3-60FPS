"""m2mf.py rec : all copies of the chip in a recorded picture (subchannels 1..7) with source and target; is a mesh the SPE reads written by the chip in the same picture?"""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *; import collections
m=M(sys.argv[1]); b=None
for h in frame_start(m):
    n=sum(1 for x in walk(m,h)); b=(n,h) if b is None or n>b[0] else b
G={}; base,slot,ng=m.h[14],m.h[15],len(NAMES); st=[]; C=collections.Counter()
for a,me,V in walk(m,b[1]):
    if isinstance(me,str): print('end',hex(a),me); break
    if me==0x20001: continue
    ni=me>>16; me&=0xffff
    if me==0x1800:
        k=(V[0]>>4&0xfffff)-base-slot*2*ng
        if 0<=k<2*ng:
            if k&1:
                if st and st[-1]==k>>1: st.pop()
                if k in (1,3): break
            else: st.append(k>>1)
            continue
    if me<0x2000: continue
    for i,v in enumerate(V):
        r=me+(0 if ni else 4*i); G[r]=v; s=st[-1] if st else -1
        if r==0x2328 or (r==0x2328 and not v): pass
        if r&0x1fff==0x328 and r>>13==1: C[s,'m2mf','in %x:%x out %x:%x %x x %x'%(G.get(0x2184,0),G.get(0x230c,0),G.get(0x2188,0),G.get(0x2310,0),G.get(0x231c,0),G.get(0x2320,0))]+=1
        elif r in (0xa400,0x8400,0x6400): C[s,'inline %x'%r,'ctx %x:%x'%(G.get(0x6188,0),G.get(0x630c,0))]+=1
        elif r in (0xc40c,): C[s,'scaled','dst %x:%x src %x:%x'%(G.get(0x6188,0),G.get(0x630c,0),G.get(0xc184,0),G.get(0xc408,0))]+=1
for k,v in sorted(C.items()): print(v,'x step',k[0],NAMES[k[0]] if k[0]>=0 else '-',*k[1:])
print('methods',collections.Counter(k>>13 for k in G if k>=0x2000))
