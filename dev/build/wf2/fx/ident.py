"""which finished (shortened) programs of frame1 come from which template with which numbers: shortened hf0/hf1 programs compared byte by byte"""
import struct, os, sys; sys.path[:0]=['@BO3@/build/wf2/sim']
from simtool import fphash, fplen
def blob(n):
    b=open(n,'rb').read(); c,=struct.unpack_from('>I',b); o=4; O=[]
    for i in range(c): h=struct.unpack_from('>4I',b,o); o+=16; O.append((h,b[o:o+16*h[2]])); o+=16*h[2]
    return O
A=blob('x/hf36.blob'); B=blob('x/hf36s.blob'); have={f[:-3] for f in os.listdir('fp')}
hit=0
for (h,p),(k,q) in zip(A,B):
    n=fphash(q); print('%08x'%h[0],h[2],'->',k[2],n,'in frame1' if n in have else ''); hit+=n in have
print(hit,'of',len(A))
