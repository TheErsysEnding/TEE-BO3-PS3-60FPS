# who holds an address of a local store range? refs.py prog lo hi: constants (ila, lqa, lqr ...) and data words inside [lo, hi)
import sys; sys.path.insert(0,'@BO3@/build/wf1/spe_draw'); from dead2 import *
def refs(p,lo,hi):
    T,b=load(p); R=[]
    for a,t in sorted(T.items()):
        m=re.search(r'\b(ila|lqr|stqr|lqa|stqa|hbra?|hbrr)\s+(?:r\d+,)?(0x[0-9a-f]+|\d+)$',t)
        if m and lo<=int(m[2],0)<hi: R.append('%x:%s'%(a,t.replace('\t',' ')))
    for i in range(0,len(b)-3,4):
        v=struct.unpack_from('>I',b,i)[0]
        if lo<=v<hi: R.append('data %x=%x'%(0x4000+i,v))
    return R
if __name__=='__main__':
    p=sys.argv[1]; lo,hi=int(sys.argv[2],16),int(sys.argv[3],16)
    for x in refs(p,lo,hi): print(x)
