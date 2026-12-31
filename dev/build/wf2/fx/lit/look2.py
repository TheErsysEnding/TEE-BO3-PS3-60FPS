from jr import *
AT=int(sys.argv[1],16); fd=0x1997400; d=bytearray(open(IMG,'rb').read()); d[AT:AT+4]=P32(0x307fff80); n='js%x'%AT
if not os.path.exists(H+n+'.img') or 'new' in sys.argv: print(build(n,bytes(d)))
m=Mem(); base=m.u(m.u(fd+0xda2cc)+1904)+48*19; q=[int(x) for x in m.arr(m.u(base),2*m.u(base+4))]; K=[q[2*i]<<32|q[2*i+1] for i in range(len(q)//2)]
pick=int(sys.argv[2]) if len(sys.argv)>2 and sys.argv[2].isdigit() else 0
x=run(m,n,bytes(d),19,fd,keys=K[pick:]+K[:pick]); ls=x.ls; r=lambda n:x.regs[n][0]; w=lambda a,n:' '.join('%x'%v for v in struct.unpack('>%dI'%n,ls[a:a+4*n])); f=lambda a,n: np.frombuffer(ls[a:a+4*n],'>f4')
np.set_printoptions(suppress=True,precision=5,linewidth=200)
print('key %016x'%K[pick],'regs',' '.join('%d:%x'%(i,r(i)) for i in (1,3,4,5,*range(80,103))))
cs=r(84); ss=r(85); print('cs+336',w(cs+336,16)); print('cs+1152',w(cs+1152,24)); print('mask +1264',w(cs+1264,4),'values +1296'); print(f(cs+1296,32).reshape(-1,4))
mt=struct.unpack('>I',ls[cs+344:cs+348])[0]; te=struct.unpack('>I',ls[cs+340:cs+344])[0]
print('at +340',w(te,20)); print('at +344',w(mt,16)); i=K[pick]>>32&0xfff; mp=m.u(0x1975580+4*i); print('material %x'%mp,[hex(int(v)) for v in m.arr(mp,10)]); ct=int(m.u(mp+32)); nc=int(m.u(mp+20))>>4&63
for k in range(nc): print('   const %08x'%m.u(ct+32*k),np.frombuffer(m.arr(ct+32*k+16,4).tobytes(),'>f4'))
t=m.arr(ct,8*nc).tobytes(); p=ls.find(t[:32]); print('table in the local store at',hex(p)); print('streams',w(cs+160,8)); rec=r(81); print('record',w(rec,4) if rec<0x40000 else '-')

import re
print('5daffd11 at',[hex(z.start()) for z in re.finditer(re.escape(b'\x5d\xaf\xfd\x11'),ls)],'5b979c26 at',[hex(z.start()) for z in re.finditer(re.escape(b'\x5b\x97\x9c\x26'),ls)])
for a,n in ((0x28350,16),(0x28d80,32),(0x28eb0,16),(0x28500,64),(cs+0,16),(cs+320,8),(cs+1296+16*13,8)): print('%x'%a,w(a,n))
pe=struct.unpack('>I',ls[cs+1192:cs+1196])[0]; print('program entry',[hex(int(v)) for v in m.arr(pe,4)],'vertex',[hex(int(v)) for v in m.arr(struct.unpack('>I',ls[cs+1168:cs+1172])[0],4)])
open(H+'ls_sprite.bin','wb').write(ls)
