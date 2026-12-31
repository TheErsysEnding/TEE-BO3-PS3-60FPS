"""fxbet.py: the new effect templates for fpx.py ('make @BO3@/build/wf2/fx/fxbet.py@effect_simple').  better(t) knows the 8 templates of effect_simple.hlsl by the check sum of their program and gives the own program of fxgen.py for it.
FXKIND=... in the environment: '' = all;  'nolev' etc. are not needed"""
import sys, os, json; sys.path.insert(0,'@BO3@/build/wf2/fx'); import fxgen
D='@BO3@/build/wf2/fx/'
def fnv(b):
    h=0xcbf29ce484222325
    for x in b: h=(h^x)*0x100000001b3&0xffffffffffffffff
    return h
def table():
    A=sys.argv; sys.argv=['x']; from fxlib import templates; sys.argv=A; T=templates(); return {'%016x'%fnv(t.prog):n for n,t in T.items() if n in fxgen.ROLE}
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
    p,c=fxgen.asm(fxgen.text(n)); u=len(p)//16
    if u>t.len: print('   ',n,'more units than before:',u,t.len); return None
    return p,[(k,0,c.get(k,[u])) for k,_,_ in t.con],regs(p)
if __name__=='__main__': H=table(); json.dump(H,open(D+'x/thash.json','w')); print(H)
