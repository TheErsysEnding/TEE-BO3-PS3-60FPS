import sys,struct,mmap
class Elf:
    def __init__(s,f):
        s.f=open(f,'rb'); s.d=mmap.mmap(s.f.fileno(),0,access=mmap.ACCESS_READ); d=s.d; ph=struct.unpack_from('>Q',d,32)[0]; n=struct.unpack_from('>H',d,56)[0]; s.S=[]
        for i in range(n):
            t,fl,off,va,pa,fs,ms,al=struct.unpack_from('>IIQQQQQQ',d,ph+56*i)
            if t==1 and fs: s.S.append((va,fs,off))
    def w(s,a,n=1):
        for va,fs,off in s.S:
            if va<=a<va+fs: return struct.unpack_from('>%dI'%n,s.d,off+a-va)
A=Elf(sys.argv[1]); B=Elf(sys.argv[2])
for r in sys.argv[3:]:
    a,b=[int(x,16) for x in r.split('-')]; L=[]
    for x in range(a,b,4):
        p,q=A.w(x),B.w(x)
        if p!=q: L.append('%x %08x->%08x'%(x,p[0] if p else 0,q[0] if q else 0))
    print(r,len(L),'words differ',L[:24])
