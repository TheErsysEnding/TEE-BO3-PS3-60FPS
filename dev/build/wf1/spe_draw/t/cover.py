# every place with a transfer command in the four programs: which library function of spe_lib/linecache.py it belongs to, which hook the tool would set, what is left over
import sys, re; sys.path[:0]=['@BO3@/build/wf1/spe_lib','@BO3@/build/wf1/spe_draw']; import linecache as LC
if not hasattr(LC,'REF'):
    import importlib.util as iu; sp=iu.spec_from_file_location('lcache','@BO3@/build/wf1/spe_lib/linecache.py'); LC=iu.module_from_spec(sp); sp.loader.exec_module(LC)
from dead2 import *
def cover(p, quiet=False):
    b=open(D+'spe/%s.bin'%p,'rb').read(); F,W=LC.find(b); C=LC.callers(W); T,_=load(p); dead,_,_=dead2(p); size={q[0]:q[2] for q in LC.REF}; hook={q[0]:(q[3],q[4]-q[1]) for q in LC.REF if len(q)>3}
    R=[]
    for a,t in T.items():
        if re.match(r'wrch\s+(rch|\$ch|ch)?21,',t) or re.match(r'wrch\s+rch21',t):
            fn=[(n,x) for n,L in F.items() for x in L if x<=a<x+size[n]]; isdead=any(x<=a<y for x,y in dead); reg=t.split(',')[1]; k=a; cmd='?'
            for i in range(60):
                k-=4; u=T.get(k,''); m=re.match(r'(il|ila|ori|ai)\s+%s,(.*)'%reg,u)
                if m: cmd=m[1]+' '+m[2]; break
            R.append((a,cmd,fn,isdead))
    return F,W,C,T,R,hook,size
if __name__=='__main__':
    for p in ('r_draw_lit','r_draw_depth','r_draw_lit_bsp','r_draw_lit_static_model'):
        F,W,C,T,R,hook,size=cover(p); print(p); print('  functions:',' '.join('%s=%s(%d)'%(n,'/'.join('%x'%x for x in L),sum(len(C.get(x,[])) for x in L)) for n,L in F.items() if L))
        for a,cmd,fn,dd in R:
            if not fn or not any(n in hook or n.startswith('get') for n,_ in fn): print('   left over: %x command %s %s %s'%(a,cmd,fn,'DEAD' if dd else ''))
