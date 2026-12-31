"""spulive.py: registers of the job code: reads and writes of every instruction, live registers inside one function (calls use $3..$10, change $0 and $2..$79)"""
import re
def load(path):
    L={}
    for l in open(path,encoding='latin1'):
        m=re.match(r'\s*([0-9a-f]+):\t([0-9a-f ]+)\t(\S+)\s*(.*)',l)
        if m: L[int(m[1],16)]=(m[3],m[4].split('#')[0].strip())
    return L
ALSO=set('iohl addx sfx cgx bgx mpyhha mpyhhau dfma dfms dfnma dfnms'.split()); COND=set('brz brnz brhz brhnz'.split()); BI=set('biz binz bihz bihnz'.split())
def rw(o,x):
    r=[int(k) for k in re.findall(r'\$(\d+)',x)]
    if o in('nop','lnop','hbrr','hbrp','hbra','stop','stopd','sync','dsync','syncc'): return set(),set()
    if o.startswith('stq') or o in COND or o in BI or o in('wrch','bi','heq','heqi','hgt','hgti','hlgt','hlgti','hbr','iret'):
        return {k for k in r if not (o=='wrch' and '$ch' in x and False)},set()
    if o in('br','bra'): return set(),set()
    if o in('brsl','brasl','bisl'): return set(range(3,11))|{1}|set(r[1:]),{0}|set(range(2,80))
    if o in('rdch','rchcnt'): return set(),set(r[:1])
    return set(r[1:])|(set(r[:1]) if o in ALSO else set()),set(r[:1])
def succ(L,a):
    o,x=L[a]
    if o in('br','bra'): return [int(re.search(r'0x([0-9a-f]+)',x)[1],16)]
    if o in COND: return [a+4,int(re.search(r'0x([0-9a-f]+)',x)[1],16)]
    if o in('bi','iret'): return []
    if o in BI: return [a+4]
    return [a+4]
def live(L,a,b):
    """live-in sets of all instructions of the function a..b"""
    I={p:set() for p in L if a<=p<b}; P=sorted(I,reverse=True); ch=True
    while ch:
        ch=False
        for p in P:
            o,x=L[p]; r,w=rw(o,x); out=set()
            if o in('bi','iret'): out={1,3}|set(range(80,128))
            for q in succ(L,p):
                if q in I: out|=I[q]
                elif o not in('bi',): out|={1}|set(range(3,11))|set(range(80,128))
            n=(out-w)|r
            if n!=I[p]: I[p]=n; ch=True
    return I
if __name__=='__main__':
    L=load('@BO3@/build/wf2/fx/spj/fx_draw.txt'); I=live(L,0x62d0,0x772c)
    for p in (0x7070,0x7090,0x70a4,0x70ac,0x70b0,0x70e0,0x70e4,0x7100): print('%x'%p,'live $2..$79:',sorted(k for k in I[p] if 1<k<80))
    used={p:[k for k in (51,52,57,59,60) if k in rw(*L[p])[0]|rw(*L[p])[1]] for p in range(0x7070,0x7104,4)}; print({'%x'%p:v for p,v in used.items() if v})
    J=live(L,0x8848,0x8ab0)
    for p in (0x8924,0x8928,0x89cc,0x89d0,0x89d8,0x8a10,0x8a14): print('%x'%p,'live:',sorted(k for k in J[p] if k<91))
    # what do the functions called between 70ac and 70e0 write
    w=set()
    for p in range(0xb4b8,0xb54c,4): w|=rw(*L[p])[1]
    print('b4b8 writes',sorted(w),[L[p] for p in range(0xb4b8,0xb54c,4) if L[p][0] in('brsl','br','bisl')])
