"""ftimes.py rounds [bind] [selftest]: what does the chip wait for between two pictures?  (only the leading session runs it; the part flip/part_m.json must be loaded and switched on, the scene frozen)
  python ftimes.py 4            all variants four times
  python ftimes.py 4 bind       in addition the variant that does not bind the driver object again (may stop the chip, so do it last of all)
  python ftimes.py 1 selftest   offline: reads the stamps of the recording frame2 instead of the console
Prints for every variant the mean time in micro seconds of every part of the picture change, the gap in front of step 10 (there the game clears the scene) and the distance of two pictures."""
import sys, re, struct, time
NG = 48; W = 0x2c9e340; ST = 0x39d00000 + 16 * 30000
#        name               mode what
V = [('as the game',          0, 0), ('stamps only',        3, 0), ('front: scene',        7, 1), ('inside: scene',      11, 1), ('inside: scene+sun', 11, 7), ('inside: all',       11, 0x7f), ('front: all',         7, 0x7f), ('user: scene',       19, 1), ('user: all',         19, 0x7f), ('prices',             67, 0)]
import os; AT = int(os.environ.get('FLIPAT', 'd3e400'), 16); PL = [(0x3c6680, 0x48673695, 0x48977d81 + AT - 0xd3e400), (0x3c6824, 0x4801ea95, 0x48977c25 + AT - 0xd3e400), (0x3cec20, 0x38800003, 0x4896f871 + AT - 0xd3e400)]      # place, word of the game, call of the part at d3e400
def switch(ask, M, on):
    """sets (on = 1) or takes back the three words with 'code' where 'words' has not done it -> number of words written"""
    L = []
    for p, o, n in PL:
        w = M[p][0]; assert w in (o, n), 'at %x stands %08x' % (p, w)
        if w != (n if on else o): L.append('code %x %08x' % (p, n if on else o))
    if L: print(ask('; '.join(L) + '; wait 300').strip()[-300:])
    return len(L)
if os.environ.get('BUILD', '').endswith('35s') or os.environ.get('FLIP35'): AT = 0xd3f200; PL = [(0x3c6680, 0x48673695, 0x48978b81), (0x3c6824, 0x4801ea95, 0x48978a25), (0x3cec20, 0x48966461, 0x4897069d)]      # FLIP35: the build zm_t35s with part_m35.json (there 3cec20 calls the part far of attack_cond)
RING = [(0, 3), (8, 4)]                                      # marks that are read: first step, number of steps
def parse(t): return {int(q[1], 16): [int(z, 16) for z in q[2].split()] for q in re.finditer(r'([0-9a-f]{8}):((?: [0-9a-f]{8})+)', t)}
def cmds(mode, what, base, rep):
    return 'mark v; w32 %x %x; w32 %x %x; wait 500; ' % (W + 4, what, W, mode) + '; '.join('r32 %x %x' % (rep + 16 * (base + s * 2 * NG + 2 * k), 8 * n) for s in range(4) for k, n in RING) + '; ' + '; '.join('r32 %x 40' % (ST + 256 * p) for p in range(4)) + '; r32 %x a' % W
def times(M, base, rep, mode):
    """-> list of pictures: dictionary of the parts in ms"""
    R = {}
    for s in range(4):
        for k0, n in RING:
            w = M.get(rep + 16 * (base + s * 2 * NG + 2 * k0))
            for z in range(n):
                if w and len(w) >= 8 * n: R[s, k0 + z, 0] = w[8 * z] << 32 | w[8 * z + 1]; R[s, k0 + z, 1] = w[8 * z + 4] << 32 | w[8 * z + 5]
    P = []; e0 = sorted(v for (s, k, e), v in R.items() if k == 0 and e and v); b1 = sorted(v for (s, k, e), v in R.items() if k == 1 and not e and v); out = []
    b8 = sorted(v for (s, k, e), v in R.items() if k == 8 and not e and v); per = [(b - a) / 1e6 for a, b in zip(b8, b8[1:]) if (b - a) / 1e6 < 200]
    gap = [(R[s, 10, 0] - R[s, 9, 1]) / 1e6 for s in range(4) if R.get((s, 10, 0)) and R.get((s, 9, 1)) and 0 < R[s, 10, 0] - R[s, 9, 1] < 5e6]
    tot = []
    for a in e0:
        n = [b for b in b1 if 0 < b - a < 5e6]
        if n: tot.append((n[0] - a) / 1e6)
    for p in range(4):
        w = M.get(ST + 256 * p)
        if not w or len(w) < 64: continue
        t = {k: w[4 * k] << 32 | w[4 * k + 1] for k in range(16)}; ks = ([0, 1, 2, 3, 4, 5, 6] if mode & 64 else []) + ([8] if mode & 1 else []) + ([12, 13] if mode & 2 else []) + ([9, 11] if mode & 1 else [])
        if not ks: continue
        a = [x for x in e0 if 0 <= t[ks[0]] - x < 3e6]; b = [x for x in b1 if 0 <= x - t[ks[-1]] < 3e6]; seq = [a[-1] if a else 0] + [t[k] for k in ks] + [b[0] if b else 0]
        if a and b and all(0 <= y - x < 5e6 for x, y in zip(seq, seq[1:])): out.append({'%s>%s' % (x, y): (v - u) / 1e6 for x, y, u, v in zip(['end'] + ks, ks + ['begin'], seq, seq[1:])})
    return {'total': tot, 'gap10': gap, 'period': per, 'parts': out}
def run(ask, rounds, vs, base, rep):
    D = {v[0]: {'total': [], 'gap10': [], 'period': [], 'parts': []} for v in vs}; last = {}
    for r in range(rounds):
        L = vs if r % 2 == 0 else vs[::-1]
        for j in range(0, len(L), 2):
            G = L[j:j + 2]; a = ask('; '.join(cmds(m, w, base, rep) for _, m, w in G)); B = a.split('mark v')[1:]
            if len(B) != len(G): B = [a] * len(G) if ask.__name__ == 'fake' else B
            for (n, m, w), t in zip(G, B):
                M = parse(t); x = times(M, base, rep, m); [D[n][k].extend(v) for k, v in x.items()]; last[n] = M.get(W)
    mean = lambda v: sum(v) / len(v) if v else float('nan'); b = D[vs[0][0]]; pb = mean([min(b['period'])] if b['period'] else [])
    print('%-19s %8s %8s %9s   parts of the picture change in micro seconds' % ('variant', 'change', 'gap 10', 'picture'))
    for n, m, w in vs:
        d = D[n]; q = {}
        for p in d['parts']:
            for k, v in p.items(): q.setdefault(k, []).append(v)
        print('%-19s %8.1f %8.1f %9.3f   %s' % (n, 1000 * mean(d['total']), 1000 * mean(d['gap10']), mean(d['period']), '  '.join('%s %.1f' % (k, 1000 * mean(v)) for k, v in q.items())), '| work memory', ' '.join('%x' % x for x in last.get(n) or []), flush=True)
    print('k: end = end of the 2D part, 8 in front of the flip command, 12 driver called, 13 its answer, 9 start state done, 11 user command done, begin = first command of the next picture; prices: 0>1 scene all, 1>2 scene depth, 2>3 scene colours, 3>4 one sun map, 4>5 lamp map, 5>6 lamp map depth only')
if __name__ == '__main__':
    A = sys.argv[1:]; vs = V + ([('driver not bound', 35, 0)] if 'bind' in A else []); rounds = int(A[0]); sys.stdout.reconfigure(encoding='utf8', errors='replace')
    if 'selftest' in A:
        sys.path[:0] = ['@BO3@/build/wf2/sim', '@BO3@/build/wf2/shadow']; import recfile; r = recfile.Rec('frame2')
        def fake(t):
            o = ''
            for c in t.split(';'):
                q = c.split()
                if q and q[0] == 'r32':
                    try: b = bytes(r.at(int(q[1], 16), 4 * int(q[2], 16))); o += '%08x:' % int(q[1], 16) + ''.join(' %08x' % x for x in struct.unpack('>%dI' % (len(b) // 4), b)) + '\n'
                    except Exception as e: o += ''
            return o
        run(fake, 1, vs[:1], 7808, 0x39d00000); sys.exit()
    sys.path.insert(0, '@BO3@/src'); sys.argv = ['x']
    from remote import send; from ps3 import *
    f = ftp()
    try:
        look = 'r32 %x 4; ' % AT + '; '.join('r32 %x 1' % p for p, _, _ in PL); own = open('@BO3@/build/wf2/sim/flip/flipm.bin', 'rb').read(16)
        C = parse(send(f, look, 12, 1)); assert struct.pack('>4I', *C[AT]) == own, 'the part is not loaded at d3e400: ' + str(C); ask = lambda t: send(f, t, 12, 1); n = switch(ask, C, 1); print('words set by this script:', n)
        C = parse(send(f, look, 12, 1)); assert all(C[p][0] == n for p, _, n in PL), C
        a = send(f, 'gpu 1; wait 300; r32 %x a' % W, 12, 1); m = re.search(r'base (\d+) reports ([0-9a-f]+)', a); base, rep = int(m[1]), int(m[2], 16); assert base and rep, a
        def console(t): return send(f, t, 30, 1, 1.4)
        run(console, rounds, vs, base, rep)
    finally:
        print(send(f, 'w32 %x 0; wait 500; gpu 0; where' % W, 12, 1.5).strip()[-110:]); C = parse(send(f, look, 12, 1))      # the three words of the game come back too: nothing of the part stays active
        if all(p in C for p, _, _ in PL): switch(lambda t: send(f, t, 12, 1), C, 0)
        f.quit()
