"""use0.py: does any recorded picture draw into, copy to or read from the first 768 KB of the chip's memory (0..bffff)? all recordings"""
import sys, glob, os, collections; sys.path.insert(0,'@BO3@/build/wf2/mem')
import frame
from frame import *
names=[os.path.basename(os.path.dirname(p)) for p in glob.glob('@BO3@/logs/snap/frame*/frame.cmd')]+[os.path.basename(p)[:-4] for p in glob.glob('@BO3@/logs/zm6/*.cmd')]
for rec in names:
    try: m=Mem(rec); H=starts(m)
    except Exception as e: print(rec,'cannot be read:',repr(e)[:80]); continue
    if not H: print(rec,'no start found'); continue
    hit=collections.Counter(); n=0; seen=collections.Counter()
    for a,me,V in walk(m,H[0]):
        if isinstance(me,str): break
        k=me&0xffff; n+=1
        if me&0x20000 or me in (0x20000,0x20001): continue
        for i,v in enumerate(V[:64]):
            r=k+(0 if me&0x10000 else 4*i)
            if r in (0x210,0x214,0x218,0x288,0x28c): seen[r]+=1; hit[(r,v)]+= v<0xc0000
            elif 0x1a00<=r<0x1c00 and r&0x1f==0: seen['tex']+=1; hit[('tex',v)]+= v<0xc0000 and i+1<len(V) and V[i+1]&3==1
            elif r in (0x6308,0x630c,0x2310,0x230c,0xa400): seen[r]+=1; hit[(r,v)]+= v<0xc0000
    h={('%s'%(x[0] if isinstance(x[0],str) else hex(x[0])),hex(x[1])):c for x,c in hit.items() if c}
    print(rec,n,'commands; surfaces %d, textures %d; below c0000:'%(sum(c for x,c in seen.items() if x!='tex'),seen['tex']),h)
