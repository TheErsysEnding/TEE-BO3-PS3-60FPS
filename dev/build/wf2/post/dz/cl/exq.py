"""exq.py gen[:kind] name[,name..]  (or file.pkl#n): passes of a finished program by the model (END2 = second model: E chip, F register queue)"""
import sys; sys.path[:0]=['@BO3@/build/wf2/post/dz/cl']; ARGS=sys.argv[1:]; sys.argv=['x']
from dzs import *; import fx
def passes(q,r=9,hd=bytes.fromhex('0f020405ef03005900efff1100000100')):
    seeds({'x':(hd,1,[(0,r,q)])},'e.bin'); t=wsl('cd @BO3_WSL@/build/wf2/post/dz/cl && PASS=1 /tmp/postdz/fxclp e.bin model'); L=fx.text(q); P=[]; i0=0
    for l in t.split('\n'):
        if l.startswith('P '):
            i,R,F,E,ex=map(int,l.split()[1:]); 
            if i<=i0 and P and i0>=len(L): break
            P.append((R,F,E,ex,L[i0:i])); i0=i
            if i>=len(L): break
    m=re.search(r'model ([\d.]+)',t); return P,float(m[1]) if m else None,t
def show(q,r=9):
    P,c,t=passes(q,r); print('cycles %.2f, passes %d'%(c,len(P)))
    for R,F,E,ex,L in P: print('  [E%2d F%2d R%d ex%d] '%(E,F,R,ex)+' | '.join(L))
if __name__=='__main__':
    for a in ARGS:
        if '.pkl' in a: f,_,k=a.partition('#'); z=pickle.load(open(f,'rb'))[int(k or 0)]; print(a,z[:2]); show(z[2],z[1])
    if '.pkl' not in ARGS[0]:
        g,_,k=ARGS[0].partition(':'); F=finished(g,k,2.0 if g[:2]=='dz' else 1.0,ARGS[1].split(',') if len(ARGS)>1 else None)
        for n,((q,r),hd,px) in F.items(): print(n,'%.3f ms per cycle'%(px/12e6)); show(q,r)
