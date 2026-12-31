"""lst.py template [gen]: listing of the old template and of the new one"""
from lib import *; import fpdis, importlib
T=templates(); t=sys.argv[1]; q=T[t]; print('OLD',t,'constants',[(i,P) for i,_,P in q.con] if len(q.con[0])==3 else q.con)
for l in fpdis.dec(q.prog)[0]: print('  ',l)
if len(sys.argv)>2:
    g=importlib.import_module(sys.argv[2]); p,c=g.assemble(t); print('NEW')
    for l in fpdis.dec(p)[0]: print('  ',l)
