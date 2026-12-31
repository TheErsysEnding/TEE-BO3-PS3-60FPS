import sys; sys.path.insert(0,'@BO3@/build/wf1/spe_fx'); import stack, re
for p in ('mod_a','mod_b','mod_c'):
    L=stack.load(p); ent=set()
    F=None; g=stack.graph
    # entries: everything that is called, and every address given with ila / relative table is not known
    import types
    src=stack.graph.__code__
    L2=dict(L); 
    F=stack.graph({**{0x4000:'bi $0'},**L2}); M={}
    D=sorted(((stack.depth(F,f,(),M),f) for f in F),key=lambda z:-z[0][0])[:4]
    for d,f in D: print(p,'%x'%f,'depth',d[0],' '.join('%x:%d'%(x,F[x][0]) if x in F else str(x) for x in d[1])[:900])
    print('   recursion direct',['%x:%d'%(f,F[f][0]) for f in F if any(c==f for c,_ in F[f][1])],'indirect',' '.join('%x(%s)'%(f,','.join('%x'%a for a in q[2])) for f,q in sorted(F.items()) if q[2])[:700])
