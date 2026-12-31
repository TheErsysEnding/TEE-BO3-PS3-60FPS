"""pic.py config snap set [other set to compare with]: the whole picture of allpic.py (main thread, 20 ms, strict addresses, clean stack), but the jobs are really put into the queues in both programs (allpic answers 9653f4 itself, which the
new job adding does not call); at every wait and at the end all jobs are taken out with the game's own 965820 and compared: queue, order, all words, arguments.  Then all memory, without the unused rest of the job nodes"""
import sys; CFG, SN, SET = sys.argv[1:4]; BASE = (sys.argv[4:] or ['0'])[0]
src = open('@BO3@/build/wf1/lead/allpic.py', encoding='utf8').read(); sys.argv = ['x', CFG, SN, 'main', 'clean=1']; exec(src.split('bad = 0')[0]); import struct, collections; sys.path.insert(0, '@BO3@/build/wf1/leaf_sys'); import repair
M = 0xffffffff; Q0 = (0xe467d0, 0xe46790, 0xe46750, 0xe46810, 0xe46850, 0xe46890, 0xe468d0, 0x212b6a0, 0x38f79e50); R = []
def drain(m, log, BUF=0xe8000000):
    for q in m.QV:
        while 1:
            t = m.call(0x965820, q + 8, BUF, limit=10 ** 6)
            if not t.regs.r[3] & M: break
            b = m.read(BUF, 128); w = struct.unpack('>12I', b[:48]); n = m.r32(w[7] + 4) if w[7] else 0; log.append((q, w if n <= 72 else w[:1] + w[2:], b[48:48 + n] if n <= 72 else m.read(w[1], n), b[120:]))
            if len(log) > 20000: raise SystemExit('endless')
for k in (BASE, SET):
    m = machine1('main', k); m.unhook(0x9653f4); m.map(0xe8000000, 0x1000); m.QV = [q for q in Q0 if m.r32(q + 40) and m.r32(q + 8)]; log = []
    for a in (0x192ec, 0x61e640): m.hook(a, py=lambda mm, log=log: (drain(mm, log), None)[1] or 0, args=0)
    m.QV, tx = repair.queues(m); k == BASE and print('  ' + SN + ':', tx)
    m.keep(); t = time.time(); r = run(m, 'main'); left = len(log); N = set()
    for a, o, b in m.changed(): pass
    drain(m, log); c = {a + i: b[i] for a, o, b in m.changed() for i in range(len(b)) if not (LO <= a + i < HI or 0xe8000000 <= a + i < 0xe8001000)}; n = [m.r32(q + 24) for q in m.QV]; x = m.r32(0xe464a0)
    while x and len(n) < 20000: n.append(x); x = m.r32(x)
    [N.update(range(z + 16, z + 144)) for z in n]; bufs = [w for q, w, a, e in log]; R.append((r, log, c, N, m, len(n))); print(SN, k, m.where(r)[:70], r.n, 'instructions,', len(log), 'jobs (%d at waits), %d nodes, %.1f s' % (left, len(n), time.time() - t), flush=True)
(ra, la, ca, na, A, xa), (rb, lb, cb, nb, B_, xb) = R; d = sorted(x for x in set(ca) | set(cb) if (ca[x] if x in ca else A.read(x, 1)[0]) != (cb[x] if x in cb else B_.read(x, 1)[0])); e = [x for x in d if x not in na and x not in nb]; g = []
for x in e:
    if g and x - g[-1][1] <= 4: g[-1][1] = x
    else: g.append([x, x])
print('jobs the same:', la == lb, len(la), len(lb), '| different bytes: %d in the unused rest of nodes, %d elsewhere' % (len(d) - len(e), len(e)), [('%x+%d' % (u, v - u + 1), A.read(u & ~3, 4).hex(), B_.read(u & ~3, 4).hex()) for u, v in g][:12], 'nodes', xa, xb)
if la != lb: i = next((i for i, (x, y) in enumerate(zip(la, lb)) if x != y), -1); print(i, la[i], lb[i]); print(sum(x != y for x, y in zip(la, lb)), 'jobs different')
