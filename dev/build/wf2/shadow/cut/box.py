"""box.py rec: every draw of the lamp maps with its box in the map: is there one that covers x 212..511, y 376..458 in the lamps 2 and 3?"""
import os,sys,collections; os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *
m=M(sys.argv[1]); L=[]; last=None; F=lambda x: np.frombuffer(np.asarray(x).astype('>u4').tobytes(),'>f4').astype(np.float64)
for o in draws(m,(9,)):
    if isinstance(o,tuple): print('  ',o); continue
    if not o.prim: print('clear',hex(o.clear)); continue
    g=o.G; mat=(o.C[372:376].tobytes(),)
    if mat!=last: L.append([]); last=mat; print('lamp',len(L)-1,'target offset %x pitch %x window %x %x scissor %x %x viewport %s'%(g.get(0x214,0),g.get(0x22c,0),g.get(0xa00,0),g.get(0xa04,0),g.get(0x8c0,0),g.get(0x8c4,0),[f32(g[x]) for x in (0xa20,0xa24,0xa30,0xa34)]))
    L[-1].append(o); no=len(L[-1])-1; I=indices(o); n=len(I)//3; s=skinned(o); W=world(o,np.unique(I))
    if W is None: print('   draw',no,'triangles',n,'NO POSITIONS, bones',s,'vp %x'%o.vp); continue
    P=clip(o,W).astype(np.float64); w=P[:,3]; k=w>1; X=P[k,0]/w[k]*256+256; Y=-P[k,1]/w[k]*256+256
    if not k.any(): continue
    b=(X.min(),X.max(),Y.min(),Y.max())
    if len(L) in (3,4) and b[1]>200 and b[0]<520 and b[3]>370 and b[2]<460 : print('   draw',no,'triangles',n,'bones',s,'vp %x'%o.vp,'box x %.0f..%.0f y %.0f..%.0f'%b,'w %.0f..%.0f'%(w[k].min(),w[k].max()))
