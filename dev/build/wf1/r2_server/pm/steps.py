"""steps.py: the words of the small changes in the kernel of the job queue -> dict name: [(va, old, new)], and the console commands"""
from mkpm import *
def make():
    b,s=asm('idle.S',0x2710); assert len(b)==112 and s['k1']==0x2710; assert all(old(a)==0 for a in range(0x2710,0x2780,4)); W=struct.unpack('>28I',b); code=[(ls2va(0x2710+4*i),0,w) for i,w in enumerate(W)]
    P=lambda a,w:(ls2va(a),old(a),w)
    return code,dict(pmread=[P(0x24dc,0x32000600)],k1=[P(0x189c,br(0x189c,s['k1']))],k2=[P(0x1870,br(0x1870,s['p1'])),P(0x1970,0x23800000|((s['ctr']-0x1970)//4&0xffff)<<7|78),P(0x1bc0,br(0x1bc0,s['q1']))]),s,b
if __name__=='__main__':
    code,P,s,b=make(); print(dis(b,0x2710)[-1900:]); print('code b0be10 '+' '.join('%08x'%w for a,o,w in code if w or 1))
    for n in P: print(n,' '.join('code %x %08x (old %08x)'%(a,w,o) for a,o,w in P[n]))
    print(dis(struct.pack('>I',P['k2'][1][2]),0x1970)[-60:])
