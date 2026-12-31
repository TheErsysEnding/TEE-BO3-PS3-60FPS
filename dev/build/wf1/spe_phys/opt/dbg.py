import sys; sys.path.insert(0,'..')
from spuopt import *; from lst import image; import check as C
K={'phys':(0x15940,(0x15940,0x15cb0)),'coll':(0x12b30,(0x12b30,0x13230))}
def setup(k,**o):
    te,rom=K[k]; p=Prog(image(k),text_end=te).analyse(); path=np.fromfile('../path_%s.bin'%k,np.uint16); s=sel.choose(p,path,**o); return p,s,rom
if __name__=='__main__':
    p,s,rom=setup('phys'); 
    ol=C.original
    for h in [int(x,16) for x in sys.argv[1:]]:
        t=[t for t in s.T if t.head==h][0]; b=build(p,t.pcs,t.endpc,t.cnt,rom)
        print('%x: ir frames escaped'%h, b.escaped, 'nframe', b.nframe)
        T=C.Tab(); S=T.sym('in',1,0); M=C.Mem(S,rom,p); M.esc=set(); M.taint={}; M.oldflags={}
        exp,ne=C.original(p,T,M,b.pcs,b.endpc); print('  checker escaped',ne, 'ways out', len(exp), 'ir exits', len(b.exits))
        for e in exp[:12]: print('   ',e[0],T.k[e[1]] if e[1] else '', '%x'%e[2] if type(e[2]) is int else e[2], 'events', len(e[3].ev))
        for e in b.exits[:12]: q=b.N[e]; print('   ir',q.op,'to','%x'%q.to if q.to is not None else q.dyn,'pc %x'%q.pc)
