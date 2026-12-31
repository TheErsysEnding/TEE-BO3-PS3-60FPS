import sys, os; sys.argv=['x']; W='@BO3@/build/wf2/fpload/'; sys.path[:0]=['@BO3@/build/wf2/post','@BO3@/src']
import forms14, ir, numtest, numpy as np, pbsets; from fx import asm, words, text
import importlib.util
s=importlib.util.spec_from_file_location('gen',W+'gen.py'); gen=importlib.util.module_from_spec(s); s.loader.exec_module(gen)
G=gen.Gen(build=False); b=asm(forms14.FX13); i,r,k=G.add(bytes(b),8<<24|0x400); L=[x for x in G.make(i,400,3,8) if x]; T={}; w=ir.sem(ir.load(b),tab=T); O=ir.load(b); n=0; kinds={}
for x in L:
    P=ir.load(x[0])
    P=[q for q in P if ir.OP[q.op] not in ('FENCT','FENCB')]
    try: ok=ir.sem(P,tab=T)==w; e='same' if ok else 'different'
    except Exception as ex: e=str(ex)
    if e!='same':
        R=np.random.default_rng(5); N=20000; d=0
        for rnd in range(4): inp,make=numtest.edge(N,R,rnd%4); a=numtest.run(O,inp,make(),N,0); c=numtest.run(P,inp,make(),N,0); d+=int((np.abs(a-c).max(0)>0).sum())
        kinds[e,d>0]=kinds.get((e,d>0),0)+1
        if n<1: n+=1; print('\n'.join(text(ir.save(P)))); print(e,'numbers different',d)
    else: kinds[e,None]=kinds.get((e,None),0)+1
print(len(L),kinds); G.close()
