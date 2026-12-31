"""heads.py: the 16 byte head of the eight templates of the game beside what our own programs use (inputs, registers, constants)"""
from sizes import *; import dz4gen as G
G.KIND[0]='flr'; sw2=lambda w:((w>>16)|(w<<16))&0xffffffff
NA=['WPOS','COL0','COL1','FOG','TEX0','TEX1','TEX2','TEX3','TEX4','TEX5','TEX6','TEX7','TEX8','TEX9','SSA']
def inputs(p):
    """attributes a program reads: number of the attribute (bits 13..16 of word 0) when a source has type 1; steps over inline numbers"""
    U=set(); i=0
    while i<len(p):
        w=[sw2(x) for x in struct.unpack_from('>4I',p,i)]; i+=16; ty=[x&3 for x in w[1:4]]
        if w[2]>>31&1: ty=[w[1]&3]                                  # jumps: only the condition
        if 1 in ty: U.add(NA[w[0]>>13&15])
        if 2 in ty: i+=16
    return U
S=snap(); L={x['name'].split('#')[1]:x for x in assets(S) if x['name'].startswith('effect_simple.hlsl#')}
if __name__=='__main__':
    for k in ROLE:
        x=[L[y] for y in L if y.startswith(k)][0]; load(S,x); h=S.rd(x['data'],16); t=P[k][1]; f=struct.unpack('>4B5H2B',h)
        p,c=G.assemble(k); q=S.rd(P[k][2],P[k][0])
        print(k,h.hex(' ',2),'| switches %02x regs %d entries %d mask %04x units %d tc %04x 2D %04x cent %04x rows %d %02x'%(f[1],f[2],f[3],f[4],f[5],f[6],f[7],f[8],f[9],f[10]),'| game reads',sorted(inputs(t.prog)),'| ours',sorted(inputs(p)))
