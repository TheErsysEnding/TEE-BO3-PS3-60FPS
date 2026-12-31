"""small.py rec: what is left in the shadow maps behind the short lists? Draws by number of indices: how many, triangles, how many draws give no texel at all (every triangle turned away, outside or between the centres), words of commands per draw"""
import os,sys,collections; os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); sys.path[:0]=['@BO3@/build/wf2/shadow']; rec=sys.argv[1]; sys.argv=['x',rec,'8']; import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): import tricull as TC
from sm import *
m=M(rec); S=collections.defaultdict(lambda: [0,0,0,0,0,0]); B=[3,9,18,36,64,1<<30]
for o in draws(m,(8,9)):
    if isinstance(o,tuple) or not o.prim or o.prim!=5: continue
    I=indices(o); u,inv=np.unique(I,return_inverse=True); W=world(o,u); b=[k for k in range(6) if len(I)<=B[k]-(k==4)][0]; s=S[(o.step,b)]; s[0]+=1; s[1]+=len(I)//3
    if W is None: s[4]+=1; continue
    g=o.G; P=clip(o,W).astype(np.float64); w=P[:,3]; bad=(w<=1e-4)|(P[:,2]>w); w=np.where(w<=1e-4,1e-4,w); X=P[:,0]/w*f32(g[0xa30])+f32(g[0xa20]); Y=P[:,1]/w*f32(g[0xa34])+f32(g[0xa24]); T=inv.reshape(-1,3).astype(np.int64); r=np.zeros(len(T),np.int64); sx,sy=g[0x8c0],g[0x8c4]
    TC.classify(X,Y,bad,T,float(sx&0xffff),float(sy&0xffff),float((sx&0xffff)+(sx>>16)),float((sy&0xffff)+(sy>>16)),1 if g.get(0x183c) else 0,r); k=int((r==0).sum()); s[2]+=k; s[3]+=k==0; s[5]+=skinned(o)
print(rec,'step, indices: draws, triangles, triangles that can give a texel, draws without any texel, unknown, figures')
for k in sorted(S): print('  step %d, %s indices:'%(k[0],['3','up to 9','up to 18','up to 36','up to 63','64 and more'][k[1]]),S[k])
