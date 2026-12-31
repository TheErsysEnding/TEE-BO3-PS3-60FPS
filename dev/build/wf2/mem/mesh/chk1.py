import sys; from job import *; from list19 import draws
for rec in ('frame3','frame2'):
    m=Mem(rec); H=heads(m,POOL[rec],USED[rec]); bad=n=0; base=None; big=collections.Counter(); C=collections.Counter()
    for d in draws(m,H[19]):
        r=d['r']; g=lambda x:r[x>>2]
        if g(0x1740)!=0x12842: C['other']+=1; continue
        ia=0xc0000000+g(0x181c); t=sum(c for _,c in d['rng']); ix=struct.unpack('>%dH'%t,m.b(ia+2*d['rng'][0][0],2*t)); v0=ix[0]; k0=[ix[i]//4 for i in range(0,t,6)]
        ok=all(ix[6*i:6*i+6]==tuple(4*k0[i]+q for q in (0,1,2,2,3,0)) for i in range(t//6)); seq=all(k0[i]==k0[0]+i for i in range(len(k0))); base=base or (g(0x181c)-12*k0[0]); same=g(0x181c)-12*k0[0]==base; C[(ok,seq,same,hex(g(0x1820)),hex(g(0x340)),hex(g(0x33c)),hex(g(0x344)),hex(g(0xa74)),hex(g(0x1a00+32)),hex(g(0x1a00+64)))]+=1; n+=t//6
        o=[g(0x1680+4*a)-g(0x1680) for a in (3,8,9)]; C[tuple(o)]+=1; C['1ff4 %x 8e4 %x'%(g(0x1ff4),g(0x8e4))]+=1
        if d['c'][256] or any(d['c'][256+i] for i in range(16)): C['constants 256.. used']+=1
    print(rec,n,'sprites',hex(base),dict(C))
