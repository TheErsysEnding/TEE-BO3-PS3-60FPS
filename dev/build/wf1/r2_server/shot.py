"""shot.py snap [n]: user commands of the player on the server (2aa9f8 = ClientThink), n in a row with 22 ms between them; which traces do the shots make"""
import sys; sys.path.insert(0,'@BO3@/build/wf1/r2_server'); import sv, collections, struct
def setup(snap, **k):
    m=sv.mk(snap,**k); cl=m.r32(0x2491580+124) if False else m.r32((585<<16)+5504+124); return m, cl
def cmd(m, cl, dt=22, buttons=None):
    """next user command: same as the last one, dt ms later"""
    g=m.r32(0x17bb2e8+468); t=m.r32(g+4); m.w32(cl+19548, t+dt); m.w32(0x1744a00+2412, max(m.r32(0x1744a00+2412), t+dt-150))
    return m.call(0x2aa9f8, 0, limit=10**8, check=False)
if __name__=='__main__':
    snap=sys.argv[1]; n=int(sys.argv[2]) if len(sys.argv)>2 else 1; m,cl=setup(snap); g=m.r32(0x17bb2e8+468); print('client %x svclient %x state %d commandTime %d, cmd time %d %s level time %d'%(g,cl,m.r32(cl),m.r32(g+4),m.r32(cl+19548),[hex(x) for x in m.r32(cl+19548,16)],m.r32(0x1744a00+2412)))
    L=[]
    def h(name,na):
        def f(m):
            c=[m.name(x) for x in m.chain(m.regs)[1:12]]; L.append((name,[x&0xffffffff for x in m.regs.r[3:3+na]],c)); return 'original'
        return f
    for a,na in ((0x5f0c58,8),(0x5f0e50,6),(0x44de0,8),(0x2a72a0,8),(0x2a5910,6),(0x37c7c8,6),(0x37c860,4),(0x5eec80,3),(0x3ade60,3),(0x2a6958,4),(0x2a6420,6)): m.hook(a,py=h('%x'%a,na),log=False)
    for i in range(n):
        L.clear(); r=cmd(m,cl); print('cmd %d:'%i,r.n,m.where(r)[:200],m.r32(g+4),dict(collections.Counter(x[0] for x in L)))
        for x in L: print('  ',x[0],' '.join('%x'%y for y in x[1]),'|',' < '.join(x[2])[:170])
