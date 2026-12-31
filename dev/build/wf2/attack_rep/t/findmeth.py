"""findmeth.py: where does the PPE code of the executable build the command words of reports, conditions, counters, labels, report object? (lis/ori pairs, addi forms, words in the data) + the SPE programs"""
import sys, struct, bisect, glob, os; sys.path.insert(0,'@BO3@/src'); sys.stdout.reconfigure(encoding='utf8')
D=open('@BO3@/input/EBOOT.elf','rb').read()
phoff,=struct.unpack_from('>Q',D,32); n,=struct.unpack_from('>H',D,56); S=[struct.unpack_from('>2I6Q',D,phoff+56*i) for i in range(n)]
for s in S: print('seg type %x flags %x off %x v %x fs %x ms %x'%(s[0],s[1],s[2],s[3],s[5],s[6]))
from strref import own
M={0x1a8:'report object',0x1800:'report',0x1e98:'condition',0x17c8:'counter clear',0x17cc:'counter on',0x1a4:'label object',0x1d6c:'label offset',0x1d70:'label back',0x1d74:'label tex',0x64:'sem offset'}
t=S[0]; B=t[3]; N=t[5]//4; W=struct.unpack('>%dI'%N,D[t[2]:t[2]+N*4])
want={}
for m,nm in M.items():
    for c in range(1,5): want[(c<<18)|m]=(nm,c)
    want[m]=(nm,0)
hits=[]
for i,w in enumerate(W):
    if w>>26==15 and w>>16&31==0:
        rd=w>>21&31; v=(w&0xffff)<<16
        for j in range(i+1,min(i+24,N)):
            x=W[j]; op=x>>26
            if op==24 and x>>21&31==rd:
                y=v|x&0xffff
                if y in want and y>>16: hits.append((B+j*4,want[y],y))
                if x>>16&31==rd: break
            elif op in(14,12) and x>>16&31==rd:
                im=x&0xffff; im-=0x10000 if im&0x8000 else 0; y=(v+im)&0xffffffff
                if y in want and y>>16: hits.append((B+j*4,want[y],y))
                if x>>21&31==rd: break
            elif op==15 and x>>21&31==rd: break
import collections
C=collections.OrderedDict()
for a,(nm,c),y in hits: C.setdefault((nm,c),[]).append((a,own(a)))
for k,v in C.items():
    print(k,len(v),' '.join('%x(%x)'%q for q in v[:60]))
for i in range(len(S)):
    if S[i][0]!=1: continue
    o,v,fs=S[i][2],S[i][3],S[i][5]
    for y,(nm,c) in want.items():
        if not y>>16 or nm in('label tex',): continue
        k=D.find(struct.pack('>I',y),o,o+fs); L=[]
        while k>=0:
            if (k-o)%4==0: L.append(v+k-o)
            k=D.find(struct.pack('>I',y),k+1,o+fs)
        if L: print('data word %08x %s x%d in seg %x:'%(y,nm,c,v),len(L),' '.join('%x'%z for z in L[:24]))
