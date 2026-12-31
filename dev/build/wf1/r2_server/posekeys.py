"""posekeys.py: all lookups of the bone table in whole pictures (main) and server frames + shots, both snapshots -> keys.json"""
import sys; sys.path.insert(0,'@BO3@/build/wf1/r2_server'); import sv, collections, struct, json; from shot import *
A={n:a for a,n in sv.SYM.items() if n.startswith('pose:')}; OUT={}
def attach(m,L):
    def look(m):
        o=m.regs.r[3]&0xffffffff; mask=m.regs.r[4]&0xffffffff; n=m.read(o+154,1)[0]; bones=struct.unpack('>H',m.read(o+152,2))[0]; mm=m.r32(o+8); mods=[m.r32(mm+4*i) for i in range(min(n,40))]; at=[struct.unpack('>H',m.read(mm+4*n+2*i,2))[0] for i in range(min(n,40))]
        L.append([o,mask,n,bones,mods,at,[m.r32(o+12+4*i) for i in range(3)],m.r32(o+132),struct.unpack('>H',m.read(o+128,2))[0],'hit',0,m.name(m.chain(m.regs)[1])]); return 'original'
    def miss(m):
        if L: L[-1][9]='miss'
        return 'original'
    def ik(m):
        if L and m.name(m.chain(m.regs)[1])=='pose:slot': pass
        return 'original'
    m.hook(A['pose:look'],py=look,log=False); m.hook(A['pose:o_hit'],py=miss,log=False); m.hook(A['pose:o_geo'],py=miss,log=False)
for snap in ('fire','r20c'):
    L=[]; m=sv.mk(snap,who='main'); attach(m,L); r=m.call(0x1e4de4,limit=2*10**8,check=False); print(snap,'main',r.n,m.where(r)[:80],len(L),collections.Counter(x[9] for x in L)); OUT[snap+'_main']=L; m.close()
    L=[]; m,cl=setup(snap); g=m.r32(0x17bb2e8+468); lt=m.r32(0x1744a00+2412); m.w32(g+4,lt-30); T=lt-30; attach(m,L); Q=[]
    for fr in range(2):
        r=m.call(0x328340,lt+50*(fr+1),limit=10**8,check=False); print(snap,'server',r.n,m.where(r)[:60],len(L),collections.Counter(x[9] for x in L)); Q+=L; L.clear()
        for j in range(2): T+=25; m.w32(cl+19548,T); r=m.call(0x2aa9f8,0,limit=10**8,check=False); print(snap,'cmd',r.n,m.where(r)[:60],len(L),collections.Counter(x[9] for x in L)); Q+=L; L.clear()
    OUT[snap+'_server']=Q; m.close()
json.dump(OUT,open('@BO3@/build/wf1/r2_server/keys.json','w'))
for k,L in OUT.items():
    K=collections.Counter((tuple(x[4]),tuple(x[5]),tuple(x[6]),x[7],x[8],x[3]) for x in L); print(k,'lookups',len(L),'kinds',len(K),'masks',collections.Counter('%x'%x[1] for x in L),'models',collections.Counter(x[2] for x in L),'bones>96',sum(x[3]>96 for x in L),'bones>128',sum(x[3]>128 for x in L),'most bones',max((x[3] for x in L),default=0))
