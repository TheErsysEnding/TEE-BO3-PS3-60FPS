"""who.py snaps: which lines of main memory go through the memory of lines, and who changes them during the picture (every job, main thread between two waits)"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/spe_fx/ov'); from cmp import *
def one(sn, names=None):
    J = json.load(open(O + 'live.json')); S = Sim(sn, T35, order='lazy', skip=['entity_offload_spu']); m = S.m; real = S.spu; at = setup(S, J, names); 
    U = {}
    def spu(j, prog, size, a):
        n = S.name(j)
        if n not in at: return real(j, prog, size, a)
        m.call(SPUOPT, 1); r = real(j, *at[n], a); m.call(SPUOPT, 2); L = open(D + 'sim/out/spulog.bin', 'rb').read(); y = sorted((v, k) for k, v in J['sym'][n].items()); own = lambda pc: next((k for v, k in reversed(y) if v <= pc), '')
        for i in range(0, len(L), 64):
            q = struct.unpack_from('<16I', L, i)
            if q[0] == 0 and J['sym'][n]['ov_enter'] <= q[3] < 0x3a180 and own(q[3]) not in ('ov_start', 'ov_getf', 'ov_e160'):
                k = [x - 4 for x in q[6:14] if x]; s = next((x for x in k if not J['sym'][n]['ov_enter'] <= x < 0x3a180), 0)
                for l in range(q[2] >> 7, q[2] + q[1] + 127 >> 7): U.setdefault(l, {}).setdefault((n[10:14] or 'upd') + ':%x' % s, 0); U[l][(n[10:14] or 'upd') + ':%x' % s] += 1
        return r
    S.spu = spu; S.picture(); m.close()
    print(sn, 'lines through the memory:', len(U)); R = []
    for l in sorted(U):
        if R and l <= R[-1][1] + 8: R[-1][1] = l; R[-1][2] += 1; R[-1][3] |= set(U[l])
        else: R.append([l, l, 1, set(U[l])])
    print(' '.join('%x..%x:%d(%s)' % (a << 7, (b << 7) + 127, n, ','.join(sorted(s))) for a, b, n, s in R)[:3500])
    S = Sim(sn, T35, order='lazy', skip=['entity_offload_spu']); m = S.m; K = sorted(U); st = {l: m.read(l << 7, 128) for l in K}; ev = []; runs = S.run; waits = S.wait; when = [0, 0]
    def look(who):
        for l in K:
            b = m.read(l << 7, 128)
            if b != st[l]: ev.append((who, l << 7, [hex(i) for i in range(0, 128, 4) if b[i:i + 4] != st[l][i:i + 4]])); st[l] = b
    def run(j):
        look('main thread before %s nr %d' % (S.name(j), j.nr)); r = runs(j); look('job %s nr %d' % (S.name(j), j.nr)); return r
    S.run = run; S.picture(); look('main at the end')
    for w, a, i in ev: print('  %s changes %x at %s' % (w, a, ' '.join(i)))
    print(sn, 'changes', len(ev)); m.close()
for sn in (sys.argv[1] if len(sys.argv) > 1 else 'fire,r20c').split(','): one(sn)
