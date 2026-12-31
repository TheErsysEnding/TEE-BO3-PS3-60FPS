"""tree.py snap job [depth] [min_us] [root]: call tree out of prof.py (times of a site are over all its callers); tree.py snap job flat"""
import sys, bisect
D='@BO3@/build/wf1/spe_fx/sim/out/'; sn, job = sys.argv[1:3]; F={}; S={}
for l in open(D+'fn_%s_%s.txt'%(sn,job)):
    q=l.split()
    if q[0]=='F': F[int(q[1],16)]=[int(x) for x in q[2:]]
    else: S[int(q[1],16)]=[int(q[2],16)]+[int(x) for x in q[3:]]
E=sorted(F); own=lambda a: E[bisect.bisect_right(E,a)-1]; K={}
for s,q in S.items(): K.setdefault(own(s),[]).append((s,q))
us=lambda c: c/3200.
def tree(f,d,mn,ind=0,seen=()):
    for s,(to,n,inc,w) in sorted(K.get(f,[]),key=lambda q:-q[1][2]):
        if us(inc)<mn: continue
        print('%s%x -> %x  x%d  %.0f us (wait %.0f)  self of fn %.0f'%('  '*ind,s,to,n,us(inc),us(w),us(F.get(to,[0,0,0,0])[2])))
        if ind+1<d and to not in seen: tree(to,d,mn,ind+1,seen+(to,))
if 'flat' in sys.argv:
    print('%8s %7s %9s %9s %9s %9s   all: self %.0f, lost by branches %.0f us'%('fn','calls','incl us','self us','wait us','branches',us(sum(q[2] for q in F.values())),us(sum(q[4] for q in F.values() if len(q)>4))))
    for f,q in sorted(F.items(),key=lambda x:-x[1][2])[:60]: print('%8x %7d %9.0f %9.0f %9.0f %9.1f'%(f,q[0],us(q[1]),us(q[2]),us(q[3]),us(q[4]) if len(q)>4 else 0))
else:
    d=int(sys.argv[3]) if len(sys.argv)>3 else 5; mn=float(sys.argv[4]) if len(sys.argv)>4 else 60; r=int(sys.argv[5],16) if len(sys.argv)>5 else 0x4000
    print('root %x'%r, F.get(r)); tree(r,d,mn)
