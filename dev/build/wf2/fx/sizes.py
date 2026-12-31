"""packed size of the effect templates and which 4 byte codes exist"""
from fxlib import *
import tpl
T=templates()
S=snap()
for x in assets(S):
    n=x['name'].split('#')[-1]
    if n in T and 'effect_simple' in x['name']:
        t=T[n]; p=tpl.pack(t.prog); print(n,'quads',len(t.prog)//16,'packed program',len(p),'template bytes',len(t.write()) if hasattr(t,'write') else '', 'entry',{k:(hex(v) if isinstance(v,int) else v) for k,v in x.items() if k!='name'},'regs',t.regs,'mask %x'%t.mask,'con',[(c,len(P)) for c,d,P in t.con])
print([a for a in dir(T['84eaf22a']) if not a.startswith('__')])
