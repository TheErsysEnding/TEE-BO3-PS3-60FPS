"""rows.py snaps [progs] [spes,spes..]: the whole picture once with the old and then with the new programs, without loading a program again when the same one comes next on an SPE (first word handled as the kernel does it), rubbish in the local store before every loading, late transfers;
the jobs are spread over 1, 2, 3 SPEs; all bytes of main memory that anybody changed in the picture must be equal at its end"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/spe_fx/ov'); from cmp import *; from late import msg
def pic(sn, names, spes, new, late, over=None, mix=0):
    J = json.load(open(O + 'live.json')); S = Sim(sn, T35, order='lazy', skip=['entity_offload_spu']); m = S.m; real = S.spu; m.keep(); at = setup(S, J, names) if new else {}; m.call(SPUOPT, 11, 1, 7 + spes, 1); msg(m, late); k = [0]; row = {}; last = {}; T = {}
    def spu(j, prog, size, a):
        n = S.name(j); top = S.spudepth == 0
        if top: k[0] += 1; b = (k[0] * 5 % 7) % spes if spes > 1 else 0; S.spudepth = b * 2 if b * 2 < 7 else 0
        d = S.spudepth; p = (prog, size)
        if n in at: p = at[n]
        row[n, last.get(d) == p] = row.get((n, last.get(d) == p), 0) + 1; last[d] = p
        try: r = real(j, *p, a)
        finally:
            if top: S.spudepth = 0
        x = struct.unpack('>10Q', m.read(S.spustat, 80)); T[n] = T.get(n, 0) + x[0]; return r
    S.spu = spu; r = S.picture(); t = msg(m, 0); skip = (J['ea'] & ~127, J['ea'] + J['size'] + 128) if new else (0, 0)
    C = sorted({(a, len(w)) for a, o, w in m.changed(stack=False) if not skip[0] <= a < skip[1]} | set(over or [])); D_ = {}
    for a, n in C:
        b = m.read(a, n)
        for i in range(n): D_[a + i] = b[i]
    m.close(); return r.stop, C, D_, {n: (row.get((n, False), 0), row.get((n, True), 0)) for n in {q for q, _ in row} if n in (names or J['prog'])}, T
def one(sn, names=None, spes=(1, 2, 3)):
    for k in spes:
        s0, C0, D0, r0, T0 = pic(sn, names, k, 0, 1); s1, C1, D1, r1, T1 = pic(sn, names, k, 1, 1, C0); d = [q for q in set(D0) | set(D1) if D0.get(q) != D1.get(q) and not pad(q)]
        print('%s %d SPE, late transfers: old %s %s, new %s %s (loaded, not loaded), %d bytes changed, different %d %s' % (sn, k, s0, r0, s1, r1, len(D0), len(d), ' '.join('%x:%s/%s' % (q, D0.get(q), D1.get(q)) for q in sorted(d)[:12])))
if __name__ == '__main__':
    A = sys.argv[1:]
    for sn in (A[0] if A else 'fire,r20c').split(','): one(sn, A[1].split(',') if len(A) > 1 and A[1] != '-' else None, [int(x) for x in A[2].split(',')] if len(A) > 2 else (1, 2, 3))
