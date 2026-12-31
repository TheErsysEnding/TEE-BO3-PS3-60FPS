"""look1.py snap: every question 'which bones does this ray need' (look in the pose part) in one server frame, one main picture and one crosshair ray: kinds, masks, objects; how often would the table hit"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); snap = sys.argv[1]; from cap import *
LOOK = 0xd210ec
def key(m, o):
    w = m.r32(o, 40); n = w[38] >> 8 & 255; bones = w[38] >> 16; ml = m.r32(w[2], n) if n > 1 else (m.r32(w[2]),); at = m.read(w[2] + 4 * n, 2 * n)
    return (n, bones, w[32] >> 16, w[33], w[3:6], ml, at)
def slot(k):
    n, b, d, off, hide, ml, at = k; h = sum(hide) & 0xffffffff
    for x in ml: h = ((h << 3 | h >> 29) + x) & 0xffffffff
    return (h * 0x85ebca6b & 0xffffffff) >> 16 & 63
def rec(m, who, call=None):
    L = []
    def f(mm): o, mask = mm.regs.r[3] & 0xffffffff, mm.regs.r[4] & 0xffffffff; L.append((o, mask, key(mm, o), mm.fn((mm.chain(mm.regs) + [0, 0, 0])[2]))); return 'original'
    m.hook(LOOK, py=f, args=0)
    r = run(m, who) if not call else m.call(*call, check=False); m.unhook(LOOK); m.reset(); print(who, m.where(r)[:60], len(L), 'questions'); return L
def show(L, t):
    K = collections.Counter(k for o, mk, k, c in L); print('%s: %d questions, %d objects, %d kinds, %d (kind, mask), %d (object, mask)' % (t, len(L), len({x[0] for x in L}), len(K), len({(k, mk) for o, mk, k, c in L}), len({(o, mk) for o, mk, k, c in L})))
    S = collections.defaultdict(set)
    for k in K: S[slot(k)].add(k)
    print('   kinds that share a place:', sorted([len(v) for v in S.values()], reverse=True)[:12]); M = collections.Counter(mk for o, mk, k, c in L); print('   masks', {'%x' % a: b for a, b in M.items()})
    G = collections.defaultdict(set); [G[k].add(mk) for o, mk, k, c in L if mk]; print('   geometry masks per kind', sorted([len(v) for v in G.values()], reverse=True)[:12])
def sim(L, NE=64, NG=3, ways=1, rounds=3):
    T = {}; hit = n = 0; age = 0
    for r in range(rounds):
        for o, mk, k, c in L:
            s = slot(k) % NE if NE <= 64 else hash(k) % NE; S = T.setdefault(s // ways, []); age += 1; e = next((x for x in S if x[0] == k), None); ok = False
            if e: ok = (mk in e[1]) if mk else e[2]; e[3] = age
            else:
                if len(S) >= ways: S.remove(min(S, key=lambda x: x[3]))
                e = [k, [], False, age]; S.append(e)
            if not ok:
                if mk: e[1].append(mk); e[1][:] = e[1][-NG:]
                else: e[2] = True
            if r: n += 1; hit += ok
    return 100 * hit / max(1, n)
if __name__ == '__main__':
    A = []
    m = rig(snap, 'server'); own(m); L = rec(m, 'server'); show(L, 'server'); A += L; m.close()
    m = rig(snap, 'main'); own(m); L = rec(m, 'main'); show(L, 'main'); A += L; L = rec(m, 'crosshair', (0xd5d68, 0)); show(L, 'crosshair'); A += L; m.close()
    show(A, 'all'); 
    for NE, NG, w in ((64, 3, 1), (64, 3, 2), (64, 3, 4), (64, 6, 1), (64, 6, 4), (128, 3, 1), (32, 6, 4)): print('   table %d places, %d masks, %d ways: %.1f %% hits after the first round' % (NE, NG, w, sim(A, NE, NG, w)))
