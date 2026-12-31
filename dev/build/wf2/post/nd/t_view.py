"""t_view.py [r20 fire]: ndz_view at the end of the front end (41f0d8): the number of the picture 15 stands in the input block of the view; materials drawn in the range of the weapon get w = 1, nothing else changes; the loader keeps that 1; a free place in the pool loses its note"""
import sys; A=sys.argv[1:]; sys.argv=['x']; from ndlib import *; import random
for sn in (A or ('fire','r20')):
    S=Snap(sn); u=S.u32; fd,vp=view(u); m=machine(sn); hooks(m,('41f0d8',)); r=m.call(sym['.ndz_end']); assert not r.abi; m.keep()
    T=u(vp+1904); inp=u(vp+1908); wmark={}; pm=u(0x14f2780+6*24)
    def mark(g):
        c=m.r32(g+32)
        for k in range(m.r32(g+20)>>4&63 if c else 0):
            if m.r32(c+32*k)==0x5daffd11: return c+32*k+28
        return 0
    def run(mode=0):
        m.w32(WK,mode); r=m.call(sym['.ndz_views'],regs={'r20':vp|0x1234500000000}); m.w32(WK,0); assert not r.abi and r.stop=='ret',(r,r.abi); W={}
        for a,o,n in m.changed():
            for i in range(a&~3,a+len(n),4): W[i]=m.r32(i)
        return r,W
    key=S.u8(vp+1916)<<24|0xa00061; m.reset(); r,W=run(); ok=W=={inp+3960:key}; print(sn,'as recorded: only the key %x at input + 3960:'%key,ok,'| %d instructions, registers of the caller kept: %s'%(r.n,not r.abi))
    # entries in the range of the weapon
    L=[(i,u(T+48*i),u(T+48*i+4)) for i in range(13,23)]; print('   entries per list',{i:n for i,q,n in L if n}); bad=0; tot=0; R=random.Random(5)
    for tr in range(12):
        m.reset(); near=set()
        for i,q,n in L:
            for k in range(n):
                if R.random()<(.02,.3,1)[tr%3] and i in ((19,),(19,20,21,14),range(13,23))[tr%3 if tr<9 else 0]: m.poke(q+8*k+5,bytes([m.read(q+8*k+5,1)[0]|1])); near.add(u(0x1975580+4*(u(q+8*k)&0xfff)))
                elif m.read(q+8*k+5,1)[0]&1: near.add(u(0x1975580+4*(u(q+8*k)&0xfff)))
        exp={inp+3960:key}; wm=[g for g in near if mark(g) and m.r32(mark(g))==0x40000000]; exp.update({mark(g):0x3f800000 for g in wm}); exp[WK+1120]=len(wm)
        if not wm: del exp[WK+1120]
        for g in wm: j=(g-pm)//0x28; a=WK+1152+4*(j>>5); exp[a]=exp.get(a,0)|1<<(j&31)
        old={a:m.r32(a) for a in exp}; before={a for a,o,n in m.changed()}; r,W=run(); W={a:v for a,v in W.items() if not any(q<=a<q+8*n for i,q,n in L)}; bad+=W!=exp; tot+=len(wm)
        if tr==2:                                                             # the loader keeps it, a free place forgets it
            s={a:m.r32(a) for a in exp}; m.call(sym['.ndz_end']); k1=all(m.r32(a)==v for a,v in s.items()); g=wm[0]; j=(g-pm)//0x28; e=0x14f2780+6*24+20; h=m.r32(e); m.poke(g,struct.pack('>I',h)); m.poke(e,struct.pack('>I',g)); m.call(sym['.ndz_end']); k2=not m.r32(WK+1152+4*(j>>5))>>(j&31)&1; print('   loader keeps the marks of %d weapon materials: %s; free place forgotten: %s'%(len(wm),k1,k2))
            m.call(sym['.ndz_test'],1); print('   off: marks w = 2 left:',sum(m.r32(mark(g))==0x40000000 for g in wm))
    print('   12 random sets of entries in the range of the weapon: wrong %d (materials changed %d)'%(bad,tot))
    for md in (1,4,8): m.reset(); m.poke(T+48*19,struct.pack('>I',u(T+48*19))); r,W=run(md); assert W=={inp+3960:key},(md,W)
    print('   switched off: only the key'); m.close()
