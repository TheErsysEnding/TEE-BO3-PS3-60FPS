import sys; A=sys.argv[1:]; sys.argv=['x']; from tree import *; sys.path.insert(0,'@BO3@/src'); import xref
def fstart(a):
    i=(a-B)//4
    while W[i]>>16!=0xf821 and not (W[i-1]==0x4e800020): i-=1
    return B+i*4
T={'NFIG':0x1bcfa14,'NMOD':0x1bf461c,'lights':0x1bccd8c,'brushes':0x1c0d220,'glass':0x1c18e24,'dynent':0x1c23228,'dynbrush':0x1c2322c,'cg f373f4':0xf373f4}
R=set(); Q=[int(A[0],16)]; par={}
while Q:
    f=Q.pop()
    if f in R or not 0x10000<=f<0xa39000: continue
    R.add(f)
    for a,t in calls(f)[1]:
        if t>0 and t not in R: par.setdefault(t,(f,a)); Q.append(t)
for n,a in T.items():
    if n=='cg f373f4': continue
    X=xref.xref(a,4); print(n,'%x'%a,' '.join('%s@%x(%x)%s'%(k,x,fstart(x),'*' if fstart(x) in R else '') for x,k,e in X))
def path(x):
    c=[x]
    while c[-1] in par and len(c)<16: c.append(par[c[-1]][0])
    return ' < '.join('%x'%y for y in c)
for n,a in T.items():
    for x,k,e in xref.xref(a,4):
        if n!='cg f373f4' and fstart(x) in R: print(n,k,path(fstart(x)))
for x in (0x3eace8,0x3eb020,0x422b60,0x40adb0,0x40ad5c): print('%x'%x,x in R,path(x) if x in R else '')
