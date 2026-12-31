"""Which global data do functions use?  globals.py build  |  globals.py race fnA fnB[,fnB2..] [min addr]: data written below fnA and used below fnB (or the other way round), through all direct calls
Only addresses which the code forms from constants; memory behind pointers is not seen."""
import sys,struct,pickle,collections
P='@BO3@/build/globals.pkl'; LD={32:4,33:4,34:1,35:1,40:2,41:2,42:2,48:4,49:4,50:8,58:8}; ST={36:4,37:4,38:1,39:1,44:2,45:2,52:4,53:4,54:8,62:8}; LX={23:4,87:1,279:2,343:2,21:8,535:4,599:8,103:16,341:4,20:4,84:8}; SX={151:4,215:1,407:2,149:8,663:4,727:8,231:16,150:4,214:8,983:4}
def build():
    D=open('@BO3@/input/EBOOT.elf','rb').read(); n=0xdb36cc//4; W=struct.unpack('>%dI'%n,D[:4*n]); sx=lambda v:((v&0xffff)^0x8000)-0x8000; F={}; K={}; cur=None; VOL=(0,)+tuple(range(3,13))
    for i,w in enumerate(W):
        a=0x10000+4*i; op=w>>26; rd=w>>21&31; ra=w>>16&31; rb=w>>11&31; x=w>>1&0x3ff
        if w>>16==0xf821 or w&0xffff0003==0xf8210001: K={}; cur=F.setdefault(a,dict(r=set(),w=set(),a=set(),c=set()))
        if cur is None: continue
        g=K.get
        if op==15: v=((w&0xffff)<<16)+(g(ra) if ra else 0) if (ra==0 or g(ra) is not None) else None; K[rd]=v; continue
        if op in(12,13,14):
            v=sx(w)+(g(ra) if (ra or op!=14) else 0) if (g(ra) is not None or (op==14 and ra==0)) else None; K[rd]=v
            if v is not None and 0xdd0000<=v<0x3000000: cur['a'].add(v)
            continue
        if op==24: v=(g(rd)|(w&0xffff)) if g(rd) is not None else None; K[ra]=v; (v is not None and 0xdd0000<=v<0x3000000) and cur['a'].add(v); continue
        if op==31 and x in(266,10): v=(g(ra)+g(rb)) if g(ra) is not None and g(rb) is not None else None; K[rd]=v; continue
        if op==31 and x==444 and rd==rb: K[ra]=g(rd); continue
        if op in LD or op in ST:
            if ra and g(ra) is not None:
                ea=(g(ra)+(sx(w) if op not in(58,62) else sx(w&~3)))&0xffffffff
                if 0xdd0000<=ea<0x3000000: cur['r' if op in LD else 'w'].add(ea)
            if op in LD and op<48 or op==58: K[rd]=None
            continue
        if op==31 and (x in LX or x in SX):
            b=[v for v in (g(ra) if ra else None,g(rb)) if v is not None and 0xdd0000<=v<0x3000000]
            for v in b: cur['r' if x in LX else 'w'].add(v)              # table with a running index
            if x in LX and x not in(535,599,103): K[rd]=None
            continue
        if op==18:
            t=(a+((w&0x3fffffc)^0x2000000)-0x2000000)&0xffffffff
            if w&1: cur['c'].add(t); [K.__setitem__(r,None) for r in VOL]
            continue
        if op in(16,19):
            if w&1: [K.__setitem__(r,None) for r in VOL]
            continue
        if op in(20,21,23,30,28,29,25,26,27): K[ra]=None; continue
        if op==31: K[rd if x not in(28,60,124,284,316,412,444,476,24,27,536,539,792,794,824,826,413,26,58,922,954,986) else ra]=None
    pickle.dump(F,open(P,'wb')); print(len(F),'Funktionen')
def load(): return pickle.load(open(P,'rb'))
def closure(F,roots,stop=()):
    S=[]; seen=set(stop); q=list(roots)
    while q:
        a=q.pop()
        if a in seen: continue
        seen.add(a)
        if a in F: S.append(a); q+=F[a]['c']
    return S
if __name__=='__main__':
    if sys.argv[1]=='build': build(); sys.exit()
    F=load(); A=[int(x,16) for x in sys.argv[2].split(',')]; B=[int(x,16) for x in sys.argv[3].split(',')]; CA,CB=closure(F,A),closure(F,B); print('A: %d Funktionen, B: %d Funktionen, gemeinsam %d'%(len(CA),len(CB),len(set(CA)&set(CB))))
    def use(C,k):
        d=collections.defaultdict(list)
        for f in C:
            for v in F[f][k]: d[v].append(f)
        return d
    wa,ra,wb,rb=use(CA,'w'),use(CA,'r'),use(CB,'w'),use(CB,'r')
    for t,x,y in(('A schreibt, B liest',wa,rb),('A liest, B schreibt',ra,wb),('beide schreiben',wa,wb)):
        z=sorted(set(x)&set(y)); print('== %s: %d'%(t,len(z)))
        for v in z[:60]: print('  %x  A: %s | B: %s'%(v,' '.join('%x'%f for f in x[v][:4]),' '.join('%x'%f for f in y[v][:5])))
