"""spewait.py fire(0/1) [bursts] [seconds]: on which jobs do the threads wait and what runs on the SPEs meanwhile?
The waiting loop 192ec calls a small sampler before each of its 50 us naps (hook 19430): per thread (r13) and waited counter (r29) it adds up the executing and queued parts of all modules."""
import sys,struct,re,json; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
from remote import send; from ps3 import *; import ldfile,hold,give,crowd,cload
import os
W=0x2c9ba00 if 'bo3zmt' in os.environ.get('BUILD','') else 0x2c99000                    # version 20 uses the work memory up to 2c9ba00 itself
AT,LIST,TAB,NSLOT,HDR=0xdcfa00,W,W+0x200,22,48
M=[(m[0],int(m[1]),int(m[2],16)) for m in re.findall(r'^(\S+)\s+Typ (\d)\s+.*Satz ([0-9a-f]+)$',open('@BO3@/build/agent_main/mods.txt').read(),re.M)]
SPE=[m for m in M if m[1] in(0,2)]; PPE=[m for m in M if m[0] in('Draw2D','UI_CollectGarbage','entity_offload_postprocess','server_entity_offload','fx_post_update','fx_marks_draw','r_add_draw_calls','r_dpvs_sceneent','r_dpvs_dynbrush','r_sceneents_dobj','r_stream_update_fileblocks','updatesound_worker','client_entity_offload')]
ALL=SPE+PPE; SL=HDR+8*len(ALL); assert TAB+NSLOT*SL<=(0x2c9ec00 if W==0x2c9ba00 else 0x2c9f000),hex(TAB+NSLOT*SL)
LOOP='''5: lwz 9,0(8)
 lwz 10,0x1c(9)
 lwz 11,0x18(9)
 lwz 5,0(7)
 lwz 6,4(7)
 %s
 add 5,5,10
 add 6,6,11
 stw 5,0(7)
 stw 6,4(7)
 addi 8,8,4
 addi 7,7,8
 bdnz 5b
'''
SRC=''' .text
 .globl _start
_start:
 lis 3,%d
 ori 3,3,%d
 li 4,%d
 mtctr 4
1: lwz 5,0(3)
 cmpwi 5,0
 beq 2f
 cmpw 5,13
 bne 3f
 lwz 6,4(3)
 cmpw 6,29
 beq 4f
3: addi 3,3,%d
 bdnz 1b
 b 9f
2: stw 13,0(3)
 stw 29,4(3)
4: lwz 6,8(3)
 addi 6,6,1
 stw 6,8(3)
 addi 7,3,%d
 lis 8,%d
 ori 8,8,%d
 li 12,0
 li 4,%d
 mtctr 4
'''%(TAB>>16,TAB&0xffff,NSLOT,SL,HDR,LIST>>16,LIST&0xffff,len(SPE))+LOOP%'add 12,12,10'+''' cmplwi 12,7
 ble 6f
 li 12,7
6: slwi 12,12,2
 addi 10,3,16
 lwzx 11,10,12
 addi 11,11,1
 stwx 11,10,12
 li 4,%d
 mtctr 4
'''%len(PPE)+LOOP%''+'''9: li 11,141
 blr
'''
def main(fire,N,secs):
    p='@BO3@/build/leaf/spewait.S'; open(p,'w',newline='\n').write(SRC); code,_=cload.build([p],AT,(),'spewait'); assert AT+len(code)<=0xdcfff0
    f=ftp(); g=give.load(f,'minigun'); ptr=[m[2] for m in ALL]                    # the 'Satz' address is the module itself: +8 PPE function, +0xc SPE program, +0x18 queued, +0x1c executing
    a=send(f,'r32 19430 1; r32 dc8204 1',10,1); HK=0x19430 if re.search('00019430: 3960008d',a) else 0xdc8204; assert re.search('%08x: 3960008d'%HK,a),a            # from version 17 on the nap lies in our own code (prio.S)
    ldfile.load(f,[(LIST,struct.pack('>%dI'%len(ptr),*ptr)),(TAB,bytes(NSLOT*SL)),(AT,code)]); on='code %x %08x'%(HK,0x48000001|(AT-HK)&0x3fffffc); off='code %x 3960008d'%HK; n=ms=0
    try:
        for i in range(N):
            a=send(f,crowd.prep(9)+'scall %x; wait 900; %s; '%(g,crowd.HOME)+(hold.cmd(f,0x800)+'; ' if fire else '')+'wait 400; mark a; %s; wait %d; %s; mark b; '%(on,secs*1000,off)+hold.cmd(f,0)+'; where',secs+40,1,secs+11)
            (n0,t0),(n1,t1)=[(int(x[1]),int(x[2])) for x in re.finditer(r'mark [ab] n=(\d+) t=(\d+)',a)]; n+=n1-n0; ms+=t1-t0
        send(f,'dump %x %x'%(TAB,NSLOT*SL),20,1.5); d=get(f,T+'tee_dump.bin')
    finally: send(f,off+'; '+hold.cmd(f,0),10,1); f.quit()
    json.dump(dict(fire=fire,n=n,ms=ms,ptr=ptr,names=[m[0] for m in ALL],nspe=len(SPE),sl=SL,data=d.hex()),open('@BO3@/logs/spewait%d.json'%fire,'w')); return show(fire)
def show(fire):
    J=json.load(open('@BO3@/logs/spewait%d.json'%fire)); d=bytes.fromhex(J['data']); n=J['n']; name={p+0x18:m for p,m in zip(J['ptr'],J['names'])}; name[0x19741a0]='r_sceneents_* zusammen'; S=[]
    print('%s: %d Bilder, %.2f ms je Bild'%('mit Feuer' if fire else 'ohne Feuer',n,J['ms']/n))
    for i in range(NSLOT):
        w=struct.unpack_from('>%dI'%(J['sl']//4),d,i*J['sl'])
        if w[0]: S.append(w)
    for th in sorted({w[0] for w in S},key=lambda t:-sum(w[2] for w in S if w[0]==t)):
        L=[w for w in S if w[0]==th]; tot=sum(w[2] for w in L); print('Thread %x: %.1f Schlafrunden je Bild'%(th,tot/n))
        if tot/n<2: continue
        for w in sorted(L,key=lambda w:-w[2]):
            if w[2]/n<.8: continue
            h=w[4:12]; c=w[12:]; ex=sorted(((c[2*k]/w[2],c[2*k+1]/w[2],J['names'][k]) for k in range(len(J['names']))),reverse=True); q=sorted(((c[2*k+1]/w[2],J['names'][k]) for k in range(len(J['names']))),reverse=True)
            print('  wartet auf %-24s %5.1f Runden je Bild | SPEs belegt im Mittel %.1f (%s)'%(name.get(w[1],'%x'%w[1]),w[2]/n,sum(k*x for k,x in enumerate(h))/w[2],' '.join('%d:%d%%'%(k,100*x/w[2]) for k,x in enumerate(h) if x)))
            print('      rechnen: '+', '.join('%s %.2f'%(m,e) for e,_,m in ex[:9] if e>.04)); print('      warten:  '+', '.join('%s %.1f'%(m,e) for e,m in q[:9] if e>.05))
if __name__=='__main__': main(int(A[0]),int(A[1]) if len(A)>1 else 3,float(A[2]) if len(A)>2 else 3)
