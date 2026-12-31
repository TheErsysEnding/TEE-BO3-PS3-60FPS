"""scis.py: scissor, viewport and clip registers at the beginning of the shadow lists of the memory copies"""
import mmap, struct, sys
M={0x1fc0:'EVERY N-TH CORNER',0x1738:'base offset',0x173c:'base index',0x8c0:'scissor x',0x8c4:'scissor y',0xa00:'viewport x',0xa04:'viewport y',0x200:'surface clip x',0x204:'surface clip y',0x194:'dma z',0x214:'z offset',0x208:'surface format',0x22c:'z pitch',0x2b8:'window offset',0x2bc:'window clip type',0x2c0:'window clip x',0x2c4:'window clip y',0x1d98:'zcull/clear rect x',0x1d9c:'clear rect y',0x1d94:'clear',0x394:'depth min',0x398:'depth max',0x1d7c:'aa',0xa6c:'depth func',0xa70:'depth write',0x1d78:'z min max control',0xa60:'poly offs pt',0xa68:'poly offs fill',0xa78:'factor',0xa7c:'units',0x304:'alpha test',0x33c:'stencil',0x1428:'?',0x324:'color mask',0x3b8:'line width',0x147c:'clip planes'}
for sn in ('r20','fire'):
    f=open('@BO3@/logs/snap/%s/mem.bin'%sn,'rb'); m=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
    def r(a,n=4): o=a-0x10000+72 if a<0x30000000 else a-0x30000000+52232288; return m[o:o+n]
    u=lambda a: struct.unpack('>I',r(a))[0]
    fb=u(0xe0be58); pool=u(fb+0xca508); rec=fb+0xda2d0+1872*u(0x1b7e510+388)+128
    for t in range(23,29):
        b=u(rec+48*t); e=u(rec+48*t+20); 
        if not (0x30000000<=b<0x39f00000): print(sn,t,hex(b)); continue
        st=[]; a=b; seen={}; order=[]; nd=0; n=0; lim=60000
        while n<lim:
            w=u(a); n+=1
            if w&0xe0000003==0x20000000: a=0x30000000+(w&0x1ffffffc); continue
            if w&3==2: st.append(a+4); a=0x30000000+(w&0x1ffffffc); continue
            if w==0x20000:
                if not st: break
                a=st.pop(); continue
            if w&3==1: break
            c=w>>18&0x7ff; k=w&0xfffc; inc=not w&0x40000000
            for i in range(c):
                q=k+(4*i if inc else 0); v=u(a+4+4*i)
                if q in M:
                    if seen.get(q)!=v: order.append((nd,M[q],'%x'%v))
                    seen[q]=v
                if q==0x1808 and v: nd+=1
            a+=4+4*c
        print(sn,'list',t,'1fc0' if 0x1fc0 in seen else 'no 1fc0','base',seen.get(0x1738),seen.get(0x173c),'words',n,'draws in the first piece',nd,'|',' ; '.join('%d %s=%s'%x for x in order[:40]))
