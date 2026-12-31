"""ikpath.py snap: which way do the calls of 68c7cc take (branch history), result, side effects"""
import sys; sys.path.insert(0,'@BO3@/build/wf1/r2_server'); import sv, collections, struct; from shot import *
snap=sys.argv[1]; m,cl=setup(snap); g=m.r32(0x17bb2e8+468); lt=m.r32(0x1744a00+2412); m.w32(g+4,lt-30); T=lt-30; P=collections.Counter(); cur=[]
marks={0x68cbf8:'zero',0x68c814:'num ok',0x68c82c:'not 128',0x68c83c:'init',0x68c854:'68c44c yes',0x68c930:'68c44c no -> flags',0x68c874:'instance',0x68c888:'time ok',0x68c89c:'flag8 -> ret flag16',0x68c8ac:'time old',0x68c974:'work',0x68c9c0:'dvar on',0x68cbf0:'ONE',0x689d5c:'689c90 new',0x689d04:'689ad4',0x689d54:'689c90 found'}
def h(a):
    def f(m): cur.append(marks[a]); return 'original'
    return f
def ent(m): 
    o=m.regs.r[3]&0xffffffff; cur.clear(); cur.append(m.name(m.chain(m.regs)[1])); return 'original'
def ex(m): P[' > '.join(cur)+' = %d'%(m.regs.r[3]&0xffffffff)]+=1; return 'original'
m.hook(0x68c7cc,py=ent,log=False); m.hook(0x68cbfc,py=ex,log=False)
for a in marks: m.hook(a,py=h(a),log=False)
for fr in range(2):
    P.clear(); r=m.call(0x328340,lt+50*(fr+1),limit=10**8,check=False); print('server frame',r.n,m.where(r)[:40]); 
    for a,b in P.most_common(30): print('   %4d %s'%(b,a))
    P.clear(); T+=25; m.w32(cl+19548,T); r=m.call(0x2aa9f8,0,limit=10**8,check=False); print('cmd',r.n,m.where(r)[:40])
    for a,b in P.most_common(30): print('   %4d %s'%(b,a))
