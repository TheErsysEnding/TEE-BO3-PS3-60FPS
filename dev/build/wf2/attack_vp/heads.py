import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_vp')
from extract import *
H=heapscan(); H.pop('odd',None)
C=collections.Counter()
for a,(h,w) in sorted(H.items()):
    b=struct.unpack('>8H',h); nw=b[5]
    # number of instruction groups and words up to the return command
    i=3; ni=0
    while w[i]&0x3ffff==0xb80: n=w[i]>>18; ni+=n//4; i+=1+n
    rest=w[i:]
    try: ret=rest.index(0x20000)
    except ValueError: ret=None
    C[(b[1]-nw, b[2]==ni, b[2]-ni, b[3], b[4], ret is not None and i+ret+1-nw)]+=1
print('w1-nw, w2==instr, w2-instr, w3, w4, end-nw'); [print(k,n) for k,n in C.most_common(20)]
