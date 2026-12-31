import sys; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *; import collections
np.set_printoptions(suppress=True,precision=5,linewidth=200); m=M('frame1')
for st in (12,8,11,17):
    O=[o for o in draws(m,(st,)) if not isinstance(o,tuple) and o.prim]; C=collections.Counter()
    for o in O:
        c=np.frombuffer(o.C.astype('>u4').tobytes(),'>f4').reshape(512,4); C[(tuple(np.round(vpm(o).ravel(),5)),)]+=1
    print('step',st,len(O)); 
    for k,v in C.most_common(3): print(v,np.array(k[0]).reshape(4,4))
    for o in O[:3]+O[1000:1002]: c=np.frombuffer(o.C.astype('>u4').tobytes(),'>f4').reshape(512,4); print('  vp %x'%o.vp,'c376..379',c[376:380].tolist(),'c392',c[392].tolist())
