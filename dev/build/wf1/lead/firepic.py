import sys, json, time; sys.path.insert(0, '@BO3@/build/wf1/replay'); from run_sv import *
import real; real.SNAP = '@BO3@/logs/snap/' + sys.argv[1]; t=time.time()
m = mainthread(ms=25); seen = []; quiet(m, seen); m.write(0x1238f8c, b'\0'); m.skipjobs(); m.hook(0x5d7610, ret=1); m.option('tbstep', 0)
print('ready %.1f'%(time.time()-t), flush=True)
r = m.call(0x1e4de4, limit=int(float(sys.argv[2])), check=False); print(r.n, r.stop, m.where(r)[:600]); print('%.1f s'%(time.time()-t)); print(seen[:20], len(seen))
