"""heads.py: every piece of 16 KB of the command memory: head of a list? in the table of the jobs or made by the main processor; the block at 30001000 that every list calls at its end"""
import sys,struct,hashlib; from pools import Snap
for r in ['r20','r20c','fire','frame1','frame2','frame3']:
    m=Snap(r); 
    for fd,pool in ((0x1997400,0x384d6500),(0x1a8ac80,0x380d4500)):
        if m.b(pool,0x1000) is None: print(r,hex(pool),'not there'); continue
        rec={}
        if not r.startswith('frame'):
            for k in range(31):
                if m.u(fd+0xda2d0+4*k): rec[m.u(fd+0xda364+48*k)]=k
        nums={}
        out=[]
        for i in range(0,0xdc):
            h=pool+0x4000*i
            if m.u(h+8)==fd and m.u(h+16)==0x1002:
                nums.setdefault(m.u(h+12),[]).append((i,rec.get(h,'?'),'%08x'%m.u(h),'%08x'%m.u(h+20),m.u(h+4)))
        print('==',r,hex(pool))
        for n,l in sorted(nums.items()): print('   picture %x:'%n,l)
    b=m.b(0x30001000,0x400); w=struct.unpack('>256I',b); e=w.index(0x20000) if 0x20000 in w else -1
    print('  block 30001000:',hashlib.md5(b[:4*e+4]).hexdigest(),'words until return',e,' '.join('%08x'%x for x in w[:24]))
