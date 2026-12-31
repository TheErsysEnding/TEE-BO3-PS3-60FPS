"""where.py: cycles of the new image by trace (main way / stubs) and by cold function"""
import sys; sys.path.insert(0,'..')
from mkover import *; import contextlib, io
path=np.fromfile('../path_physr.bin',np.uint16)
with contextlib.redirect_stdout(io.StringIO()): p,done=make(dict(maxlen=450,keep=0.4,dens=45,size=0x8000),path,'../v/w')
W,head=link(p,done,0x37000+64+16*(len(done)+2)); pr=[l.split() for l in open('../prof_p1.txt')]; pr=[(int(a,16),int(h),int(c)) for a,h,c,t in pr]; tot=sum(c for _,_,c in pr); own={}
for r in done:
    for k in range(r.nwords): own[r.addr+4*k]=(r.head,'main')
    for x in r.stubaddr.values():
        if x:
            for k in range(x[3]): own[x[0]+4*k]=(r.head,'stub')
D={}
for a,h,c in pr:
    k=own.get(a) or ('cold',a if False else 0); q=D.setdefault(k,[0,0]); q[0]+=c; q[1]+=h
print('total %.1f us'%(tot/3200)); done={r.head:r for r in done}
for r in sorted(done.values(),key=lambda r:-D.get((r.head,'main'),[0,0])[0]):
    m=D.get((r.head,'main'),[0,0]); s=D.get((r.head,'stub'),[0,0]); print('%5x: %4d original instr, %3d cycles planned, entered %5d; main %6.1f us (%d instr, CPI %.2f), stubs %5.1f us, original instr covered %d -> %.2f cycles each'%(r.head,len(r.b.pcs),len(r.main),r.t.count,m[0]/3200,m[1],m[0]/max(1,m[1]),s[0]/3200,r.t.work,(m[0]+s[0])/max(1,r.t.work)))
c=D[('cold',0)]; print('cold %.1f us, %d instr'%(c[0]/3200,c[1]))
