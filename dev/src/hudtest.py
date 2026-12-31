"""hudtest.py: compares the shorter display code with the original in the running game: matrices with made-up numbers (bit by bit), then the list of the drawn elements with their four colour values in both versions and the elements themselves after the first walk"""
import sys,re,time; sys.path.insert(0,'@BO3@/src'); ARG=sys.argv[1:]; sys.argv=['x']
from remote import send; from ps3 import *; import ldfile,cload,hudlab,struct
code,on,off=hudlab.make(); AT2=hudlab.AT+((len(code)+127)&~127); BUF,LIM=0x2c9a800,900; TB=0x2c9f000
C='''typedef unsigned int u32; typedef unsigned long long u64;
#define S ((u32 *)%#x)
void n_mul(const float *a,const float *b,float *o),n_copy(const float *a,float *o),o_mul(const float *a,const float *b,float *o),o_copy(const float *a,float *o);
static u32 rnd(u32 *s){ *s=*s*1664525u+1013904223u; return *s; }
void _start(u32 seed,u32 count){ u32 a[20] __attribute__((aligned(16))),b[20] __attribute__((aligned(16))),o[20] __attribute__((aligned(16))),n[20] __attribute__((aligned(16))); u32 i,k; S[0]=S[1]=S[2]=S[3]=0;
 for(i=0;i<count;i++){ u32 of=(i&7)==7?1:0; for(k=0;k<18;k++){ u32 r=rnd(&seed); a[k]=(r&0x80000000u)|((112+(r>>8)%%30)<<23)|(r>>9&0x7fffff); r=rnd(&seed); b[k]=(r&0x80000000u)|((112+(r>>8)%%30)<<23)|(r>>9&0x7fffff); if((rnd(&seed)>>12&7)==0) a[k]=0; if((rnd(&seed)>>12&7)==0) b[k]=0x80000000u; if((rnd(&seed)>>12&7)==0) b[k]=0x3f800000u; o[k]=n[k]=0; }
  o_mul((float*)(a+of),(float*)(b+of),(float*)(o+of)); n_mul((float*)(a+of),(float*)(b+of),(float*)(n+of)); for(k=0;k<18;k++) if(o[k]!=n[k]){ if(!S[1]){ S[4]=i; S[5]=k; S[6]=o[k]; S[7]=n[k]; } S[1]++; }
  for(k=0;k<18;k++) o[k]=n[k]=0; o_copy((float*)(a+of),(float*)(o+of)); n_copy((float*)(a+of),(float*)(n+of)); for(k=0;k<18;k++) if(o[k]!=n[k]) S[2]++; S[0]++; } }
'''%TB
import json; sym={l.split()[2]:int(l.split()[0],16) for l in cload.run(cload.BIN+'nm.exe',cload.O+'hud.elf').splitlines() if len(l.split())==3}
R=''' .text
 .globl _start
_start: lis 3,%d
 ori 3,3,%d
 lwz 4,0(3)
 cmplwi 4,%d
 bge 1f
 addi 5,4,1
 stw 5,0(3)
 mulli 4,4,20
 add 3,3,4
 stw 27,16(3)
 stfs 31,20(3)
 stfs 30,24(3)
 stfs 29,28(3)
 stfs 28,32(3)
1: ori 3,27,0
 blr
'''%(BUF>>16,BUF&0xffff,LIM)
def matrix():
    c=C.replace('void _start(u32 seed,u32 count){','void test(void){ u32 seed=12345u,count=6000u;'); q='@BO3@/build/leaf/'; open(q+'hudmat.c','w',newline='\n').write(c)
    open(q+'hudmat0.S','w',newline='\n').write(' .text\n .globl _start,.n_mul,.n_copy,.o_mul,.o_copy\n .set .n_mul,%#x\n .set .n_copy,%#x\n .set .o_mul,0x7c2c30\n .set .o_copy,0x7c2988\n_start: b .test\n'%(sym['mat_mul'],sym['mat_copy'])); mc,_=cload.build([q+'hudmat0.S',q+'hudmat.c'],0xdcc400,(),'hudmat'); f=ftp()
    a=send(f,'r32 7c2c30 1; r32 7c2988 1',10,1); assert 'f821ff51' in a and '38e00000' in a,a
    ldfile.load(f,[(hudlab.AT,code),(0xdcc400,mc),(TB,bytes(64))]); a=send(f,'scall dcc400; wait 900; r32 %x 8; where'%TB,20,2); print(a.strip()[-330:]); f.quit()
if ARG[:1]==['mat']: matrix(); sys.exit()
q='@BO3@/build/leaf/'; open(q+'hudrec.S','w',newline='\n').write(R); rec,_=cload.build([q+'hudrec.S'],AT2,(),'hudrec'); f=ftp()
a=send(f,'r32 796f58 1; r32 797018 1; r32 7c2c30 1; r32 795ca8 1',10,1); assert all(x in a for x in('807b00b0','63630000','f821ff51')),a
ldfile.load(f,[(hudlab.WORK,bytes(5248)),(BUF,bytes(16+20*LIM)),(hudlab.AT,code),(AT2,rec)])
rc='code 797018 %08x'%hudlab.b(0x797018,AT2,1); ro='code 797018 63630000'; EL,NL=0x3686a000,0x72000
def take(cmd):
    send(f,'w32 %x 0; %s; wait 300; %s; wait 200; %s; wait 60; dump %x %x'%(BUF,cmd,rc,ro,BUF,16+20*LIM),20,1.5); d=get(f,T+'tee_dump.bin'); n=struct.unpack('>I',d[:4])[0]; L=[struct.unpack_from('>5I',d,16+20*i) for i in range(n)]
    s=[i for i,x in enumerate(L) if x[0]==L[0][0]]; F=[L[x:y] for x,y in zip(s,s[1:])]; print(n,'Eintraege,',len(F),'Bilder, je',[len(x) for x in F][:6]); return F
try:
    O=take(off['draw']); N=take(on['draw']); O2=take(off['draw'])
    key=lambda F:{x[0]:x[1:] for x in F[1]}; a,b,c=key(O),key(N),key(O2); print('Elemente gleich:',set(a)==set(b),'Reihenfolge gleich:',[x[0] for x in O[1]]==[x[0] for x in N[1]]); print('Farbwerte anders alt/neu:',sum(a[k]!=b.get(k) for k in a),' alt/alt:',sum(a[k]!=c.get(k) for k in a)); print([(hex(k),['%08x'%v for v in a[k]],['%08x'%v for v in b[k]]) for k in a if k in b and a[k]!=b[k]][:4])
finally: print(send(f,ro+'; '+'; '.join(off.values()),10,1).strip()[-90:]); f.quit()
