"""ident3.py 2 3: names every finished effect program of the complete pictures: template + numbers -> x/idN.pkl {hash: (template, {entry: 4 floats}, exact bytes?)}
The exposure is read from the program itself, everything else comes from the materials"""
from fxlib import *; import fxmat0, fpdis, re
from ident2 import SAMPLE, ROLE, loose, T
def run(k):
    A84=SAMPLE['84eaf22a']; tint=A84[5]; near=A84[7]; J=json.load(open(D+'out/s%d.json'%k)); C=J['cols']; DR=[dict(zip(C,d)) for d in J['draws']]; DR=[d for d in DR if d['step']==36 and not d['skipped']]
    H=collections.Counter(d['fp'] for d in DR); EX=set(); P={}
    for h in H:
        b=open(D+'fp%d/%s.fp'%(k,h),'rb').read(); L,K,R=fpdis.dec(b,3000); P[h]=b
        for l in L[-4:]:
            m=re.search(r'MUL\.X H0\.xyz, H0, \{([^}]*)\}\.x',l)
            if m: q=int(l[:3],16); EX.add(struct.unpack('>f',struct.pack('>I',sw(struct.unpack_from('>I',b,16*q+16)[0])))[0])
    print('picture',k,'exposures',EX); rows=fxmat0.rows(); I={}
    for ex in EX:
        e=(ex,0.,float(np.float32(1)/np.float32(ex)),float(np.float32(1)/np.float32(ex))) if ex else A84[1]; Jb=[]; KEY=[]; seen=set()
        for m,name,Pn,c in rows:
            kk=c.get('5b979c26',('',(0,0,0,0)))[1]; l=c.get('4bfb8031',('',(0,1,0,1)))[1]; f=c.get('e5273d62',('',(0,0,0,0)))[1]
            for n in Pn:
                if n not in ROLE: continue
                v={'d':(0,0,0,0),'e':e,'k':kk,'l':l,'s':(1,0,0,0),'t':tint,'f':f,'n':near}; r={i:v[q] for i,q in enumerate(ROLE[n])}; key=(n,tuple(sorted(r.items())))
                if key in seen: continue
                seen.add(key); Jb.append((fill(T[n].prog,T[n].con,r),T[n].regs)); KEY.append(key)
        O=[]
        for i in range(0,len(Jb),40): o,t=shorten(Jb[i:i+40]); O+=o
        W={}
        for (p,r),(q,g),ky in zip(Jb,O,KEY): W[loose(q)]=(ky[0],dict(ky[1])); W.setdefault(loose(p),(ky[0],dict(ky[1])))
        for h in H:
            if h not in I and loose(P[h]) in W: I[h]=W[loose(P[h])]
    pickle.dump(I,open(D+'x/id%d.pkl'%k,'wb')); sh=collections.Counter()
    for d in DR: sh[d['fp']]+=4*d['shadedq']
    for h,n in sorted(H.items(),key=lambda t:-sh[t[0]]): print(h,'draws',n,'shaded',sh[h],I[h][0] if h in I else '-',[tuple(round(x,3) for x in I[h][1][i]) for i,q in enumerate(ROLE[I[h][0]]) if q in 'klf'] if h in I else '')
    return I
if __name__=='__main__':
    for a in sys.argv[1:]: run(int(a))
