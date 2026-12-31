"""t_want.py [r20|fire]: who needs the copy (ndz_want) with the game's own functions and data of the snapshot, and with one thing changed at a time; the copy function 3cdba8 with the new place"""
import sys; A=sys.argv[1:]; sys.argv=['x']; from ndlib import *
for sn in (A or ('fire','r20')):
    S=Snap(sn); u=S.u32; P=Pools(S); m=machine(sn,True); hooks(m); r=m.call(sym['.ndz_end']); assert not r.abi; fd,vp=view(u); T=u(vp+1904); inp=u(vp+1908); par=u(vp+1884); m.keep()
    L=m.r32(WK+96,128); nl=m.r32(WK+48); fm=L[:2*nl:2]; mats=P.items(6)
    def want(n=2): r=m.call(sym['.ndz_want'],vp,n); assert not r.abi and r.stop=='ret',(r,r.abi); return r.r3,m.r32(WK+60),r.n
    print(sn,'view %x: n=1 ->'%vp,want(1),'n=2 ->',want(2),'n=3 ->',want(3),'second time',want(2),'counters without / with a copy',m.r32(WK+52,2))
    pl=[(m.r32(WK+96+8*i),m.r32(WK+100+8*i)) for i in range(nl)]; print('  places: right',all((p==0xffffffff)!=(u(0x1975580+4*p)==g) if p<4096 else p==0xffffffff for g,p in pl),'in the table',sum(p<4096 for g,p in pl),'of',nl,'| bits',sum(bin(x).count('1') for x in m.r32(WK+608,128)))
    bad=0
    def test(t,f,exp,n=2):
        global bad
        m.reset(); U=f() or []; g=want(n); ok=g[0]==exp; bad+=not ok; print('  %-70s -> %d (reason %d) %s'%(t,g[0],g[1],'right' if ok else 'WRONG'))
        for a,b in U[::-1]: m.write(a,b)
        m.unhook(0x3d5fb0); m.unhook(0x621bd0); m.unhook(0x3ce05c)
    def wr(*W):
        U=[]
        for a,b in W: U.append((a,m.read(a,len(b)))); m.write(a,b)
        return U
    w4=lambda v:struct.pack('>I',v)
    test('nothing special',lambda:None,0); test('depth of field',lambda:m.hook(0x3d5fb0,ret=1,log=False),2); test('forced filter 0',lambda:m.hook(0x621bd0,ret=0,log=False),2)
    test('switched off',lambda:wr((WK,w4(1))),2); test('before the first run of the loader',lambda:wr((WK+4,w4(0))),2); test('copy always (16)',lambda:wr((WK,w4(16))),2); test('too many foreign materials',lambda:wr((WK+48,w4(65))),2); test('switch off, but only the colour asked',lambda:wr((WK,w4(1))),0,1)
    E=[0xa7932c+60*i for i in range(34)]; en=[(i,e) for i,e in enumerate(E) if u(e+56) and u(e+28)]; print('  filters that get the copy:',[(i,S.cs(u(e),30),'flags %x stage %d'%(u(e+8),u(e+12))) for i,e in en])
    pass
    for i,e in en:
        fn=m.r32(m.r32(e+28)); f=lambda:(m.hook(fn,ret=1,log=False),m.hook(0x3ce05c,ret=1,log=False) if u(e+8)&1 else None)[1]
        test('filter %d %s on'%(i,S.cs(u(e),30)),f,2); m.unhook(fn)
    nofm=next(g for g in mats if g not in fm)
    for k in (0,7):
        for p in (0,3):
            q=par+612+600*k; one=lambda g,b1=0,b2=0,on=1,pon=1:wr((q,bytes([on,b1,b2])),(q+148*p+8,bytes([pon])),(q+148*p+12,w4(g)))
            test('script filter %d, pass %d with a foreign material'%(k,p),lambda:one(fm[3]),2); test('... with another material',lambda:one(nofm),0); test('... pass off',lambda:one(fm[3],pon=0),0 if p else 0)
            test('... only for the first view (vp+2185 = %d)'%S.u8(vp+2185),lambda:one(fm[3],b1=1),2 if S.u8(vp+2185) else 0); test('... other stage',lambda:one(fm[3],b2=1),0)
    # surfaces: every list, first / last place, with every foreign material that is in the table
    tab=[(g,p) for g,p in pl if p<4096]; m.reset(); want(2); n=ok=0
    for i in range(24):
        a,c=u(T+48*i),u(T+48*i+4)
        for j in sorted({0,c//2,c-1} if c else ()):
            for g,p in tab[::7]+[(nofm,int.from_bytes(S.rd(nofm+8,8),'big')>>32&0xfff)]:
                o=m.read(a+8*j,8); k=int.from_bytes(o,'big')&~(0xfff<<32)|p<<32; m.write(a+8*j,k.to_bytes(8,'big')); r=want(2)[0]; m.write(a+8*j,o); n+=1; ok+=r==(2 if 13<=i<23 and g!=nofm else 0)
    print('  a foreign surface in list 13..22 -> copy, elsewhere or another material -> none: %d of %d right'%(ok,n)); bad+=ok!=n
    # an empty list gets one surface
    a=u(T+48*20); m.write(T+48*20,w4(u(T+48*19))+w4(1)); o=m.read(u(T+48*19),8); m.write(u(T+48*19),((int.from_bytes(o,'big')&~(0xfff<<32))|tab[0][1]<<32).to_bytes(8,'big')); print('  a foreign surface in the weapon list 20:',want(2)[:2]); m.write(T+48*20,S.rd(T+48*20,8)); m.write(u(T+48*19),o)
    # the table was sorted anew: the places move
    g,p=tab[0]; q=(p+1)&0xfff; g2=u(0x1975580+4*q); m.write(0x1975580+4*p,w4(g2)+w4(g)); ok_=m.read(g+8,8); m.write(g+8,((int.from_bytes(ok_,'big')&~(0xfff<<32))|q<<32).to_bytes(8,'big')); a=u(T+48*19); o=m.read(a,8); m.write(a,((int.from_bytes(o,'big')&~(0xfff<<32))|q<<32).to_bytes(8,'big')); print('  table sorted anew, foreign surface with the new place:',want(2)[:2],'the material that has the old place now:',end=' '); m.write(a,((int.from_bytes(o,'big')&~(0xfff<<32))|p<<32).to_bytes(8,'big')); print(want(2)[:2] if g2 not in fm else 'is foreign too')
    print(sn,'WRONG:',bad); m.close()
