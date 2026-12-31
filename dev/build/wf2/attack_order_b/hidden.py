"""hidden.py exe runs seed : entry lists of figures with parts that are switched off (word -2, 4 bytes) and rigid parts (-16 - n, 36 + 36 n bytes, here filled with random words and with copies of real entries) in between, as 3e6200 / dobj_skin write them.
All figures of both snapshots get such new lists behind the used ones; every surface with bones must get exactly the list it gets with its plain entries, and no other place of the table may be written."""
import sys; ARG = sys.argv[1:]; sys.path.insert(0, '@BO3@/build/wf2/attack_order_b'); from fig import *; import collections
exe, runs, seed = ARG[0], int(ARG[1]), int(ARG[2]); T = collections.Counter()
for name in ('r20', 'fire'):
    w = World(name); m = w.m; used = m.u(w.fd + 0xca614); cull = open(ME + '/sim/%s.bin' % exe, 'rb').read(); r = np.random.default_rng(seed); X = {x.ent: x for x in w.S}
    A = m.arr(w.fd, used // 4 + 16).astype(np.uint32); hid = [int(i) for i in np.nonzero(A[:used // 4] == 0xfffffffe)[0]]; ends = {e[0] + 36 for f in w.F for e in f}; begs = {e[0] for f in w.F for e in f}
    print(name, 'entries used %x bytes, words -2: %d, of them directly behind or in front of a surface with bones: %d' % (used, len(hid), sum(4 * i in ends or 4 * i + 4 in begs for i in hid)))
    s = msim.Script(); w.base(s, cull); w.one(s, w.rec); O, txt, rc = msim.run('', w.regs, s, 'hidden', exe='/tmp/aob_' + exe); assert rc == 0, txt[-300:]; _, R0, _ = w.lists(O); R0 = {x.ent: R0[k] for k, x in enumerate(w.S)}; full = {x.ent: x for x in w.S}
    for run in range(runs):
        pos = used + 15 & ~15; new = {}; notes = []; blob = []
        for f in w.F:
            pos = pos + 15 & ~15; start = pos; n = 0; b = []
            def odd():
                global_n = 0
                while r.random() < .45:
                    if r.random() < .6: b.append(P32(-2)); yield 4
                    else:
                        k = int(r.integers(0, 14)); g = r.integers(0, 2 ** 32, 9 * (k + 1), dtype=np.uint64).astype(np.uint32); g[0] = (-16 - k) & 0xffffffff
                        if k and r.random() < .5: q = int(r.integers(0, len(w.S))); g[9:18] = A[w.S[q].ent // 4:w.S[q].ent // 4 + 9]                  # a copy of a real entry inside of the block
                        b.append(g.astype('>u4').tobytes()); yield 36 * (k + 1)
            for e in f:
                for z in odd(): pos += z; n += 1
                new[e[0]] = pos; b.append(m.arr(w.fd + e[0], 9).tobytes()); pos += 36; n += 1
            for z in odd(): pos += z; n += 1
            blob.append((w.fd + start, b''.join(b))); notes.append((w.fd + start, n)); T['entries'] += n
        if pos > 0x3ff00: print('too long: %x' % pos); break
        def ex(q):
            for a, d in blob: q.M(a, d + bytes(-len(d) % 16))
            for k, (a, n) in enumerate(notes): q.M(w.pool + HEAD + 0x100 + 32 * k, P32(a, n))
        s = msim.Script(); w.base(s, cull); w.one(s, w.rec, extra=ex); O, txt, rc = msim.run('', w.regs, s, 'hidden', exe='/tmp/aob_' + exe)
        if rc: print(name, 'run', run, 'THE JOB STOPS:', txt.strip()[-200:]); T['stops'] += 1; continue
        old = [(x.slot, x.ent) for x in w.S]
        for x in w.S: x.slot = new[x.ent] >> 5
        _, R, mem = w.lists(O); tab = np.frombuffer(O[2][2], '>u4'); ok = 0
        for x, l in zip(w.S, R):
            a = R0[x.ent]; same = (l is None) == (a is None) and (l is None or l.shape == a.shape and (l == a).all()); T['surfaces'] += 1; T['other list'] += not same
        for x, (sl, _) in zip(w.S, old): x.slot = sl
        T['other places written'] += int((tab != 0x20000).sum()) - sum(l is None or len(l) > 0 for l in R); T['lists: rest of the figure'] += sum(l is not None and len(l) > 0 for l in R); T['lists: game'] += sum(l is None for l in R); T['nothing left'] += sum(l is not None and len(l) == 0 for l in R)
print(exe, dict(T))
