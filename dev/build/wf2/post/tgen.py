import sys, os; sys.argv=['x']; W='@BO3@/build/wf2/fpload/'; sys.path[:0]=['@BO3@/build/wf2/post','@BO3@/src']
import forms14; from fx import asm, words; import ir
F={n:asm(forms14.DIAG[n]) for n in ('FX13','FX15','FX15A','FX15B','FX15M')}
sys.path[:0]=[W]
for m in ('gen',): pass
import importlib.util
s=importlib.util.spec_from_file_location('gen',W+'gen.py'); gen=importlib.util.module_from_spec(s); s.loader.exec_module(gen)
G=gen.Gen(build=False)
for n,b in F.items():
    i,r,k=G.add(bytes(b),8<<24|0x400); print(n,i,r,k, end=' ')
    if i>=0:
        print('same bytes', G.get(i)==bytes(b), end=' '); L=G.make(i,60,3,8); ok=[x for x in L if x]; T={}; w=ir.sem(ir.load(b),tab=T); bad=0; E={}
        for x in ok:
            try: bad+=ir.sem(ir.load(x[0]),tab=T)!=w
            except Exception as e: bad+=1; E[repr(e)[:80]]=E.get(repr(e)[:80],0)+1
        print(E, len(ok),'variants, wrong by my own check',bad)
G.close()
