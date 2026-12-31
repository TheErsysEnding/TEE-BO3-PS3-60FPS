"""up.py addr..: tree of callers upwards (bl/b and descriptors in the data)"""
import sys,struct; sys.path.insert(0,'@BO3@/src')
from xref import W,B,D
from strref import own
import collections
C=collections.defaultdict(list)
for i,w in enumerate(W):
    if w>>26==18 and not w&2:
        d=w&0x3fffffc; d-=(d&0x2000000)<<1; C[B+i*4+d].append(B+i*4)
def desc(t):
    k=struct.pack('>I',t); i=D.find(k); L=[]
    while i>=0:
        if i%4==0: L.append(i+0x10000 if i<0xdb36cc else 0xdd0000+i-0xdc0000)
        i=D.find(k,i+1)
    return L
def up(t,d,seen,maxd):
    for a in C.get(t,[]):
        o=own(a); print('  '*d+'<- %x in %x'%(a,o))
        if o not in seen and d<maxd: seen.add(o); up(o,d+1,seen,maxd)
    for x in desc(t): print('  '*d+'<- address stored at %x'%x)
if __name__=='__main__':
    m=int(sys.argv[1])
    for s in sys.argv[2:]:
        t=int(s,16); print('%x'%t); up(t,1,{t},m)
