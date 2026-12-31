# the own index lists (zm_talls.elf): their code in the local store of the four drawing programs: which functions of the image do they call?
import sys,json; sys.path[:0]=['@BO3@/build/wf1/spe_draw/sim','@BO3@/build/wf1/spe_draw']
from dead3 import *
e=sys.argv[1] if len(sys.argv)>1 else '@BO3@/build/patch/zm_talls.elf'
IM={'r_draw_depth':(0xbc8280,89856,0x14d80,0x14e54),'r_draw_lit':(0xb81e80,132704,0x1f1f8,0x1f2c8),'r_draw_lit_bsp':(0xba2500,75056,0x11510,0x11574),'r_draw_lit_static_model':(0xbb4a80,79856,0x12918,0x12974)}
def out(V,lo,hi):
    R={}
    for a,t in V.items():
        g=re.match(r'(br\w*|bi\w*|ila|lqa|stqa)\s+(.*)$',t)
        if not g: continue
        for x in re.findall(r'0x([0-9a-f]+)',g[2]):
            v=int(x,16)&0x3ffff
            if lo<=v<hi: R.setdefault(v,[]).append('%x:%s'%(a,g[1]))
        m=re.match(r'ila\s+r\d+,(\d+)$',t)
        if m and lo<=int(m[1])<hi: R.setdefault(int(m[1]),[]).append('%x:ila'%a)
    return R
done={}
for p,(ea,n,f,z) in IM.items():
    b=mem(e,ea,n); T=disasm(b,0x4000,p+'_q'); w=lambda a: struct.unpack_from('>I',b,a-0x4000)[0]
    print('==',p); print('   '+' | '.join('%x %s'%(a,T[a]) for a in range(f,z,4)))
    # lqr rX,here ; ilhu rY,hi ; a -> main memory address
    hi=[int(re.search(r',(\d+)$',T[a])[1]) for a in range(f,z,4) if re.match(r'ilhu r\d+,4\d\d\d\d$',T[a])]; lq=[int(re.search(r'0x([0-9a-f]+)',T[a])[1],16) for a in range(f,z,4) if T[a].startswith('lqr')]
    print('   address words:',[('%x'%x,'%08x'%w(x),['%x'%((w(x)+(h<<16))&0xffffffff) for h in hi]) for x in lq])
print()
b=mem(e,0xbc8280,89856); w=lambda a: struct.unpack_from('>I',b,a-0x4000)[0]; sh=(w(0x19d10)+0xb8be0000)&0xffffffff; n=(w(0x19d4c)>>7)&0xffff; print('shadow overlay %x size %x'%(sh,n))
CODE={'r_draw_depth':[(0x16900,0x16a34),(0x16b68,0x16d04),(0x17568,0x17934)],'r_draw_lit':[(0x20ea0,0x20fd4),(0x21108,0x212a4),(0x21b08,0x21e38)],'r_draw_lit_bsp':[(0x13130,0x13264),(0x13398,0x13534),(0x13d98,0x14164)],'r_draw_lit_static_model':[(0x142f8,0x1442c),(0x14560,0x146fc),(0x14f60,0x1532c)]}
for nm,ea,sz,at,progs in (('filter',0xd3ba80,0x4000,0x27000,('r_draw_depth','r_draw_lit','r_draw_lit_bsp','r_draw_lit_static_model')),('lit driver',0xd42200,0xe00,0x24800,('r_draw_lit',)),('shadow',sh,n,0x27000,('r_draw_depth',))):
    V=disasm(mem(e,ea,sz),at,'tl_'+nm.replace(' ','')); R=out(V,0x4000,0x24660)
    print(nm,'%x'%ea,'uses addresses of the image:',' '.join('%x(%s)'%(v,','.join(q[:2])) for v,q in sorted(R.items()) if any(not x.endswith(':ila') or v%4==0 for x in q))[:1500])
    for p in progs: print('    in my code of %s:'%p,['%x'%v for v in R if any(x<=v<y for x,y in CODE[p])] or 'none')
