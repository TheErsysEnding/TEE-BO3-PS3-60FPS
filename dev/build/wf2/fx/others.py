"""others.py: what are the pointers to effect materials that are in no effect element?"""
from fxlib import *; import fxmat0
S=snap(); u=S.u32; EL=pickle.load(open(D+'x/elems.pkl','rb')); M={r[0]:r for r in fxmat0.rows()}; ins=set()
for n,i,a,b,L in EL:
    for q in range(135): ins.add(a+4*q)
    if b[0xc9]>1: v=struct.unpack(">I",b[0xe0:0xe4])[0]; ins|={v+64*k for k in range(b[0xc9])}
R=[(a,m) for a,m in pickle.load(open(D+'x/mhits.pkl','rb')) if 0x30000000<=a<0x3a000000 and u(a-4)!=6 and a not in ins]; print(len(R)); G=collections.Counter(); ex={}
for a,m in R:
    w=[int(x) for x in S.words(a-32,24)]; key=tuple('p' if 0x30000000<=x<0x3a000000 else 'm' if 0x137da40<=x<0x13a5a40 else 'P' if 0x1240000<=x<0x1500000 else '0' if x==0 else '.' for x in w[4:14]); G[key]+=1; ex.setdefault(key,[]).append((a,m,w))
for k,n in G.most_common(14):
    a,m,w=ex[k][0]; print(n,''.join(k),'%x'%a,M[m][1],' '.join('%08x'%x for x in w))
print(collections.Counter((a>>24,) for a,m in pickle.load(open(D+'x/mhits.pkl','rb')) if not 0x30000000<=a<0x3a000000))
print('--- place relative to the elements'); B=sorted((a,n,i) for n,i,a,b,L in EL); import bisect; K=[x[0] for x in B]; C=collections.Counter(); far=[]
EE={(n,i):b for n,i,a,b,L in EL}
for a,m in R:
    j=bisect.bisect_right(K,a)-1; o=a-K[j]
    if o<0x21c: C['inside',hex(o)]+=1
    else: C['outside']+=1; far.append((a,o,B[j],m))
print(C); 
for a,o,b,m in far[:40]: print('%x'%a,'+%x behind'%o,b[1],b[2],M[m][1],[ '%08x'%int(x) for x in S.words(a-0x2c,4)])
