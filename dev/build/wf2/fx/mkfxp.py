"""mkfxp.py: writes c/fxp_data.S: the hook and the packed form of our own effect programs (fxgen.py), and part/part_fxp.json"""
import sys; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/fx','@BO3@/src','@BO3@/build/wf2/fpload']
from fxlib import *; import fxgen,fxbet,json,tpl
def fnv32(b):
    h=0x811c9dc5
    for x in b: h=(h^x)*0x01000193&0xffffffff
    return h
def main():
    S=snap(); L={x['name'].split('#')[1]:x for x in assets(S) if x['name'].startswith('effect_simple.hlsl#')}; print(len(L),'programs of effect_simple in the snapshot:',sorted(L)); o=[]; n=0; tot=0
    for k in fxgen.ROLE:
        full=[x for x in L if x.startswith(k)]; assert len(full)==1; x=L[full[0]]; load(S,x); old=S.rd(x['data'],x['total']); t=Tpl(old+bytes(32),1); p,c=fxgen.asm(fxgen.text(k)); u=len(p)//16; con=[(a,c.get(a,[u])) for a,_,_ in t.con]; assert u<=t.len and [a for a,_ in con]==list(range(len(con)))
        tb=b''.join(struct.pack('>2B%dH'%len(P),a,len(P)-1,*P) for a,P in con); tb+=bytes(-len(tb)%16); m=bytearray(p)
        for a,P in con:
            for q in P:
                if q<u: m[16*q:16*q+16]=bytes(16)
        pk=tpl.pack(bytes(m)); new=tb+pk; assert 16+len(new)<=len(old); w=struct.pack('>6I',int.from_bytes(full[0][:4].encode(),'big'),int.from_bytes(full[0][4:8].encode(),'big'),fnv32(old),len(old),len(new),u<<16|fxbet.regs(p)<<8|len(tb)//16-1)+new+bytes(-len(new)%4)
        o.append((k,w)); tot+=len(w); print(k,'units',t.len,'->',u,'bytes',len(old),'->',16+len(new))
    s='''# fxp_data.S: hook at the end of a batch of files (24a86c, a nop behind the call of 42ff40) and our own effect programs in the packed form of the game (made by build/wf2/fx/mkfxp.py from fxgen.py)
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
    open(D+'c/fxp_data.S','w',encoding='utf8',newline='\n').write(s); print(tot,'bytes of programs')
    J={"at":"d3c000","work":"2c98c00","parts":{"fxp":{"files":["build/wf2/fx/c/fxp.c","build/wf2/fx/c/fxp_data.S"],"defs":{"FXPW":"work+0"},"zero":32,"places":[["24a86c","60000000","bl .fxp_end"]]}},"variants":{"0":[],"1":["fxp"]}}
    json.dump(J,open(D+'part/part_fxp.json','w',newline='\n'),indent=1)
if __name__=='__main__': main()
