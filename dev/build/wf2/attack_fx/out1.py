"""out1.py: marks as fxp.c computes them, and all pointers to the materials from outside of the effect elements"""
from lib import *; import fxmat0, bisect
S=snap(); u=S.u32; P=0x14f2780
def marks(S):
    u=S.u32; e0,es,en=u(P+24*39),u(P+24*39+4),u(P+24*39+8); m0,ms,mn=u(P+24*6),u(P+24*6+4),u(P+24*6+8); fe=set(); q=u(P+24*39+20)
    while e0<=q<e0+es*en: fe.add(q); q=u(q)
    used=collections.defaultdict(list); two=set(); inside=set()
    for i in range(en):
        x=e0+es*i
        if x in fe: continue
        a=u(x+0x1c); n=sum(struct.unpack('>4H',S.rd(x+8,8)))
        if not 0x10000<=a<0x40000000: continue
        for k in range(n):
            el=a+0x21c*k; b=S.rd(el,0x21c); f=struct.unpack('>I',b[0xbc:0xc0])[0]; c=struct.unpack('>I',b[0xc0:0xc4])[0]; v=b[0xc9]; o=struct.unpack('>I',b[0xe0:0xe4])[0]; t=bool(f&0x10000000 and f&0x0400ff00 and c>>16)
            for q in range(135): inside.add(el+4*q)
            for j in range(v):
                g=o if v==1 else (u(o+0x40*j) if 0x10000<=o<0x40000000 else 0); inside.add(el+0xe0 if v==1 else o+0x40*j)
                if m0<=g<m0+ms*mn and (g-m0)%ms==0: used[g].append((S.cs(u(x),70),k,b[0xc8],f,c>>16,t)); two.add(g) if t else None
    return used,two,inside
used,two,inside=marks(S); M={r[0]:r for r in fxmat0.rows()}; H=pickle.load(open('@BO3@/build/wf2/fx/x/mhits.pkl','rb')); R=collections.defaultdict(list)
for a,m in H:
    if a in inside: continue
    R[m].append(a)
pickle.dump((dict(used),two),open(HERE+'x/marks_r20c.pkl','wb'))
z=[m for m in M if m in used and m not in two]; print(len(M),'effect materials, z =1:',len(z),'two pictures',len([m for m in M if m in two]),'no element',len([m for m in M if m not in used]))
for m in sorted(M): 
    if m not in used: print('  no element',hex(m),M[m][1],[hex(a) for a in R[m]][:6])
C=collections.Counter()
for m in M:
    for a in R[m]: C[a>>20]+=1
print({hex(k):v for k,v in sorted(C.items())})
for m in sorted(z):
    q=[a for a in R[m] if a<0x1000000 or a>=0x1500000]
    if q: print('z=1 and pointers elsewhere',hex(m),M[m][1],[hex(a) for a in q][:10])
