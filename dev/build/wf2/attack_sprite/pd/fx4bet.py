"""fx4bet.py: the effect templates of fx4gen.py (same calculation and marks as fx3gen.py, order with the fewest passes) for fpx.py ('make @BO3@/build/wf2/attack_sprite/pd/fx4bet.py@effect_simple').  better(t) knows the 8 templates of effect_simple.hlsl by the check sum of their program and gives the own program of fx3gen.py for it"""
import sys, os, json; D='@BO3@/build/wf2/attack_sprite/pd/'; sys.path[:0]=[D,'@BO3@/build/wf2/fx']; import fx3gen, fx4gen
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
def asm_of(G,n):
    from asm import asm; return G.assemble(n) if hasattr(G,'assemble') else asm(G.text(n))
def better(t):
    H=json.load(open(D+'x/thash.json')); n=H.get('%016x'%fnv(t.prog))
    if n is None: return None
    p,c=fx4gen.assemble(n); u=len(p)//16; return p,[(k,0,c.get(k,[u])) for k,_,_ in t.con],regs(p)
if __name__=='__main__':
    from lib import *
    import fx2gen, fxgen; T=templates(); H=json.load(open(D+'x/thash.json')); n0=len(H); H.update({'%016x'%fnv(t.prog):n for n,t in T.items() if n in fx3gen.ROLE})
    for G,X in ((fxgen,None),(fx2gen,None),(fx2gen,''),(fx3gen,None),(fx3gen,''),(fx4gen,None)):      # programs of the earlier versions, if they are already in the running game ('' = without the 16 bit rounding: attack_fx's of 23:07)
        for n in fx3gen.ROLE:
            if X is not None: keep=dict(G.X); G.X.update({k:X for k in G.ROLE})
            else: keep=None
            try: p,c=asm_of(G,n); m=bytearray(p)
            except AssertionError: continue
            finally:
                if keep is not None: G.X.clear(); G.X.update(keep)
            for P in c.values():
                for q in P: m[16*q:16*q+16]=bytes(16)
            H['%016x'%fnv(bytes(m))]=n
    json.dump(H,open(D+'x/thash.json','w')); print(n0,'->',len(H),'known programs')
    for n,t in T.items(): r=better(t); print(n,r and (len(r[0])//16,t.len,[(a,len(P)) for a,_,P in r[1]],r[2]))
