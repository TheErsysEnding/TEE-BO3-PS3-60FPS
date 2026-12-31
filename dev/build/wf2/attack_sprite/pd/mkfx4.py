"""mkfx4.py: writes c/fxp4_data.S (hook and the packed form of the effect programs of fx4gen.py: fewest passes) and part/part_fxp4.json: load time part of attack_fx + marks per draw"""
import sys; sys.dont_write_bytecode=True; sys.argv=['x']
from lib import *; import fx4gen as G, json, tpl
from fxlib import load, assets, Tpl
sys.path.insert(0,'@BO3@/build/wf2/fx'); from fxbet import regs
def fnv32(b):
    h=0x811c9dc5
    for x in b: h=(h^x)*0x01000193&0xffffffff
    return h
def main():
    S=snap(); L={x['name'].split('#')[1]:x for x in assets(S) if x['name'].startswith('effect_simple.hlsl#')}; o=[]; tot=0
    for k in ROLE:
        full=[x for x in L if x.startswith(k)]; assert len(full)==1; x=L[full[0]]; load(S,x); old=S.rd(x['data'],x['total']); t=Tpl(old+bytes(32),1); p,c=G.assemble(k); u=len(p)//16; con=[(a,c.get(a,[u])) for a,_,_ in t.con]; assert [a for a,_ in con]==list(range(len(con))) and u<4000
        tb=b''.join(struct.pack('>2B%dH'%len(P),a,len(P)-1,*P) for a,P in con); tb+=bytes(-len(tb)%16); m=bytearray(p)
        for a,P in con:
            for q in P:
                if q<u: m[16*q:16*q+16]=bytes(16)
        pk=tpl.pack(bytes(m)); new=tb+pk; assert 16+len(new)<=len(old),(k,16+len(new),len(old)); w=struct.pack('>6I',int.from_bytes(full[0][:4].encode(),'big'),int.from_bytes(full[0][4:8].encode(),'big'),fnv32(old),len(old),len(new),u<<16|regs(p)<<8|len(tb)//16-1)+new+bytes(-len(new)%4)
        q=Tpl(old[:16]+new+bytes(32),1) if 0 else None; o.append((k,w)); tot+=len(w); print(k,'units',t.len,'->',u,'registers',regs(p),'bytes',len(old),'->',16+len(new))
    s='''# fxp4_data.S: hook at the end of a batch of files (24a86c, a nop behind the call of 42ff40) and our own effect programs in the packed form of the game (made by build/wf2/attack_sprite/pd/mkfx4.py from fx4gen.py)
 .machine ppc64
 .text
 .globl .fxp_end
.fxp_end:
 mflr 0
 std 0,16(1)
 stdu 1,-112(1)
 lis 3,fxp_data@h
 ori 3,3,fxp_data@l
 bl .fxp_pass
 addi 1,1,112
 ld 0,16(1)
 mtlr 0
 blr
 .align 2
fxp_data:
 .long %d
'''%len(o)
    for k,w in o:
        v=struct.unpack('>%dI'%(len(w)//4),w); s+='# %s\n'%k+''.join(' .long '+','.join(hex(x) for x in v[i:i+12])+'\n' for i in range(0,len(v),12))
    open(HERE+'c/fxp4_data.S','w',encoding='utf8',newline='\n').write(s); print(tot,'bytes of programs')
    W=json.load(open('@BO3@/build/wf2/fx/draw/spe.json')); assert len(W)==17
    P=[["24a86c","60000000","bl .fxp_end"],["3ddf9c","4182013c","b .fxd_join"],["3de0d0","a095000a","bl .fxd_draw"]]+W; Q='build/wf2/attack_sprite/pd/c/'
    J={"at":"d3c000","work":"2c9e000","parts":{"fxp":{"files":[Q+"fxp.c",Q+"fxp4_data.S",Q+"hooks.S"],"defs":{"FXPW":"work+0"},"zero":48,"places":P}},"variants":{"0":[],"1":["fxp"]}}
    json.dump(J,open(HERE+'part/part_fxp4.json','w',newline='\n'),indent=1)
if __name__=='__main__': main()
