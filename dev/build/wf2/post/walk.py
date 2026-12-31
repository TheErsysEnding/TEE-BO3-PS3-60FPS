"""walk.py FX13|CC8|FZ4 seconds [regs]: random changes that keep the calculation (ir.py) with the cost model cyc.py: looks for fewer passes and collects different programs with the same number of passes
-> res/var_<name>.pkl = [(cycles, bytes)], the first is the starting form"""
import sys, time, random, pickle, os; sys.path[:0] = ['@BO3@/build/wf2/post', '@BO3@/src']
import ir, cyc, forms13; from fx import asm, text
def names(L, o={}):
    """tie-break: sum of the registers read in all passes (fewer = safer)"""
    S = []; c = cyc.cost(L, o, S); return c, sum(len(p.names) for _, p in S)
def walk(name, secs, mx, seed=1, keep=24):
    R = random.Random(seed); t = getattr(forms13, name); out = ('R', 0) if name[:2] == 'FZ' else ('H', 0); cube = (1,) if name[:2] == 'CC' else (); mlen = {'FX': 880, 'CC': 448, 'FZ': 320, 'CN': 352}[name[:2]]
    T = {}; P = ir.load(asm(t)); want = ir.sem(P, out, T); cost = lambda q: cyc.cost(cyc.dec(q, cube)); best = c0 = cost(P); cur = P; cc = c0; pool = {ir.save(P): c0}; t0 = time.time(); n = acc = 0; got = [(c0, ir.save(P))]; last = 0; tmp = .35
    while time.time() - t0 < secs:
        q = ir.mutate(cur, R, mx, out, want, T, tries=60); n += 1
        if q is None: continue
        b = ir.save(q)
        if len(b) > mlen: continue
        c = cost(q)
        if c <= cc or R.random() < pow(2.718, -(c - cc) / tmp):
            cur = q; cc = c; acc += 1
            if c < best: best = c; got = [(c, b)]; print('%.0f s: %d passes' % (time.time() - t0, c), flush=True)
            elif c == best and acc - last > 40 and b not in pool: pool[b] = c; got.append((c, b)); last = acc
        if n % 4000 == 0 and cc > best: cur = ir.load(R.choice(got)[1]); cc = best
    print('%s: start %d, best %d cycles, %d tried, %d accepted, %d different ones with the best cost, %.0f s' % (name, c0, best, n, acc, len(got), time.time() - t0)); return got
def far(a, b):
    """how different two programs are: share of neighbouring instruction pairs that are not the same"""
    x, y = [set(zip(text(p), text(p)[1:])) for p in (a, b)]; return 1 - len(x & y) / max(len(x), len(y))
if __name__ == '__main__':
    name = sys.argv[1]; G = walk(name, float(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 4); S = [G[0]]; best = min(c for c, _ in G); G = [g for g in G if g[0] == best]
    random.Random(2).shuffle(G); G = G[:400]
    while len(S) < 24 and G: g = max(G, key=lambda g: min(far(g[1], s[1]) for s in S)); S.append(g); G.remove(g)
    os.makedirs('@BO3@/build/wf2/post/res', exist_ok=True); pickle.dump(S, open('@BO3@/build/wf2/post/res/var_%s.pkl' % name, 'wb')); print(len(S), 'kept')
