"""cmp.py snaps [jobs] [show]: every job of the kinds in ov.json runs with the old and with the new program out of the same state; every byte of main memory and the answer must be equal"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/spe_fx/sim'); from sim import *
O = D + 'ov/out/'; NEW = 0x41200000; FINAL = 'final' in sys.argv; sys.argv = [x for x in sys.argv if x != 'final']
if FINAL: sys.path.insert(0, D + 'ov')
def setup(S, J, names=None):
    if FINAL: import final; return final.setup_final(S, names)
    """the live form at its place; answer {job name: (address of the stub, size)}: the kernel loads as many bytes as the old program has, from the address of the stub"""
    m = S.m; m.write(J['ea'], open(O + 'live.bin', 'rb').read())
    for n, q in J['prog'].items(): assert m.read(q['img'], q['size']) == open(D + 'spe/%s.bin' % n, 'rb').read(), n
    return {n: (q['stub'], q['size']) for n, q in J['prog'].items() if not names or n in names}
PAD = 0x36db56d8        # ring of the sound messages: 128 records of 32 bytes; bytes 20..31 are never written on purpose (rest of the heap goes out)
def pad(k): return PAD <= k < PAD + 4096 and (k - PAD & 31) >= 20
def ch(m):
    d = {}
    for ad, o, w in m.changed(stack=True):
        for i in range(len(w)):
            if o[i] != w[i]: d[ad + i] = w[i]
    return d
def run(sn, names=None, show=True, junk=1, elf=T35):
    J = json.load(open(O + 'live.json')); S = Sim(sn, elf, order='lazy', skip=['entity_offload_spu']); m = S.m; real = S.spu; at = setup(S, J, names); T = {}; bad = 0; nest = [0]
    m.call(SPUOPT, 11, 0, junk, 0)
    def spu(j, prog, size, a):
        nonlocal bad
        n = S.name(j)
        if n not in at or nest[0]: return real(j, prog, size, a)
        nest[0] = 1; m.keep(); r1 = real(j, *at[n], a); x1 = struct.unpack('>10Q', m.read(S.spustat, 80)); m.w32(S.spustat, *[0] * 20); c1 = ch(m); m.reset(); r0 = real(j, prog, size, a); x0 = struct.unpack('>10Q', m.read(S.spustat, 80)); m.w32(S.spustat, *[0] * 20); c0 = ch(m); m.write(S.spustat, struct.pack('>10Q', *x0)); nest[0] = 0
        diff = sorted(k for k in set(c0) | set(c1) if c0.get(k) != c1.get(k) and not pad(k)); ok = not diff and r0.r3 & 0xffffffff == r1.r3 & 0xffffffff; bad += not ok; T.setdefault(n, []).append((x0, x1))
        if show or not ok: print('  %-20s nr %4d %7.3f -> %6.3f ms  waiting %6.3f -> %6.3f  gets %5d -> %5d puts %4d -> %4d atomics %4d -> %4d changed %6d  %s' % (n, j.nr, x0[0] / 3.2e6, x1[0] / 3.2e6, x0[2] / 3.2e6, x1[2] / 3.2e6, x0[3], x1[3], x0[4], x1[4], x0[5], x1[5], len(c0), 'equal' if ok else 'DIFFERENT %d bytes: %s  answers %x %x' % (len(diff), ' '.join('%x:%s/%s' % (k, c0.get(k), c1.get(k)) for k in diff[:8]), r0.r3, r1.r3)))
        return r0
    S.spu = spu; r = S.picture(); print(sn, r.stop, 'DIFFERENT JOBS %d' % bad, ' | '.join('%s %.3f -> %.3f ms, longest %.3f -> %.3f (%d jobs)' % (n, sum(q[0][0] for q in L) / 3.2e6, sum(q[1][0] for q in L) / 3.2e6, max(q[0][0] for q in L) / 3.2e6, max(q[1][0] for q in L) / 3.2e6, len(L)) for n, L in T.items())); S.m.close(); return bad
if __name__ == '__main__':
    A = sys.argv[1:]
    for sn in (A[0] if A else 'fire,r20c').split(','): run(sn, A[1].split(',') if len(A) > 1 and A[1] != '-' else None)
