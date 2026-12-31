"""t_new.py: the game's own function that makes the buffer of the drops (3e4e88), original against the final form of the patch (3 changed words): same places, same index list, copy right, registers kept"""
import sys, json; sys.argv=['x','0']; sys.path[:0]=['@BO3@/build/wf2/fx/pc/cl']
from t_cloud import *
J=json.load(open('@BO3@/build/wf2/fx/pc/cl/part/part.json'))['parts']['cloud']['places']
def go(new,seed=7):
    m=ppcrun.Machine(ppcrun.BASE,snap='@BO3@/logs/snap/fire'); m.write(AT,code); m.map(0x42000000,0x20000); a=[]; rs=[seed]
    if new:
        for x,o,n in J:
            x=int(x,16); assert m.r32(x)==int(o,16); w=int(n,16) if len(n)==8 else 0x48000000|(sym[n.split()[1]]-x)&0x3fffffc|(n[:3]=='bl '); m.w32(x,w)
    def rnd(m): rs[0]=(rs[0]*1103515245+12345)&0x7fffffff; return rs[0]>>1
    def alloc(m): a.append([m.regs.r[i]&0xffffffff for i in range(3,9)]); return 0x36000080
    m.map(0x36000000,0x20000) if not m.mapped(0x36000080,0x8000) else None; m.map(0x36010000,0x10000) if not m.mapped(0x36010000,0x8000) else None
    m.hook(0x94a814,py=rnd,log=False); m.hook(0x5895f0,py=alloc); m.hook(0x58991c,ret=0); m.hook(0x3e4b7c,ret=0x36010000); m.write(0x36000000,b'\xee'*0x6000); r=m.call(0x3e4e88); assert r.stop=='ret' and not r.abi,(r.stop,r.abi); return m,a,r
m0,a0,r0=go(0); m1,a1,r1=go(1); print('memory asked for',a0,a1,'instructions',r0.n,'->',r1.n)
assert m0.read(0x36000080,12304)==m1.read(0x36000080,12304) and m0.read(0x36010000,24576)==m1.read(0x36010000,24576) and m0.r32(0x19678ec)==m1.r32(0x19678ec); p=np.frombuffer(m1.read(0x36000090,6144),'>i2').reshape(-1,3); c=np.frombuffer(m1.read(0x36000080+12304,6144),'>i2').reshape(-1,3)
assert (c[PERM]==p[LF]).all() and m1.read(0x36000080+12304+6144,64)==b'\xee'*64 and a1[0][0]>=12304+6144; print('buffer and index list the same, copy right, nothing written behind it; work',[hex(m1.r32(WK+4*i)) for i in range(4)]); assert m1.r32(WK+4)==m1.r32(0x19678ec)+16
