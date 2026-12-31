"""Shared global data of two parts of the main thread, only functions that really ran (seen in profiles):  race.py fnA fnB[,fnB2..] [profiles,...]"""
import sys,json,collections,os; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']; os.environ.setdefault('BUILD','bo3zm16l')
import prof,globals as G
F=G.load(); a=[int(x,16) for x in A[0].split(',')]; b=[int(x,16) for x in A[1].split(',')]; N=(A[2] if len(A)>2 else 'mg0,mgc0,mgc,mgb,mg1').split(','); SA,SB=set(),set()
for n in N:
    J=json.load(open(prof.D+n+'.prj')); nt=len(J['threads']); per=J.get('words',14); th=J['threads'].index('main'); R=prof.load(n,nt,per)[:,4+per*th:4+per*th+per]
    for row in R:
        r=row.copy(); r[0]&=0x7fffffff; c=[x for x in prof.chain(r) if x in F]
        for S,X in((SA,a),(SB,b)):
            i=[k for k,x in enumerate(c) if x in X]
            if i: S.update(c[:i[-1]+1])
# plus one level of small direct calls that were too short to be seen: not followed, only named
print('A %d Funktionen, B %d, gemeinsam: %s'%(len(SA),len(SB),' '.join('%x'%x for x in sorted(SA&SB))))
def use(C,k):
    d=collections.defaultdict(list)
    for f in C:
        for v in F[f][k]: d[v].append(f)
    return d
wa,ra,wb,rb=use(SA,'w'),use(SA,'r'),use(SB,'w'),use(SB,'r')
for t,x,y in(('A schreibt, B liest',wa,rb),('A liest, B schreibt',ra,wb),('beide schreiben',wa,wb)):
    z=sorted(set(x)&set(y)); print('== %s: %d'%(t,len(z))); print('\n'.join('  %x  A: %s | B: %s'%(v,' '.join('%x'%f for f in x[v][:4]),' '.join('%x'%f for f in y[v][:5])) for v in z[:40]))
print('A schreibt insgesamt:',' '.join('%x'%v for v in sorted(wa))[:1500])
s=collections.Counter(c for f in SA for c in F[f]['c'] if c not in SA); print('von A gerufen, nie gesehen: %d  '%len(s)+' '.join('%x'%c for c in sorted(s))[:900])
