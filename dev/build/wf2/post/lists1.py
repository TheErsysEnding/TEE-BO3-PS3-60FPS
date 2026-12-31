"""lists1.py [snap]: the surface lists of a snapshot with whole memory (r20, fire): view, index, count, materials"""
import sys; sys.path[:0]=['@BO3@/build/wf2/post','@BO3@/src']
from pool2 import *
TAB=0x1975580
def lists(vp): T=u(vp+1904); return [u(T+48*i,12) for i in range(24)]
if __name__=='__main__':
    fd=u(0x195b7f0+6248); 
    for fd in {fd,u(0xe0be58)}:
        vp=u(fd+0xda2cc); print('fd %x view %x'%(fd,vp or 0),'targets',rd(vp+1916,40).hex(' ',4),'input %x lists %x'%(u(vp+1908),u(vp+1904)),'index',u(vp+388),'2180:',rd(vp+2180,1).hex())
        for i,w in enumerate(lists(vp)):
            C=collections.Counter()
            for k in range(min(w[1],3000)):
                h,l=u(w[0]+8*k,2); C[name(u(u(TAB+4*(h&0xfff))) or 0),h&0xfff,l>>16&1]+=1
            print(' list',i,['%x'%x for x in w]); 
            for x,n in C.most_common(4 if i not in (14,15,16,19,20,21,22) else 40): print('        ',n,x)
