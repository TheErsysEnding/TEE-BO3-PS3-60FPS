"""hotw.py from to [thread]: samples by instruction word in a range of our own code, both recordings, ms per picture"""
import sys, collections, json; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['prof.py','x','main']
import numpy as np, prof
a,b=int(A[0],16),int(A[1],16); th0=A[2] if len(A)>2 else 'main'
from capstone import *
md=Cs(CS_ARCH_PPC,CS_MODE_64|CS_MODE_BIG_ENDIAN)
import struct
E=open('@BO3@/build/patch/zm_t35s.elf','rb').read(); ph=struct.unpack('>Q',E[32:40])[0]; n=struct.unpack('>H',E[56:58])[0]
def rd(x,l):
    for i in range(n):
        t,fl,of,va,pa,fs,ms,al=struct.unpack('>IIQQQQQQ',E[ph+56*i:ph+56*i+56])
        if t==1 and va<=x<va+fs: return E[of+x-va:of+x-va+l]
out=[]
for name in ('v20_1','v20_0'):
    J=json.load(open(prof.D+name+'.prj')); nt=len(J['threads']); pw=J.get('words',14); R=prof.load(name,nt,pw); k=J['frame_ms']/len(R)
    th=J['threads'].index(th0); T=R[:,4+pw*th:4+pw*th+pw].astype(np.int64); wt=T[:,0]>>31!=0; pc=(T[:,0]&0x7fffffff)[~wt]; c=collections.Counter(pc[(pc>=a)&(pc<b)].tolist()); out.append({p:v*k for p,v in c.items()})
for x in range(a,b,4):
    w=rd(x,4); d=next(iter(md.disasm(w,x)),None); f,c=out[0].get(x,0),out[1].get(x,0)
    print('%x %s %-28s %s'%(x,w.hex(),(d.mnemonic+' '+d.op_str) if d else '.long',('%.3f %.3f '%(f,c)+'#'*int((f+c)*100)) if f+c else ''))
