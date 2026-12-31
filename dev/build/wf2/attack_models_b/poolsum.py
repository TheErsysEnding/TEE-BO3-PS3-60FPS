"""poolsum.py: how much of the command pool did the recorded pictures use, and which part belongs to which list (blocks of 16 KB that each list runs through)"""
import sys,struct; sys.dont_write_bytecode=True; sys.path.insert(0,'@BO3@/build/wf2/models'); import snap
def lists(S,fd):
    u=lambda a: S.W(a,1)[0]
    used=u(fd+0xda268); pool=u(fd+0xca508); view=u(fd+0xda2cc); v=u(view+388); W=struct.unpack('>%dI'%(0x3c0000//4),S.rd(pool,0x3c0000)); T={}
    for k in range(39):
        hd=u(fd+0xda2d0+1872*v+128+48*k)
        if not (pool<=hd<pool+0x3c0000): continue
        a=hd+0x80-pool; B={hd-pool>>14}; m=0; n=0
        while m<400000 and 0<=a<0x3c0000:
            w=W[a>>2]; m+=1
            if w>>29==1 and not w&3:
                t=0x30000000+(w&0x1ffffffc)-pool
                if t==a: a+=4; continue
                if not 0<=t<0x3c0000 or hd-pool<=t<hd-pool+128: break
                a=t; B.add(a>>14); continue
            if w&3==2 or w==0x20000 or not w: a+=4; n+=1; continue
            c=w>>18&0x7ff; a+=4+4*c; n+=1+c; B.add(a-4>>14)
        T[k]=(sorted(B),n)
    return used,pool,view,v,T
if __name__=='__main__':
    for n in ('r20','fire'):
        S=snap.Snap(n)
        for fd in (0x1a8ac80,0x1997400):
            used,pool,view,v,T=lists(S,fd); allb=set()
            print(n,'fd %x pool %x used %x (%d KB) view %x index %d'%(fd,pool,used,used>>10,view,v)); 
            print('   blocks of 16 KB (words) per list:',' '.join('%d:%d(%d)'%(k,len(b),w) for k,(b,w) in T.items()))
            for k,(b,w) in T.items(): allb|=set(b)
            print('   blocks of all lists %d = %x, highest %x'%(len(allb),len(allb)<<14,max(allb)+1<<14), 'not in a list:',' '.join('%x'%(x<<14) for x in range(used>>14) if x not in allb))
