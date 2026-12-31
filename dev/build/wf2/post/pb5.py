"""pb5.py: the running game looks BY ITSELF for the fastest order and register use of our edge smoothing and colour correction (hill climbing with the real chip as judge, no model).
Every variant is proved on the PC, before it is sent, to calculate the same operations on the same numbers (ir.sem), so the picture stays right all the time.
Paused horde scene, version 19 or 20, parts fixp / cube off (like pb.py, place d40000).
  python build/wf2/post/pb5.py SECONDS [seed]     result res/search2.json (all programs with their times, saved every 30 s) and res/search2.txt
Every program is filled up so that the last instruction of the place (with its end mark) never changes: the chip always finds an end, also when it reads while the PPE is writing."""
import sys, json, os, random, time; AR = sys.argv[1:]; sys.path[:0] = ['@BO3@/build/wf2/post', '@BO3@/src']; sys.argv = ['x']
import pb, pbsets, forms14; from pbsets import FX, CC, LEN; from fx import asm, words, text; from ir import load, save, sem, mutate, regs
H = pb.H; NM = {FX: 'edge smoothing', CC: 'colour correction'}; MX = {FX: 8, CC: 3}; OUT = ('H', 0); LAST = {a: bytes(pbsets.orig(a, LEN[a])[-16:]) for a in NM}
for a in NM: assert words(bytes(pbsets.orig(a, LEN[a])))[1] == LEN[a]          # the last 16 bytes of the place are the game's last instruction
def blocks(V, P, rep=0):
    """like pb.blocks, with the stub pb5.S; rep = address of the time stamp behind the edge smoothing (0 = the exchange does not wait)"""
    import struct, cload; from pb import AT, TAB; b, y = cload.build([H + 'pb5.S'], AT, (), 'postpb5'); assert len(b) <= 0x400, len(b)
    o, _ = blocks0(V, P); b = bytearray(b.ljust(0x400, b'\0')); struct.pack_into('>III', b, y['pb_tab'] - AT, TAB, P, rep); return bytes(b) + o[0x400:], y
blocks0 = pb.blocks
class Bench(pb.Bench):
    def go(s, V): pb.blocks = lambda V, P: blocks(V, P, 0 if os.environ.get('PBFAKE') else s.rep + 16 * (P + 2 * 14 + 1) + 4); super().go(V)
def fill(a, b): assert len(b) <= LEN[a] - 16, len(b); return a, b.ljust(LEN[a] - 16, b'\0') + LAST[a]
def seeds():
    o = {a: [] for a in NM}
    for a, S in ((FX, pbsets.FXS()), (CC, pbsets.CCS())):
        for n, t in S.items():
            b = asm(t) if isinstance(t, str) else bytes(t); b = b[:words(b)[1]]
            if len(b) <= LEN[a] - 16 and ('FX13' in n or 'CC8' in n): o[a].append((n, b))
    for n in ('FX15M', 'FX15B', 'FX15A', 'FX15'): o[FX].insert(1, (n, asm(forms14.DIAG[n])))          # without condition codes, exactly the same numbers (forms14.py)
    return o
def main(secs, seed):
    R = random.Random(seed); T = {}; pool = {}; seen = {}; LOG = []; t0 = time.time(); ms = lambda e: sum(e['v']) / len(e['v']) if e['v'] else 9.; hd = []
    for a, L in seeds().items():
        pool[a] = []
        for n, b in L: p = load(b); assert text(save(p)) == text(b) and regs(p) <= 8, n; pool[a].append({'fam': n, 'p': p, 'b': b, 'want': sem(p, OUT, T), 'v': []}); seen[a, b] = 1
        assert len({e['want'] for e in pool[a] if e['fam'][:4] != 'FX15'}) == 1, 'the start programs of %s are not the same calculation' % NM[a]
    B = Bench()
    def out(): os.makedirs(H + 'res', exist_ok=True); json.dump({'parts': DG, 'log': [[('%x' % a), b.hex(), t] for a, b, t in LOG], 'registers': REG, 'heads': [[x, d.hex()] for x, d in hd]}, open(H + 'res/search2.json', 'w', newline='\n'))
    def run(L, reps=1, wait=130):
        for j in range(0, len(L), 60):
            Q = L[j:j + 60]; V = pb.make([], [(str(i), [fill(a, e['b']) for a, e in x.items()] + hd) for i, x in enumerate(Q)]); B.go(V)
            for r in range(reps):
                N = list(range(1, len(V))) if r % 2 == 0 else list(range(1, len(V)))[::-1]
                for i, (p, st) in zip(N, B.measure(N, wait, (12, 14, 15), 8)):
                    z = pb.three(p, st)
                    for a, e in Q[i - 1].items():
                        if z[a]: e['v'].append(z[a]); LOG.append((a, e['b'], round(z[a], 4)))
    def registers(E, reps):
        """time of the programs E = {place: entry} with other numbers of declared registers -> {place: {number: ms}}"""
        W = [n for n in (4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16, 18, 20, 24, 28, 32)]; V = pb.make([], [(str(n), [fill(a, e['b']) for a, e in E.items()] + [pbsets.head(a, max(n - (0 if a == FX else 2), regs(load(e['b'])))) for a, e in E.items()]) for n in W]); B.go(V); Z = {a: {} for a in E}
        for r in range(reps):
            N = list(range(1, len(V))) if r % 2 == 0 else list(range(1, len(V)))[::-1]
            for i, (p, st) in zip(N, B.measure(N, 160, (12, 14, 15), 8)):
                z = pb.three(p, st); [Z[a].setdefault(max(W[i - 1] - (0 if a == FX else 2), regs(load(E[a]['b']))), []).append(z[a]) for a in E if z[a]]
        Z = {a: {n: round(sum(v) / len(v), 4) for n, v in x.items()} for a, x in Z.items()}
        for a in Z: print('%s, declared registers -> ms: ' % NM[a] + '  '.join('%d: %.4f' % x for x in sorted(Z[a].items())))
        REG.append({'%x' % a: x for a, x in Z.items()}); return Z
    REG = []; DG = {}
    try:
        Z = registers({a: pool[a][0] for a in pool}, 3); hd = []
        for a in pool: n = max(min(Z[a], key=lambda n: (round(Z[a][n] / .004), n)), max(regs(e['p']) for e in pool[a])); hd.append(pbsets.head(a, n)); MX[a] = max(min(n, 8), max(regs(e['p']) for e in pool[a])); print('%s: searched with %d declared registers' % (NM[a], n))
        # what do the condition codes and the picture reads of the edge smoothing cost?  (pictures wrong for a second)
        G = [{FX: {'b': asm(t), 'v': [], 'n': n}} for n, t in forms14.DIAG.items()]; run(G, 3); L = LOG[:]; LOG.clear(); DG.update({g[FX]['n']: [round(v, 4) for v in g[FX]['v']] for g in G}); print('parts of the edge smoothing: ' + ', '.join('%s %.4f' % (n, sum(v) / max(1, len(v))) for n, v in DG.items()))
        n = max(len(v) for v in pool.values()); run([{a: v[i] for a, v in pool.items() if i < len(v)} for i in range(n)], 2); start = {a: ms(pool[a][0]) for a in pool}
        print('start: ' + ', '.join('%s: "%s" %.4f ms, best order %.4f' % (NM[a], pool[a][0]['fam'], start[a], min(ms(e) for e in pool[a])) for a in pool)); ev = 0; last = time.time()
        while time.time() - t0 < secs:
            C = {}
            for a in pool:
                S = sorted(pool[a], key=ms); C[a] = [dict(x, v=[], again=x) for x in S[:3]]; f = 0
                while len(C[a]) < 60 and f < 400:
                    f += 1; e = S[min(len(S) - 1, int(R.expovariate(.3)))]; q = mutate(e['p'], R, MX[a], OUT, e['want'], T, tries=60, moves=R.choice((1, 1, 2, 3, 5, 8))); b = save(q) if q else None
                    if b is None or (a, b) in seen or len(b) > LEN[a] - 16: continue
                    seen[a, b] = 1; C[a].append({'fam': e['fam'], 'p': q, 'b': b, 'want': e['want'], 'v': []})
            run([{a: C[a][i] for a in C if i < len(C[a])} for i in range(max(len(v) for v in C.values()))]); ev += 57
            for a in pool:
                for e in C[a]:
                    if 'again' in e: e['again']['v'] += e['v']
                    elif e['v']: pool[a].append(e)
                pool[a] = sorted(pool[a], key=ms)[:30]
            if time.time() - last > 30 or AR[-1:] == ['v']: last = time.time(); out(); print('%4.0f s, %d tried: ' % (time.time() - t0, ev) + ', '.join('%s %.4f' % (NM[a], ms(pool[a][0])) for a in pool))
        registers({a: pool[a][0] for a in pool}, 3); F = {a: [dict(e, v=[]) for e in pool[a][:15]] for a in pool}; [F[a].insert(0, {'fam': 'start', 'b': seeds()[a][0][1], 'v': []}) for a in F]; run([{a: F[a][i] for a in F if i < len(F[a])} for i in range(16)], 6, 200); out(); O = [time.strftime('%d.%m. %H:%M') + ' heads ' + ' '.join('%x %s' % (x, d.hex()) for x, d in hd) + ', %d variants of each program, %.0f s' % (ev, time.time() - t0)]
        for a in F:
            O.append('== %s: start program %.4f ms' % (NM[a], ms(F[a][0]))); S = sorted(F[a][1:], key=ms)
            for e in S[:6]: O.append('   %.4f ms  %+.4f  (%.2f cycles less per pixel)  from %s' % (ms(e), ms(e) - ms(F[a][0]), (ms(F[a][0]) - ms(e)) / .0576, e['fam']))
            O += ['      ' + x for x in text(S[0]['b'])]
        print('\n'.join(O)); open(H + 'res/search2.txt', 'a', newline='\n').write('\n'.join(O) + '\n')
    finally: B.close()
if __name__ == '__main__': main(float(AR[0]) if AR else 240, int(AR[1]) if len(AR) > 1 and AR[1].isdigit() else 1)
