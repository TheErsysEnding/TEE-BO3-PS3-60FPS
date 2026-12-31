"""dis.py prog from to [from to ...]: SPE disassembly short form; dis.py prog calls addr ...: who jumps there"""
import re,sys
F={'depth':'r_draw_depth.txt','lit':'r_draw_lit.txt','bsp':'../wf2/mem/r_draw_lit_bsp.txt','stat':'../wf2/mem/r_draw_lit_static_model.txt'}
def load(p):
    L={}
    for q in open('@BO3@/build/spe/'+F[p]).read().split('\n'):
        m=re.match(r'\s*([0-9a-f]+):\s+((?:[0-9a-f]{2} ){4})\s*(.*)',q)
        if m: L[int(m.group(1),16)]=(m.group(3).replace('\t',' ').split('#')[0].strip(),m.group(2).replace(' ',''))
    return L
if __name__=='__main__':
    L=load(sys.argv[1])
    if sys.argv[2]=='calls':
        for t in sys.argv[3:]:
            t=int(t,16); print('%x'%t,[('%x'%a,s[0].split()[0]) for a,s in L.items() if s[0].startswith(('br','bi')) and re.search(r'0x%x\b'%t,s[0])])
    else:
        A=[int(x,16) for x in sys.argv[2:]]
        for a,b in zip(A[::2],A[1::2]):
            print('== %x'%a); T=['%x %s'%(x,L[x][0]) for x in range(a,b,4) if x in L]
            for i in range(0,len(T),3): print(''.join('%-46s'%t for t in T[i:i+3]).rstrip())
