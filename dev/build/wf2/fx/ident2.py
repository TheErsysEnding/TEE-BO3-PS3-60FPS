"""names every finished effect program of frame1: template + numbers -> x/ident.pkl {hash: (template, numbers)}"""
from fxlib import *; import fxmat0, json
T=templates(); E=(0.107747,0,9.28104,9.28104)
import struct
# exact bits of the numbers from the recorded programs
B=blob_read('x/hf36.blob')
def bits(prog,q): return tuple(struct.unpack('>f',struct.pack('>I',sw(x)))[0] for x in struct.unpack_from('>4I',prog,16*q))
SAMPLE={}
for h,p in B:
    for n,t in T.items():
        if len(t.prog)!=len(p): continue
        m=bytearray(p); [m.__setitem__(slice(16*q,16*q+16),bytes(16)) for c,d,P in t.con for q in P]
        if bytes(m)==t.prog: SAMPLE[n]={c:bits(p,P[0]) for c,d,P in t.con}
print({k:v for k,v in SAMPLE.items()})
ROLE={}                                    # what the entries mean: by the order desat, exposure, K, levels, scale, tint, flag, near
for n,d in {'84eaf22a':'d e k l s t f n','f8527630':'d e k l s t f n','df736c10':'d e k l s f n','ee56714d':'d e l s t n','4ca6cd11':'d e l s t n','bbc1ecdb':'d e k s t f n','b40d2c2a':'d e k l s f n','ba2b94b3':'d e l s n'}.items(): ROLE[n]=d.split()
def loose(p):
    """program with the built-in numbers rounded (the SPE cuts off, the PC copy of it rounds: last bit)"""
    import struct as T; o=0; K=[]
    while o<len(p):
        w=[sw(x) for x in T.unpack_from('>4I',p,o)]; K.append(tuple(w)); o+=16; op=w[0]>>24&63; n={0:0,61:0,62:0,18:0}.get(op,3 if op==4 else 2 if op in(2,3,5,6,7,8,9,10,11,12,13,14,15,47,49,56,58,59) else 1)
        if not w[2]>>31 and any(v&3==2 for v in w[1:1+n]): K.append(tuple('%.5g'%T.unpack('>f',T.pack('>I',sw(x)))[0] for x in T.unpack_from('>4I',p,o))); o+=16
        if w[0]&1: break
    return tuple(K)
if __name__=='__main__':
    any_=SAMPLE['84eaf22a']; ex=any_[1]; tint=any_[5]; near=any_[7]; J=[]; KEY=[]
    seen=set()
    for m,name,P,c in fxmat0.rows():
        k=c.get('5b979c26',('',(0,0,0,0)))[1]; l=c.get('4bfb8031',('',(0,1,0,1)))[1]; f=c.get('e5273d62',('',(0,0,0,0)))[1]
        for n in P:
            if n not in ROLE: continue
            v={'d':(0,0,0,0),'e':ex,'k':k,'l':l,'s':(1,0,0,0),'t':tint,'f':f,'n':near}; r={i:v[q] for i,q in enumerate(ROLE[n])}; key=(n,tuple(sorted(r.items())))
            if key in seen: continue
            seen.add(key); J.append((fill(T[n].prog,T[n].con,r),T[n].regs)); KEY.append(key)
    print(len(J),'combinations'); O=[]; 
    for i in range(0,len(J),12):      # one job of the SPE at a time (the table of 512 entries forgets otherwise)
        o,t=shorten(J[i:i+12]); O+=o
    H={}
    for (p,r),(q,g),k in zip(J,O,KEY): H[loose(q)]=(k[0],dict(k[1])); H.setdefault(loose(p),(k[0],dict(k[1])))
    have={f[:-3] for f in os.listdir(D+'fp')}; L=[l.split() for l in open(D+'out/list.txt')]; s36=[l for l in L if len(l)>10 and '36' in l[12:]]; I={}
    for l in s36:
        z=loose(open(D+'fp/%s.fp'%l[0],'rb').read())
        if z in H: H[l[0]]=H[z]
        if l[0] in H: I[l[0]]=H[l[0]]
        print(l[0],l[2],'inst',l[7],'draws',l[9],'shaded',H.get(l[0],('-',))[0],H.get(l[0],(0,{}))[1] and [H[l[0]][1][i][:4] for i in H[l[0]][1] if ROLE[H[l[0]][0]][i] in 'kl'])
    pickle.dump(I,open(D+'x/ident.pkl','wb')); print(len(I),'of',len(s36))
