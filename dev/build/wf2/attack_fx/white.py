"""white.py: the mask pictures of all effect materials in three snapshots: which are $white_reveal, the chip words of the picture, all its levels in the chip memory of the recordings; shared constant blocks"""
import sys; sys.dont_write_bytecode=True
from lib import *; import snapmem
PT=0x14f2780
def pool(S,t,sz):
    a,n=S.u32(PT+24*t),S.u32(PT+24*t+8); q=S.u32(PT+24*t+20); fr=set()
    while a<=q<a+sz*n and q not in fr: fr.add(q); q=S.u32(q)
    return a,n,fr
for sn in ('r20c','fire','r20'):
    S=snapmem.Snap(sn); a,n,fr=pool(S,6,0x28); C=collections.Counter(); W={}; con=collections.Counter(); tx=collections.Counter(); samp=collections.Counter()
    for i in range(n):
        x=a+0x28*i
        if x in fr: continue
        b=struct.unpack('>10I',S.rd(x,0x28)); c=b[8]; k=b[5]>>4&63
        if not c or not k: continue
        q=S.rd(c,32*k)
        if not any(q[32*j:32*j+4]==bytes.fromhex('5daffd11') for j in range(k)): continue
        con[c]+=1; tx[b[7]]+=1; nt=(b[8]-b[7])//24; t=S.rd(b[7],24*nt); m=0
        for j in range(nt):
            if t[24*j:24*j+4]==bytes.fromhex('34614347'):
                m+=1; p=int.from_bytes(t[24*j+12:24*j+16],'big'); nm=S.rd(S.u32(p),64).split(b'\0')[0].decode('latin1'); C[nm]+=1; W[nm]=p; samp[(nm=='$white_reveal',t[24*j+4:24*j+12].hex(),t[24*j+16:24*j+24].hex())]+=1
        if m!=1: print(sn,'material',hex(x),'has',m,'mask pictures')
    print(sn,'effect materials',sum(con.values()),'constant blocks used more than once',[hex(k) for k,v in con.items() if v>1],'texture blocks more than once',sum(v>1 for v in tx.values())); print('   mask pictures',C.most_common(4),'... names with white:',[(k,v) for k,v in C.items() if 'white' in k])
    print('   other words of the texture entry (white?, words):',samp.most_common(6)); p=W['$white_reveal']; print('   picture asset %x:'%p,S.rd(p,0x60).hex(' ',4)); w=struct.unpack('>24I',S.rd(p,0x60))
    for h in range(24): pass
