import re, bisect, sys
def load(P):
    T={}
    for l in open('@BO3@/build/spe/'+P+'.txt',encoding='utf8',errors='replace'):
        m=re.match(r'\s*([0-9a-f]+):\t((?:[0-9a-f]{2} ){4})\t(.*)$',l)
        if m: T[int(m[1],16)]=m[3].strip()
    C={}
    for a,t in T.items():
        m=re.match(r'(brsl|brasl|br|brz|brnz|brhz|brhnz)\s+(.*)$',t)
        if m:
            x=re.search(r'# ([0-9a-f]+)$',t)
            if x: C.setdefault(int(x[1],16),[]).append((a,m[1]))
    F=sorted(t for t in C if any(k=='brsl' for a,k in C[t]))
    return T,C,F
if __name__=='__main__':
    T,C,F=load(sys.argv[1]); fn=lambda a: F[bisect.bisect_right(F,a)-1]
    for x in sys.argv[2:]:
        t=int(x,16); print('%x: '%t, ', '.join('%x in %x %s'%(c,fn(c),k) for c,k in C.get(t,[])))
