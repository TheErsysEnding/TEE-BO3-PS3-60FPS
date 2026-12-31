"""walks.py snap shots: the nodes that real shot rays visit; which simple prefetch rules would have fetched their planes in time"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); ARG = sys.argv[1:]; sys.argv = ['x', ARG[0], '-', ARG[1]]
src = open('@BO3@/build/wf1/r2_rays/shotcost.py', encoding='utf8').read().split('RAYS = ')[0]; exec(src)
cm = m.r32(0xe138d0); nodes = m.r32(cm + 96); nn = m.r32(cm + 92); NB = np.frombuffer(m.read(nodes, 12 * nn), '>i4').reshape(-1, 3).astype(np.int64) if 'np' in globals() else None
import numpy as np, collections
NB = np.frombuffer(m.read(nodes, 12 * nn), '>i4').reshape(-1, 3).astype(np.int64); PL = NB[:, 0]
RAYS = [v for _ in range(N) for v in shot()]; WALK = []; cur = []
def h(mm): cur.append((mm.regs.r[30] - nodes & 0xffffffff) // 12); return 'original'
m.hook(0x59a9f8, py=h)
for v in RAYS: cur = []; one(*v); WALK.append(cur); m.reset()
m.unhook(0x59a9f8); tot = sum(map(len, WALK)); print(len(RAYS), 'rays,', tot, 'nodes; steps:', collections.Counter(b - a for w in WALK for a, b in zip(w, w[1:])).most_common(12))
def rule(name, f, ahead):
    """f(i) = nodes whose plane line is fetched when node i is visited; ahead: at least so many nodes in front counts as in time"""
    ok = late = miss = wasted = 0
    for w in WALK:
        have = {}; used = set()
        for k, i in enumerate(w):
            l = int(PL[i] + 12) >> 7
            if l in used: pass
            elif l in have: ok += k - have[l] >= ahead; late += k - have[l] < ahead
            else: miss += 1
            used.add(l)
            for j in f(i):
                if 0 <= j < nn: have.setdefault(int(PL[j] + 12) >> 7, k)
        wasted += len(set(have) - used)
    n = ok + late + miss; print('%-34s different lines %5.1f per ray: in time %4.1f%%, late %4.1f%%, not at all %4.1f%%; fetched for nothing %.1f per ray' % (name, n / len(WALK), 100 * ok / n, 100 * late / n, 100 * miss / n, wasted / len(WALK)))
kid = lambda i: [int(x) for x in NB[i, 1:] if x >= 0]
for a in (1, 2):
    print('in time = %d nodes earlier' % a)
    rule('nothing', lambda i: [], a); rule('next node', lambda i: [i + 1], a); rule('i+2', lambda i: [i + 2], a); rule('i+3', lambda i: [i + 3], a); rule('i+1..i+3', lambda i: [i + 1, i + 2, i + 3], a); rule('i+2, i+4', lambda i: [i + 2, i + 4], a)
    rule('both children', kid, a); rule('children and their children', lambda i: kid(i) + [y for x in kid(i) for y in kid(x)], a); rule('child 1 and i+2', lambda i: kid(i)[-1:] + [i + 2], a)
    rule('rest of the line of the node', lambda i: range(i + 1, i + 1 + (10 - (nodes + 12 * i) % 128 // 12)), a)
m.close()
