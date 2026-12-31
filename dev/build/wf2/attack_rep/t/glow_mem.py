"""glow_mem.py : who draws into and who reads the memory 598000..6c0000 (glow pictures) in the recorded pictures, in order"""
import sys; sys.path[:0]=['@BO3@/build/wf2/mem','@BO3@/build/wf2/attack_rep/t']; from frame import *
LO,HI=0x598000,0x6c0000
for rec in ('frame1','frame2','frame3'):
    m=Mem(rec); R={}; n=0; out=[]; last=None
    for a,k,v in walk(m,starts(m)[0]):
        if not isinstance(k,int): continue
        inc=k&0x40000000; me=k&0xfffc
        if me==0x1808 and v and v[0]:
            n+=1; t=[]
            en=R.get(0x220,0)
            for bit,reg in ((1,0x210),(2,0x218)):
                if en&bit: t.append(R.get(reg,0))
            tx=[(u,R.get(0x1a00+32*u,0),R.get(0x1a04+32*u,0)>>8&0xff,R.get(0x1a18+32*u,0)) for u in range(16) if R.get(0x1a0c+32*u,0)>>31]
            hit=[x for x in tx if LO<=x[1]<HI and x[2]>>5&1 or LO<=x[1]<HI]; th=[x for x in t if LO<=x<HI]
            if hit or th:
                q=(tuple('%x'%x for x in t),'%x'%(R.get(0x208,0)),tuple((u,'%x'%o,'%x'%f,'%dx%d'%(s>>16,s&0xffff)) for u,o,f,s in tx),'%x'%(R.get(0x8e4,0)))
                if out and out[-1][1]==q: out[-1][2]+=1
                else: out.append([n,q,1])
        for i,x in enumerate(v): R[me if inc else me+4*i]=x
    print('==',rec,n,'draws'); [print('  draw %5d x%d  target %s format %s  textures %s  program %s'%(d,c,'/'.join(q[0]),q[1],' '.join('u%d=%s:%s:%s'%x for x in q[2]),q[3])) for d,q,c in out]
