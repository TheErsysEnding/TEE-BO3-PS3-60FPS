"""mknd.py [gen[:kind]]: writes c/ndz_data.S (pool entries, check sums, our eight effect programs that read the depth buffer, packed like the game packs its programs) and part/part_ndz.json.
The heads are worked out from our own programs (inputs, registers, places of the numbers); they are compared with the game's here, nothing is copied."""
import sys; A=sys.argv[1:]; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/post/dz']; HD='@BO3@/build/wf2/post/nd/'
from heads import *; import json, re, importlib
sys.path.insert(0,'@BO3@/build/wf2/fx'); from fxbet import regs
def fnv32(b):
    h=0x811c9dc5
    for x in b: h=(h^x)*0x01000193&0xffffffff
    return h
TB={'COL0':1,'COL1':2,'TEX8':64,**{'TEX%d'%i:256<<i for i in range(8)}}; TC={'TEX%d'%i:1<<i for i in range(10)}
def head(p,rows,entries,r):
    I=inputs(p); m=sum(TB[a] for a in I); tc=sum(TC[a] for a in I if a in TC); n=sum(a in TC for a in I)
    return struct.pack('>4B5H2B',15,2,r,entries,m,len(p)//16,tc,~tc&0xffff,0,rows,0), 0x8000|(6+2*n)<<8|entries
def built_in():
    """version 20 writes its own programs over the game's: name -> new part, units << 16 | registers << 8 | rows - 1"""
    t=open('@BO3@/build/wf2/attack_fx/c/fxp_data.S').read().split('fxp_data:')[1]; w=[int(x,0) for l in t.split('\n') if l.strip().startswith('.long') for x in l.split('.long')[1].split(',')]
    n=w[0]; i=1; R={}
    for _ in range(n): k=struct.pack('>2I',*w[i:i+2]).decode(); q=w[i+2:i+6]; b=struct.pack('>%dI'%((q[2]+3)//4),*w[i+6:i+6+(q[2]+3)//4])[:q[2]]; R[k]=(q[0],q[1],b,q[3]); i+=6+(q[2]+3)//4
    return R
def main():
    g,_,kind=(A[0] if A else 'dz4gen:flr').partition(':'); G=importlib.import_module(g)
    if kind: G.KIND[0]=kind
    B=built_in(); T=[]; items=[]; sums=[]; tot=0
    for i,k in enumerate(ROLE):
        full=[x for x in L if x.startswith(k)]; assert len(full)==1; x=L[full[0]]; load(S,x); old=S.rd(x['data'],x['total']); p,c=G.assemble(k); r=max(regs(p),2); tb,pk,u=packed(G,k); h,lw=head(p,len(tb)//16-1,P[k][1].n,r); b=h+tb+pk
        q=Tpl(b+bytes(32),1); ref=bytearray(p)                       # read it back like the game does: the same program, the same places
        for a,z,Q in P[k][1].con:
            for y in c.get(a,[]): ref[16*y:16*y+16]=bytes(16)
        got=q.prog[:len(p)]; assert got[:-32]==bytes(ref)[:-32] and q.size==len(p),(k,'packed form'); assert {a:Q for a,_,Q in q.con if Q!=[u]}=={a:sorted(Q) if 0 else Q for a,Q in c.items()},(k,q.con,c)
        assert h[:2]==old[:2] and h[3:6]==old[3:6] and h[8:14]==old[8:14],(k,h.hex(),old[:16].hex())      # our own numbers agree with the interface of the game's program
        hs,bl,nb,ur=B[k]; assert hs==fnv32(old) and bl==len(old); nw=bytearray(old[:16]); nw[2]=ur>>8&255; nw[14]=ur&255; nw[6:8]=struct.pack('>H',ur>>16); nw=bytes(nw)+nb
        items.append((k,(len(b)-17)<<16|lw)); sums.append((k,len(old),fnv32(old),len(nw),fnv32(nw))); T.append((k,b+bytes(-len(b)%4))); tot+=len(b); print(k,'units',P[k][1].len,'->',u,'registers',r,'bytes',len(old),'->',len(b),'length word %08x'%items[-1][1])
    s='''# ndz_data.S: our pool entries and our own effect programs that read the depth buffer (made by build/wf2/post/nd/mknd.py from %s)
 .text
 .globl ndz_items
 .align 4
ndz_items:
'''%g+''.join(' .long ndz_name,ndz_p%d,0,0x%08x\t# %s\n'%(i,lw,k) for i,(k,lw) in enumerate(items))+''.join(' .long 0x%s,0x%s,0x%x,0x%08x,0x%x,0x%08x\n'%(k[:4].encode().hex(),k[4:].encode().hex(),a,b,c,d) for k,a,b,c,d in sums)
    s+='ndz_name: .ascii "effect_simple.hlsl#own\\0\\0"\n'
    for i,(k,b) in enumerate(T):
        v=struct.unpack('>%dI'%(len(b)//4),b); s+=' .align 7\nndz_p%d:\t# %s\n'%(i,k)+''.join(' .long '+','.join(hex(x) for x in v[j:j+12])+'\n' for j in range(0,len(v),12))
    open(HD+'c/ndz_data.S','w',encoding='utf8',newline='\n').write(s); print(tot,'bytes of programs')
    W=json.load(open('@BO3@/build/wf2/fx/draw/spe.json')); assert len(W)==17; Q='build/wf2/post/nd/c/'
    PL=[["24a86c","48ae8d99","bl .ndz_end"],["3cdc78","57c307bc","bl .ndz_copy"],["3ce7a0","807a0770","bl .ndz_key"],["3d001c","63a30000","bl .ndz_bar"],["3ddf9c","4182013c","b .ndz_join"],["3de0d0","a095000a","bl .ndz_draw"]]
    open(HD+'c/ndz_entry.S','w',newline='\n').write('# beginning of the part: for mcall (r3 = mode)\n .text\n .globl .ndz_entry\n.ndz_entry:\n b .ndz_test\n')
    J={"note":"LIVE over bo3zmt35s: effect programs that read the depth buffer, no copy of it (step 23) when nobody needs it. After words 1 nothing changes until 'mcall d58000 n': n (hex) = 0 on, 1 off (as the build), 10 our programs but the copy is still made, 20 on with a wait before step 36, 8 on without marks per draw. words 2 = with fx's marks per draw (17 words of the job fx_draw).",
       "at":"d58000","work":"2c9d000","parts":{"ndz":{"files":[Q+"ndz_entry.S",Q+"ndz.c",Q+"ndz_hooks.S",Q+"ndz_data.S"],"defs":{"NDZW":"work+0"},"zero":1152,"places":PL},"spe":{"files":[Q+"nil.S"],"places":W}},"variants":{"0":[],"1":["ndz"],"2":["ndz","spe"]}}
    open(HD+'c/nil.S','w',newline='\n').write('# nothing: the part spe has only changed words\n .text\n .long 0\n')
    json.dump(J,open(HD+'part/part_ndz.json','w',newline='\n'),indent=1)
if __name__=='__main__': main()
