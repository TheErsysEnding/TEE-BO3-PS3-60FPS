"""search for textures to load, less often when there is nothing to do; live in the running game:  scantest.py count [seconds] | on [ms] | off | ab [rounds] [ms ...]"""
import sys,struct,time,re; sys.path.insert(0,'@BO3@/src')
from abw import *; import cload,ldfile
AT,W=0xdce000,0x2c98900; P='@BO3@/src/patch/'; F0=0x433828; OLD=0x4bffecb1
COUNT=""" .globl cnt_scan
cnt_scan: mflr 0
 stdu 1,-128(1)
 std 0,144(1)
 std 3,112(1)
 mftb 0
 std 0,120(1)
 bl a4324d8
 ld 3,112(1)
 mftb 12
 ld 0,120(1)
 subf 12,0,12
 lis 11,(CNT)@ha
 addi 11,11,(CNT)@l
 lwz 9,0(11)
 addi 9,9,1
 stw 9,0(11)
 lwz 0,8(11)
 add 0,0,12
 stw 0,8(11)
 lwz 0,8(3)
 cmpwi 0,0
 beq 1f
 lwz 9,4(11)
 addi 9,9,1
 stw 9,4(11)
1: ld 0,144(1)
 addi 1,1,128
 mtlr 0
 blr
"""
def make(ms=25,at=AT,um=25):
    s=open(P+'scan.S',encoding='utf8').read().replace(' .text\n',' .text\n .set SCANW,%#x\n .set SCANT,%d\n .set CNT,%#x\n .set UPDW,%#x\n .set UPDT,%d\n .globl _start\n_start:\n'%(W,ms*79800,W+16,W+4,um*79800),1)+COUNT
    t='@BO3@/build/leaf/scan.S'; open(t,'w',newline='\n').write(s); return cload.build([t],at,(),'scan')
def rd(f,a,n):
    t=send(f,'r32 %x %d'%(a,n),20,2); return [int(x,16) for m in re.finditer(r'^[0-9a-f]{8}: ([0-9a-f ]*)$',t,re.M) for x in m[1].split()]
if __name__=='__main__':
    c=sys.argv[1]; A=[int(x) for x in sys.argv[2:]]; b,s=make(*(A[:1] if c=='on' else ())); print(len(b),{k:hex(v) for k,v in s.items() if 'scan' in k})
    E=open('@BO3@/build/patch/zm_all6.elf','rb').read(0xe00000); assert struct.unpack_from('>I',E,F0-0x10000)[0]==OLD,hex(struct.unpack_from('>I',E,F0-0x10000)[0])
    if c=='build': sys.exit(0)
    f=ftp(); off=ldfile.words(F0,OLD); ldfile.load(f,[off]) if c!='ab' else None
    if c=='count':
        ldfile.load(f,[(W,bytes(64)),(AT,b)]); ldfile.load(f,[ldfile.words(F0,bl(F0,s['cnt_scan']))]); a=send(f,'mark v; wait %d; mark w'%(1000*(A[0] if A else 10)),60,5); w=rd(f,W+16,3); ldfile.load(f,[off]); M=[(int(m[1]),int(m[2])) for m in re.finditer(r'mark [vw] n=(\d+) t=(\d+)',a)]
        n=M[1][0]-M[0][0]; print('%d Bilder, %d Suchen, davon %d mit Ergebnis, %.3f ms je Bild, %.3f ms je Suche'%(n,w[0],w[1],w[2]/79800/n,w[2]/79800/max(1,w[0])))
    if c=='on': ldfile.load(f,[(W,bytes(64)),(AT,b)]); print(ldfile.load(f,[ldfile.words(F0,bl(F0,s['tex_scan']))]).strip()[-50:])
    U0,UO=0x438894,bl(0x438894,0x437ca0)
    if c=='upd':                                              # the round of the main thread less often: upd rounds ms ms ...
        V=[('ohne','code %x %08x; code %x %08x'%(F0,OLD,U0,UO))]; ldfile.load(f,[(W,bytes(64))])
        for i,um in enumerate(A[1:] or [33]): b,s=make(66,AT+0x200*i,um); ldfile.load(f,[(AT+0x200*i,b)]); V.append(('Suche 66 ms, Runde %d ms'%um,'code %x %08x; code %x %08x'%(F0,bl(F0,s['tex_scan']),U0,bl(U0,s['tex_upd']))))
        b,s=make(66,AT+0x200*len(V)); ldfile.load(f,[(AT+0x200*len(V),b)]); V.append(('nur Suche 66 ms','code %x %08x; code %x %08x'%(F0,bl(F0,s['tex_scan']),U0,UO))); abw(f,V,A[0] if A else 24)
    if c=='ab':
        V=[('ohne','code %x %08x'%(F0,OLD))]; ldfile.load(f,[(W,bytes(64))])
        for i,ms in enumerate(A[1:] or [66]): b,s=make(ms,AT+0x200*i); ldfile.load(f,[(AT+0x200*i,b)]); V.append(('hoechstens alle %d ms'%ms,'code %x %08x'%(F0,bl(F0,s['tex_scan']))))
        abw(f,V,A[0] if A else 24)
    f.quit()
