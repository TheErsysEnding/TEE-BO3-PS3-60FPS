"""hooklook.py list n...: the state at 2f7c (static model loop) for some draws"""
import sys,numpy as np,struct; sys.path.insert(0,'@BO3@/build/wf2/shadow')
t=sys.argv[1]; d=np.fromfile('run/hook%s.bin'%t,'>u4').reshape(-1,1316); print(len(d),'draws')
import collections
for n in [int(x) for x in sys.argv[2:]]:
    r=d[n]; R=r[:512].reshape(128,4); s=r[512:528].reshape(4,4); a=r[528:560].reshape(8,4); b=r[560:592].reshape(8,4); st=r[592:640].reshape(12,4)
    print('--',n); print('regs',{k:'%08x %08x %08x %08x'%tuple(R[k]) for k in (1,5,80,81,82,83,84,85,86,87,88,89)})
    for nm,q in (('surf',s),('xsurface',a),('buffer',b),('stack',st)): print(nm); print('\n'.join('  +%02x '%(16*i)+' '.join('%08x'%x for x in q[i])+'   '+' '.join('%.5g'%f for f in q[i].astype('>u4').tobytes() and np.frombuffer(q[i].astype('>u4').tobytes(),'>f4')) for i in range(len(q))))
