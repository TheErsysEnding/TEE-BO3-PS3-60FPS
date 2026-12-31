"""types.py: element types of all effects and what their visuals point to"""
import sys; sys.dont_write_bytecode=True
from lib import *; import snapmem
PT=0x14f2780; S=snapmem.Snap('r20'); P={t:(S.u32(PT+24*t),S.u32(PT+24*t+4),S.u32(PT+24*t+8)) for t in range(110)}
def what(p):
    if not p: return '0'
    for t,(a,z,n) in P.items():
        if z and a<=p<a+z*n: return 'pool%d%s'%(t,'' if (p-a)%z==0 else '+%x'%((p-a)%z))
    return 'mem' if 0x10000<=p<0x40000000 else 'num'
a,z,n=P[39]; q=S.u32(PT+24*39+20); fr=set()
while a<=q<a+z*n and q not in fr: fr.add(q); q=S.u32(q)
C=collections.defaultdict(collections.Counter); m0,mz,mn=P[6]; EM=set()
MK=pickle.load(open('x/marks_r20c.pkl','rb')) if os.path.exists('x/marks_r20c.pkl') else None
print(type(MK), (list(MK.items())[:2] if isinstance(MK,dict) else MK[:2]) if MK else '')
for i in range(n):
    x=a+z*i
    if x in fr: continue
    w=struct.unpack('>20I',S.rd(x,80)); N=sum(struct.unpack('>4H',S.rd(x+8,8)))
    for j in range(N):
        e=w[7]+0x21c*j; ty=S.rd(e+0xc8,2); v=ty[1]; o=S.u32(e+0xe0); k=what(o)
        if k=='mem': 
            r=S.words(o,8); k='mem -> every 4: '+','.join(what(int(y)) for y in r[:4]) if v==1 else 'table of 40'
            if v>1: k+=': '+what(S.u32(o))+' '+what(S.u32(o+0x40))
        C[ty[0]][(min(v,2),k)]+=1
for t in sorted(C): print('type',t,sum(C[t].values()),C[t].most_common(7))
