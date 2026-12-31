"""twin.py rec: the shadow lists of the two picture buffers (two successive pictures) word by word: what differs"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *; import hashlib
m=M(sys.argv[1])
def heads():
    """list heads: chunk start with word0 = jump to +80 (or itself), word5 = jump; found by the frame data pointer in word 2"""
    H=[]
    for b in range(0x38000000,0x39300000,0x100):
        w=m.arr(b,8,'>u4')
        if w is None: continue
        if int(w[0])>>29==1 and (int(w[0])&0x1ffffffc)-(b-0x30000000) in (0,0x80) and int(w[5])>>29==1 and (int(w[0])&3)==0: H.append((b,[hex(int(x)) for x in w]))
    return H
def words(b):
    O=[]; J=0
    a=b+0x80; n=0
    while n<200000:
        n+=1; w=m.u(a)
        if w is None: return O,J,'missing %x'%a
        if w&0xe0000003==0x20000000:
            t=m.base+(w&0x1ffffffc)
            if t==b+0x14: return O,J,'end'
            if t==a: return O,J,'waits %x'%a
            J+=1; a=t; continue
        c=w>>18&0x7ff if w&3==0 else 0
        O.append((a,w)); a+=4
        for i in range(c): O.append((a,m.u(a))); a+=4
    return O,J,'long'
if __name__=='__main__':
    H=heads(); print(len(H),'heads')
    for b,w in H[:60]: O,J,e=words(b); print('%x'%b,w[:6],len(O),'words',J,'jumps',e,hashlib.md5(b''.join(struct.pack('>I',x[1]) for x in O)).hexdigest()[:8])
