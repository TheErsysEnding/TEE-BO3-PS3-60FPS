"""fx2bet.py: the corrected effect templates for fpx.py ('make @BO3@/build/wf2/attack_fx/fx2bet.py@effect_simple').  better(t) knows the 8 templates of effect_simple.hlsl by the check sum of their program and gives the own program of fx2gen.py for it"""
import sys, os, json; D='@BO3@/build/wf2/attack_fx/'; sys.path[:0]=[D,'@BO3@/build/wf2/fx']; import fx2gen
def fnv(b):
    h=0xcbf29ce484222325
    for x in b: h=(h^x)*0x100000001b3&0xffffffffffffffff
    return h
def regs(p):
    """number of full registers a program writes (highest + 1)"""
    from asm import swp; import struct; m=1; o=0
    while o<len(p):
        w=[swp(x) for x in struct.unpack_from('>4I',p,o)]; o+=16
        if not w[0]>>30&1: d=w[0]>>1&63; m=max(m,d>>1 if w[0]>>7&1 else d)
        if any(x&3==2 for x in w[1:]): o+=16
        if w[0]&1: break
    return m+1
def better(t):
    H=json.load(open(D+'x/thash.json')); n=H.get('%016x'%fnv(t.prog))
    if n is None: return None
    p,c=fx2gen.assemble(n); u=len(p)//16; return p,[(k,0,c.get(k,[u])) for k,_,_ in t.con],regs(p)
if __name__=='__main__':
    from lib import *
    T=templates(); H={'%016x'%fnv(t.prog):n for n,t in T.items() if n in fx2gen.ROLE}; json.dump(H,open(D+'x/thash.json','w')); print(H)
    for n,t in T.items(): r=better(t); print(n,r and (len(r[0])//16,t.len,[(a,len(P)) for a,_,P in r[1]],r[2]))
