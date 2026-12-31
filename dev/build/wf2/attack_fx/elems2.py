"""elems2.py: do the effect definitions change while the game runs?  All elements of all effects in two snapshots of different moments (r20: calm, fire: machine gun into the horde), same name -> same bytes?"""
import sys; sys.dont_write_bytecode=True
from lib import *; import snapmem
PT=0x14f2780
def get(sn):
    S=snapmem.Snap(sn); a,n=S.u32(PT+24*39),S.u32(PT+24*39+8); q=S.u32(PT+24*39+20); fr=set()
    while a<=q<a+0x50*n and q not in fr: fr.add(q); q=S.u32(q)
    E={}
    for i in range(n):
        x=a+0x50*i
        if x in fr: continue
        h=S.rd(x,0x50); w=struct.unpack('>20I',h); c=struct.unpack('>4H',h[8:16]); N=sum(c); nm=S.rd(w[0],80).split(b'\0')[0].decode('latin1'); E.setdefault(nm,[]).append((x,h,S.rd(w[7],0x21c*N) if w[7] and N else b''))
    return E
A,B=get('r20'),get('fire'); print(len(A),len(B),'names; only in one:',len(set(A)^set(B))); same=diff=0; D=collections.Counter(); hd=0
for k in A:
    if k not in B: continue
    for (x,h,e),(y,g,f) in zip(A[k],B[k]):
        if h!=g: hd+=1
        if e==f: same+=1; continue
        diff+=1
        if len(e)==len(f):
            for i in range(0,len(e),4):
                if e[i:i+4]!=f[i:i+4]: D[i%0x21c]+=1
print('effects with equal elements',same,'different',diff,'heads different',hd,'different words by place in the element',[(hex(k),v) for k,v in D.most_common(12)])
print('effects twice in the pool (overridden ones keep an entry):',[(k,len(v)) for k,v in A.items() if len(v)>1][:10])
