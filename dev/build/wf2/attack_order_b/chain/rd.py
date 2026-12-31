"""rd.py: reads all draws of a recorded picture with their state: registers G, constants C, report written after the draw (rep), condition in front of the draw (cond).
load(rec) -> list of D objects (cached as a pickle beside this file); rec = frame1, frame2, hf0 ...   Uses the reader of the shadow agent (sm.py) for the memory."""
import sys, struct, pickle, os, numpy as np
sys.path.insert(0, '@BO3@/build/wf2/shadow'); import sm
H = '@BO3@/build/wf2/order/'
class D: pass
KEEP = {0x181c, 0x1820, 0x1738, 0xa6c, 0xa70, 0xa74, 0x328, 0x330, 0x334, 0x338, 0x324, 0x1830, 0x183c, 0x8e4, 0x1d60, 0x310, 0x304, 0xa68, 0x1ea4, 0x1ea8, 0x1eac, 0x1d84, 0x210, 0x214, 0x1ff0, 0x1ff4, 0x394, 0x398, 0xa28, 0xa38, 0x33c, 0x340, 0x344, 0x32c} | set(range(0x1680, 0x16c0, 4)) | set(range(0x1740, 0x1780, 4))
def draws(m, start=None):
    if start is None:
        best = None
        for h in sm.frame_start(m):
            n = sum(1 for x in sm.walk(m, h))
            if best is None or n > best[0]: best = (n, h)
        start = best[1]
    base, slot, ng = m.h[14], m.h[15], len(sm.NAMES); st = []; G = {}; C = np.zeros((512, 4), np.uint32); cc = None; ld = 0; O = []; cur = None; vp = 0; lastcall = 0; k_ = {}; cond = None; order = []; w0 = 0; words = 0; pend = None
    for a, me, V in sm.walk(m, start):
        if isinstance(me, str): O.append((a, me)); break
        if me == 0x20001: lastcall = V[0]; words += 1; continue
        ni = me >> 16; me &= 0xffff; words += len(V) + 1
        if me == 0x1800:
            k = (V[0] >> 4 & 0xfffff) - base - slot * 2 * ng
            if 0 <= k < 2 * ng:
                if k & 1:
                    if st and st[-1] == k >> 1: st.pop()
                    if k in (1, 3): break
                else: st.append(k >> 1)
            elif O and st and O[-1].step == st[-1]: O[-1].rep.append((V[0], O[-1].nrs))
            continue
        if me == 0x1efc:
            p = V[0]; C.reshape(-1)[4 * p:4 * p + len(V) - 1] = V[1:]; cc = None; ld = 4 * p + len(V) - 1; continue
        for i, v in enumerate(V):
            x = me if ni else me + 4 * i
            if x == 0x1808:
                if v: cur = D(); cur.prim = v; cur.R = []; cur.idx = True; cur.addr = a
                elif cur is not None:
                    if cc is None: cc = C.copy()
                    s = st[-1] if st else -1; cur.G = {q: G[q] for q in KEEP if q in G}; cur.C = cc; cur.vp = vp; cur.step = s; cur.no = k_.get(s, 0); k_[s] = cur.no + 1; cur.cond = cond; cur.rep = []; cur.nrs = 0; cur.words = words - w0; w0 = words; O.append(cur); cur = None
            elif x == 0x1824: cur.R.append((v & 0xffffff, (v >> 24) + 1))
            elif x == 0x1814: cur.R.append((v & 0xffffff, (v >> 24) + 1)); cur.idx = False
            elif x == 0x1e98: cond = v if v >> 24 == 2 else None
            elif x == 0x17c8:
                if O: O[-1].nrs += 1
            elif 0x1f00 <= x < 0x1f80: C.reshape(-1)[ld % 2048] = v; ld += 1; cc = None
            elif 0xb80 <= x < 0xc00: vp = lastcall if lastcall else vp
            else: G[x] = v
    return O
def load(rec, again=False):
    f = H + rec + '_rd.pkl'; m = sm.M(rec)
    if os.path.exists(f) and not again: O = pickle.load(open(f, 'rb'))
    else:
        O = draws(m); U = {}
        for d in O:
            if isinstance(d, D): b = d.C.tobytes(); d.C = U.setdefault(b, d.C)
        pickle.dump(O, open(f, 'wb'), 4)
    for d in O:
        if isinstance(d, D): d.m = m
    return m, O
if __name__ == '__main__':
    import collections; m, O = load(sys.argv[1], True); print(len(O)); print(collections.Counter(d.step for d in O if isinstance(d, D)))
