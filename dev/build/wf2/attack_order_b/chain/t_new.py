"""t_new.py: cull_new (part/view.S) in the interpreter of the main processor on both memory copies: the lines HEAD of both blocks lose their picture numbers, the memset of the game still happens, nothing else changes; also at the very first start (no command memory yet)."""
import sys, struct, os, subprocess; sys.path.insert(0,'@BO3@/src/ppc'); import ppcrun
A='@BO3@/build/wf2/attack_order_b/part/live/'; ELF='@BO3@/build/bo3zmt26s.elf'; code=open(A+'view.bin','rb').read(); BASE=0xd66000; NEW=0xd6cf40; P1,P2=0x1a61908,0x1b55188
LOAD=[(BASE,code[:0x200]),(NEW,code[NEW-BASE:NEW-BASE+64])]
if os.environ.get('FINAL'):                       # the complete test build: all new code of it is put into the memory copy
    import json; T='@BO3@/build/wf2/attack_order_b/patchtest/'; q=json.load(open(T+'out.parts.json')); NEW=int(q['figlists_figlists']['sym']['cull_new'],16); f=open(T+'out.elf','rb').read(); ph,=struct.unpack_from('>Q',f,32); a0,a1=0xd15580,0xd46280
    ELF=T+'out.elf'                               # all code out of the complete build
    LOAD=[(a0,f[o+a0-v:o+a1-v]) for t_,_,o,v,_,fs,_,_ in (struct.unpack_from('>2I6Q',f,ph+56*i) for i in range(struct.unpack_from('>H',f,56)[0])) if t_==1 and v<=a0<v+fs]; w,=struct.unpack_from('>I',LOAD[0][1],NEW+52-a0); d=w&0x3fffffc; d-=(d&0x2000000)<<1; print('cull_new at %x, its last word %08x goes to %x'%(NEW,w,NEW+52+d)); r9=[struct.unpack_from('>I',f,o+0x4039ac-v)[0] for t_,_,o,v,_,fs,_,_ in (struct.unpack_from('>2I6Q',f,ph+56*i) for i in range(struct.unpack_from('>H',f,56)[0])) if t_==1 and v<=0x4039ac<v+fs][0]; assert r9==0x48000001|(NEW-0x4039ac)&0x3fffffc
P=lambda *v: struct.pack('>%dI'%len(v),*v)
for name in ('r20','fire'):
    m=ppcrun.Machine(ELF,snap='@BO3@/logs/snap/'+name); [m.write(a,b) for a,b in LOAD]; m.flush(); p=[m.r32(P1),m.r32(P2)]; print(name,'command memory',[hex(x) for x in p]); assert sorted(p)==[0x380d4500,0x384d6500]
    for case in ('both','first start','only one'):
        q=dict(both=p,**{'first start':[0,0],'only one':[0,p[1]]})[case]; m.write(P1,P(q[0])); m.write(P2,P(q[1])); m.write(0x1975030-16,P(*range(1,1+(1296+32)//4)))
        for x in p: m.write(x+0x36fb00-16,P(*range(100,140)))
        for old in (True,False):
            m.flush(); w=0x48000001|(0x953bf4-0x4039ac)&0x3fffffc if old else 0x48000001|(NEW-0x4039ac)&0x3fffffc; assert (old if len(LOAD)>1 else not old) is False or m.r32(0x4039ac)==w,hex(m.r32(0x4039ac)); r=m.call(0x953bf4 if old else NEW,0x1975030,0,1296)
            b=struct.unpack('>332I',m.read(0x1975030-16,1296+32)); assert r.stop=='ret' and r.r3&0xffffffff==0x1975030 and b[:4]==(1,2,3,4) and b[-4:]==tuple(range(329,333)) and not any(b[4:-4]),(r.stop,hex(r.r3),b[:6],b[-6:])
            for x in p:
                b=struct.unpack('>40I',m.read(x+0x36fb00-16,160)); want=list(range(100,140))
                if not old and x in q: want[4]=want[5]=0
                assert list(b)==want,(case,old,b)
            m.write(0x1975030-16,P(*range(1,1+(1296+32)//4)))
        print('  %-12s right, %d instructions'%(case,r.n))
    m.close()
