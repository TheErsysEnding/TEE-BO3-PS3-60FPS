"""posetab.py snap: why does the table of part bits (attack_fire_pose) miss?  every call of look: object, models, slot, hit or not"""
import sys; sys.path.insert(0,'@BO3@/build/wf1/r2_server'); import sv, collections, struct; from shot import *
snap=sys.argv[1]; m,cl=setup(snap); g=m.r32(0x17bb2e8+468); lt=m.r32(0x1744a00+2412); m.w32(g+4,lt-30); T=lt-30; L=[]
A={n:a for a,n in sv.SYM.items() if n.startswith('pose:')}; print({k:'%x'%v for k,v in A.items() if not k.split(':')[1].startswith('L')})
last={}
def look(m):
    o=m.regs.r[3]&0xffffffff; mask=m.regs.r[4]&0xffffffff; n=m.read(o+154,1)[0]; bones=m.r16(o+152) if hasattr(m,'r16') else struct.unpack('>H',m.read(o+152,2))[0]
    mm=m.r32(o+8); mods=tuple(m.r32(mm+4*i) for i in range(n)); hide=tuple(m.r32(o+12+4*i) for i in range(3)); L.append([o,mask,n,bones,mods,hide,m.r32(o+128),struct.unpack('>H',m.read(o+128,2))[0],'hit']); return 'original'
def miss(k):
    def f(m):
        if L: L[-1][-1]=k
        return 'original'
    return f
m.hook(A['pose:look'],py=look,log=False); m.hook(A['pose:o_hit'],py=miss('miss'),log=False); m.hook(A['pose:o_geo'],py=miss('miss'),log=False)
def slot(q):
    M=0xffffffff; h=sum(q[5])&M
    for x in q[4]: h=(((h<<3)|(h>>29))&M)+x&M
    return ((h*0x85ebca6b)&M)>>16&63
for fr in range(2):
    L.clear(); r=m.call(0x328340,lt+50*(fr+1),limit=10**8,check=False); print('server frame',r.n,m.where(r)[:40],collections.Counter(x[-1] for x in L))
    for j in range(2):
        L.clear(); T+=25; m.w32(cl+19548,T); r=m.call(0x2aa9f8,0,limit=10**8,check=False); print('cmd',r.n,m.where(r)[:40],collections.Counter(x[-1] for x in L))
        if L:
            for q in L: print('   obj %x mask %8x models %d bones %d slot %2d %s  %s hide %s off %x'%(q[0],q[1],q[2],q[3],slot(q),q[-1],' '.join('%x'%x for x in q[4]),' '.join('%x'%x for x in q[5]),q[6]))
