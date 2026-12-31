"""grid.py rec...: are the sun maps snapped to whole texels, is the direction always the same?  prints the rows of the matrix as raw words and the translation in texels"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *
S=set()
for rec in sys.argv[1:]:
    m=M(rec); k=-1; seen=set()
    for h in frame_start(m):
        k=-1
        for o in draws(m,(8,),h):
            if isinstance(o,tuple): continue
            if not o.prim: k+=1; seen.discard(k); continue
            if k in seen: continue
            seen.add(k); g=o.G; w=o.C[372:376]; r=tuple(int(x) for x in w[:3].reshape(-1)); t=[f32(int(x)) for x in w[3]]; S.add((k,r))
            print(rec,hex(h),'map',k,'x,y scale/offset',[f32(g[x]) for x in (0xa30,0xa34,0xa20,0xa24)],'viewport %x %x'%(g[0xa00],g[0xa04]) if 0xa00 in g else '', 'translation in texels %.6f %.6f z %.9g w %g'%(t[0]*f32(g[0xa30]),t[1]*f32(g[0xa34]),t[2],t[3]),'c411',[f32(int(x)) for x in o.C[411]])
print(len(S),'different matrices (rows 0..2)')
for k,r in sorted(S): print(k,' '.join('%08x'%x for x in r)); a=np.array([f32(x) for x in r]).reshape(3,4); print(a.tolist())
