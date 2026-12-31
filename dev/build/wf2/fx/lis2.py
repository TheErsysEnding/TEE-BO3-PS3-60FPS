"""lis2.py: other ways to build ca00xxxx: immediate -54 << 24, table in the data part, li -0x36, ori 0xca00..; also in the small processors' programs (il/ilhu 0xca00)"""
import numpy as np, struct, re
E=np.memmap('@BO3@/input/EBOOT.elf',np.uint8,'r'); b=E[:0xe00000-0x10000].tobytes(); w=np.frombuffer(b[:len(b)//4*4],'>u4'); op=w>>26
sel=lambda m:[ '%x'%(0x10000+4*a) for a in np.nonzero(m)[0]]
print('li 0xca / 202:',sel((op[:0xa00000//4]==14)&((w[:0xa00000//4]&0x1fffff)==0xca))[:80])
print('li 0xca01..:',sel((op[:0xa00000//4]==15)&((w[:0xa00000//4]>>8&0xff)==0xca)&((w[:0xa00000//4]>>16&31)==0))[:40])
for n in ('fx_draw',):
    t=open('spj/%s.txt'%n).read()
import glob
names={0xb81e80:('r_draw_lit',132704),0xba2500:('r_draw_lit_bsp',75056),0xbb4a80:('r_draw_lit_static_model',79856),0xbc8280:('r_draw_depth',89856),0xce1900:('fx_draw',66496),0xcf1d00:('sprite_geo',35604),0xbe8680:('shaderpatch',32672)}
for a,(n,l) in names.items():
    x=np.frombuffer(b[a-0x10000:a-0x10000+l//4*4],'>u4'); 
    for op9,nm in ((0x082,'ilhu'),(0x081,'il'),(0x0c1,'iohl')):
        k=np.nonzero((x>>23)==op9)[0]
        for i in k:
            v=int(x[i])>>7&0xffff
            if v in (0xca00,0x1fec,0xc800,0xc900) or v>>8==0xca: print(n,nm,'%x'%(4*i),'%x'%v)
