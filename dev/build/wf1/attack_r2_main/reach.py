"""reach.py root: which of the interesting functions can be reached (direct calls)"""
import sys; sys.argv,A=['x'],sys.argv[1:]; from tree import *
def ori(lo,his):
    o=[]
    for i,w in enumerate(W):
        if w>>26==24 and w&0xffff==lo:
            if any(W[k]>>26==15 and W[k]>>16&31==0 and W[k]&0xffff in his for k in range(max(0,i-24),i)): o.append(B+i*4)
    return o
def fstart(a):
    i=(a-B)//4
    while W[i]>>16!=0xf821 and not (W[i-1]==0x4e800020): i-=1
    return B+i*4
T={'NFIG':0x1bcfa14,'NMOD':0x1bf461c,'lights':0x1bccd8c,'nbrush':0x1c0d220,'glass':0x1c18e24,'marks?':0x2552200}
S0=0x1b8fb80; F={}
for n,a in T.items():
    d=a-S0; L=ori(d&0xffff,{d>>16}) if d<0x200000 else []
    F[n]=sorted({fstart(x) for x in L}); print(n,'%x'%a,'offset %x'%d,'functions',' '.join('%x'%x for x in F[n]))
R=set(); Q=[int(A[0],16)]; par={}
while Q:
    f=Q.pop()
    if f in R or not 0x10000<=f<0xa39000: continue
    R.add(f)
    for a,t in calls(f)[1]:
        if t>0 and t not in R: par.setdefault(t,(f,a)); Q.append(t)
print('reachable',len(R))
for n in F:
    for x in F[n]:
        if x in R:
            c=[x]; 
            while c[-1] in par and len(c)<14: c.append(par[c[-1]][0])
            print('  reaches',n,' < '.join('%x'%y for y in c))
for n,x in (('3eace8',0x3eace8),('418f44',fstart(0x418f44)),('3eb020',0x3eb020),('422b60',0x422b60)):
    if x in R:
        c=[x]
        while c[-1] in par and len(c)<14: c.append(par[c[-1]][0])
        print('  reaches',n,' < '.join('%x'%y for y in c))
