"""materials of the effects as a list: (address, name, programs, constants)"""
from fxlib import *
def rows():
    S=snap(); u=S.u32; PO={x['pool']:x for x in assets(S)}; O=[]
    for m in range(0x137da40,0x13a5a40,0x28):
        w=[int(x) for x in S.words(m,10)]
        if not (0x30000000<=w[0]<0x3a000000 and 0x13bc0a0<=w[6]<0x13d1860): continue
        ts=w[6]; ent=S.rd(w[4],40); P=set()
        for ty in range(37):
            t=u(ts+12+4*ty)
            if not t or ent[ty]==255: continue
            for p in range(min(u(t+4)&0xffff,4)):
                f=u(t+8+36*p+8)
                if f in PO and 'effect_simple' in PO[f]['name']: P.add(PO[f]['name'].split('#')[1])
        if not P: continue
        C={}; nc=w[5]>>4&63
        for k in range(nc if w[8] else 0): d=S.rd(w[8]+32*k,32); C[d[:4].hex()]=(d[4:16].split(b'\0')[0].decode('latin1'),struct.unpack('>4f',d[16:]))
        O.append((m,S.cs(w[0],80),P,C))
    return O
