"""short.py gen template [-v]: which instructions of a new template have the 4 byte form, which stand with 16 bytes"""
from lib import *; import importlib, tpl, fpdis
g=importlib.import_module(sys.argv[1])
for t in sys.argv[2].split(','):
    p,c=g.assemble(t); m=bytearray(p)
    for P in c.values():
        for a in P: m[16*a:16*a+16]=bytes(16)
    L=tpl.instrs(bytes(m)); T=fpdis.dec(p)[0]; raw=0
    for (q,w,k),l in zip(L,T):
        e=tpl.encode((w[0]&~0x10000,)+tuple(w[1:])); raw+=e is None
        if e is None or '-v' in sys.argv: print('  ','long ' if e is None else 'short','+lit' if e and e[1] is not None else '    ',l[:110])
    print(t,len(L),'instructions,',raw,'long ones, packed',len(tpl.pack(bytes(m))))
