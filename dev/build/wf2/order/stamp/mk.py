"""mk.py: builds stamp.S and writes part.json: ONE small part 'stamp' (changed words of the job program r_model_skin only; no code in the main program, no work memory). Fits on top of version 19, of the figure lists version 3 and version 4 alike:
the call of the transfer function at 22f8 and the empty rest of the unused function (23a0..25c0) are the same in all of them"""
import sys, struct, json, hashlib; sys.path.insert(0,'@BO3@/build/wf2/order'); sys.path.insert(0,'@BO3@/build/wf2/attack_order4/src/part')
sys.argv=['mk.py']; import build2; T='@BO3@/build/wf2/order/stamp/'; build2.H=T; build2.N=T+'out/'; BASE=0xbde180; AT=0x23a0; END=0x25c0; CALL=0x22f8
t,sy=build2.asm('stamp','stamp.S',AT,dict(OUT=0x1a000,DMAPUT=0x2050,CTX=0x15c50)); assert AT+len(t)<=END and sy['stamp_put']==AT and not len(t)&3
br=build2.bl(CALL,AT); pl=[['%x'%(BASE+AT+i),'40200000','%08x'%struct.unpack_from('>I',t,i)[0]] for i in range(0,len(t),4) if t[i:i+4]!=b'\x40\x20\0\0']; pl.append(['%x'%(BASE+CALL),'337fab00','%08x'%br])
def rd(p,a,n):
    d=open(p,'rb').read(); k,=struct.unpack_from('>H',d,56); ph,=struct.unpack_from('>Q',d,32)
    for i in range(k):
        q=struct.unpack_from('>2I6Q',d,ph+56*i)
        if q[0]==1 and q[3]<=a<q[3]+q[5]: return d[q[2]+a-q[3]:q[2]+a-q[3]+n]
def put(img):
    b=bytearray(img)
    for a,o,w in pl: x=int(a,16)-BASE; assert b[x:x+4].hex()==o,(hex(x),b[x:x+4].hex(),o); b[x:x+4]=bytes.fromhex(w)
    return bytes(b)
IM={'v19':open('@BO3@/build/spe/new/r_model_skin.bin','rb').read(),'v3':rd('@BO3@/build/patch/zm_t36s.elf',BASE,12608),'v4':open('@BO3@/build/wf2/attack_order4/live4/r_model_skin.bin','rb').read(),'v5sim':open('@BO3@/build/wf2/attack_order4/bin/skin5.bin','rb').read()}
for k,b in IM.items(): open(T+'out/skin_%s.bin'%k,'wb').write(put(b))
# wrong programs for the test: m1 = the numbers go out before the commands (call of the transfer function moved behind the loop), m2 = nothing is waited for before the numbers (the wait inside of the transfer function left out), m3 = second word of every piece
def mutant(k):
    x=bytearray(open(T+'out/skin_v5sim.bin','rb').read()); w=lambda a: struct.unpack_from('>I',x,a)[0]
    if k=='m2':                                       # the end of the transfer function (2050): il $69,1 .. rdch at 21d4..21e4 -> nothing, back at once
        assert w(0x21e4)==0x01a00c02 and w(0x21e8)==0x35000000; struct.pack_into('>I',x,0x21e4,0x40200000)
        struct.pack_into('>I',x,0x21e0,0x40200000)
    if k=='m3': i=next(i for i in range(0x23a0,0x24a0,4) if w(i)>>23==0x42 and w(i)&127==6); struct.pack_into('>I',x,i,0x40200000)
    if k=='m4':                                       # like m2 and the numbers without fence
        struct.pack_into('>I',x,0x21e4,0x40200000); struct.pack_into('>I',x,0x21e0,0x40200000); i=next(i for i in range(0x23a0,0x24a0,4) if w(i)==0x4080110b); struct.pack_into('>I',x,i,0x4080100b)
    open(T+'out/skin_%s.bin'%k,'wb').write(x)
[mutant(k) for k in ('m2','m3','m4')]
J={'note':'stamp: when the matrices and the bone commands of a job r_model_skin are complete in main memory, the number of the picture (fd + ca60c) is written into the second word of the first piece of every surface: pool + 379b04 + o / 8 * 9. For a job that reads the bones while the picture is being built (shadow). Nothing else changes. Only words of the job program at bde180; fits on version 19 and on the figure lists version 3 and 4. Live: words 1 (code, not called yet), wait, words 2 (switched on).',
   'at':'d66000','work':'2c9e000','parts':{'stamp':{'files':['build/wf2/order/stamp/nothing.S'],'defs':{},'places':pl[:-1]},'on':{'files':['build/wf2/order/stamp/nothing.S'],'defs':{},'places':pl[-1:]}},'variants':{'0':[],'1':['stamp'],'2':['stamp','on']}}
json.dump(J,open(T+'live.json','w',newline='\n'),indent=1); open(T+'nothing.S','w',newline='\n').write('/* nothing: this part only changes words */\n        .text\n        nop\n')
F=dict(J,note=J['note'].split(' Live:')[0],final=True); F['parts']={'stamp':{'files':['build/wf2/order/stamp/nothing.S'],'defs':{},'places':pl}}; F['variants']={'0':[],'1':['stamp']}; json.dump(F,open(T+'part.json','w',newline='\n'),indent=1)
print('code %x..%x (%d bytes, room up to %x), call at %x: 337fab00 -> %08x, %d places'%(AT,AT+len(t),len(t),END,CALL,br,len(pl)),{k:hashlib.sha1(open(T+'out/skin_%s.bin'%k,'rb').read()).hexdigest()[:12] for k in IM},'part.json',hashlib.sha1(open(T+'part.json','rb').read()).hexdigest()[:12])
