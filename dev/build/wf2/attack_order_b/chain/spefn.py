"""spefn.py prog [addr]: map of the functions of an SPE program (targets of brsl) and who calls them; with addr: only the function that contains addr"""
import sys, re, collections
import os
P='@BO3@/build/wf2/mem/%s.txt'
Q='@BO3@/build/spe/%s.txt'
def rd(n):
    L=[]
    for l in open(P%n if os.path.exists(P%n) else Q%n):
        p=l.rstrip('\n').split('\t')
        if len(p)>=3 and p[0].strip().endswith(':'):
            try: L.append((int(p[0].strip()[:-1],16),int(p[1].replace(' ',''),16),p[2].strip(),re.sub(r'\s*#.*','',p[3]) if len(p)>3 else ''))
            except ValueError: pass
    return L
def fns(L):
    T=collections.defaultdict(list)
    for a,w,o,g in L:
        if o in('brsl','brasl'): T[int(g.split(',')[-1],16)].append(a)
    return T
if __name__=='__main__':
    L=rd(sys.argv[1]); T=fns(L); S=sorted(T); own=lambda a: max([s for s in S if s<=a] or [0])
    if len(sys.argv)>2:
        x=int(sys.argv[2],16); f=own(x); e=min([s for s in S if s>f] or [0]); print('function %x..%x called from'%(f,e),['%x (in %x)'%(c,own(c)) for c in T[f]])
        print(' calls',['%x@%x'%(t,c) for t in S for c in T[t] if f<=c<e])
    else:
        for i,s in enumerate(S): e=S[i+1] if i+1<len(S) else 0; print('%x size %d calls %d from %s'%(s,(e-s)//4 if e else -1,len(T[s]),' '.join('%x'%own(c) for c in T[s][:12])))
