import sys, json, numpy as np, collections
sys.path.insert(0,'@BO3@/build/wf2/attack_order_b/chain'); from rd import *
def f32(a): return np.frombuffer(a.astype('>u4').tobytes(),'>f4').astype(np.float32).reshape(a.shape)
def kind(d,eye):
    M=f32(d.C[376:380]); skin=(d.G.get(0x1740+56,2)>>4&15)>0
    if skin: return 'SKIN'
    if np.allclose(M[:3,:3],np.eye(3),atol=1e-6) and np.allclose(M[3,:3],-eye,atol=.01): return 'BSP'
    return 'SMOD' if d.rep or d.cond is not None else 'MODEL'
if __name__=='__main__':
    rec=sys.argv[1]; js=sys.argv[2]; m,O=load(rec); J=json.load(open(js)); C=J['cols']; T={(d[1],d[2]):dict(zip(C,d)) for d in J['draws']}
    L=[d for d in O if isinstance(d,D) and d.step==12]; eye=-f32(L[0].C[379])[:3]; print('eye',eye)
    for st in [int(x) for x in sys.argv[3].split(',')]:
        L=[d for d in O if isinstance(d,D) and d.step==st]; runs=[];prev=None
        for d in L:
            t=T.get((st,d.no)); k=(kind(d,eye),len(d.rep)>0,d.cond is not None,d.vp,t['blend'],t['state'])
            if st!=12: k=(k[0],k[1],k[2])
            if k!=prev: runs.append([k,d.no]+[0]*10);prev=k
            r=runs[-1]; r[2]+=1; r[3]+=t['skipped']==1; r[4]+=t['idx']; r[5]+=t['vp24'] if not t['skipped'] else 0; r[6]+=t['raster']; r[7]+=t['visible']; r[8]+=t['visible']==0 and not t['skipped']; r[9]+=t['raster']==0 and not t['skipped']; r[10]+=t['vp24'] if t['visible']==0 and not t['skipped'] else 0; r[11]+=d.words
        print('step',st,len(runs),'runs: (type, report, condition..), first, draws, skipped by the chip, idx, vp24 of the drawn, raster, visible, drawn without a visible pixel, drawn without any pixel, vp24 of drawn without visible, words')
        for r in runs[:70]: print(' ',r)
