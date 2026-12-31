"""lib.py: common helpers of the models folder: draws of a recorded picture with their state (reader of the agents order / shadow), the tables of the simulator"""
import sys, collections, struct, numpy as np
sys.dont_write_bytecode = True
sys.path[:0] = ['@BO3@/build/wf2/order', '@BO3@/build/wf2/shadow', '@BO3@/build/wf2/sim']
import rd, sm, __main__
__main__.D = rd.D
H = '@BO3@/build/wf2/models/v2/'; SIM = '@BO3@/build/wf2/sim/'
f32 = sm.f32
def load(rec, step=None):
    m, O = rd.load(rec); L = [d for d in O if isinstance(d, rd.D) and (step is None or d.step in (step if isinstance(step, (tuple, list, set)) else (step,)))]; return m, L
def stat(rec):
    import simtool; T = simtool.stat(SIM + {'frame1': 'stat_frame1', 'frame2': 'stat', 'frame3': 'stat3'}[rec]); return {(t['step'], t['draw']): t for t in T}
def join(rec, step=None):
    m, L = load(rec, step); T = stat(rec)
    for d in L: d.t = T.get((d.step, d.no)); d.n = sum(c for f, c in d.R)
    return m, L
def cf(d): return np.frombuffer(d.C.astype('>u4').tobytes(), '>f4').reshape(512, 4).astype(np.float64)
