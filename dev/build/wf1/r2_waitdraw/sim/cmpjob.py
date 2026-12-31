"""cmpjob.py snaps jobname image.bin [elf]: every job of this kind runs with the old and with the new program out of the same state; memory and answer must be equal"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_waitdraw/sim'); from sim import *
NEW = 0x41200000
def run(sn, repl, elf=T35, order='lazy', limit=None, show=True, check=None):
    S = Sim(sn, elf, order=order, skip=['entity_offload_spu']); m = S.m; real = S.spu; m.map(NEW, 0x100000); at = {}; a = NEW; T = {}; bad = 0
    for n, f in repl.items(): b = open(f, 'rb').read(); m.write(a, b); at[n] = (a, len(b)); a += len(b) + 0xfff & ~0xfff
    def spu(j, prog, size, a):
        nonlocal bad
        n = S.name(j)
        if n not in at: return real(j, prog, size, a)
        m.keep(); r1 = real(j, *at[n], a); x1 = struct.unpack('>10Q', m.read(S.spustat, 80)); m.w32(S.spustat, *[0] * 20); c1 = m.changed(stack=True); m.reset(); r0 = real(j, prog, size, a); x0 = struct.unpack('>10Q', m.read(S.spustat, 80)); m.w32(S.spustat, *[0] * 20); c0 = m.changed(stack=True); m.write(S.spustat, struct.pack('>10Q', *x0))
        d = {}
        for q, c in ((0, c0), (1, c1)):
            for ad, o, w in c:
                for i in range(len(w)):
                    if o[i] != w[i]: d.setdefault(ad + i, [None, None])[q] = w[i]
        diff = [(k, v) for k, v in sorted(d.items()) if v[0] != v[1]]; ok = not diff and r0.r3 & 0xffffffff == r1.r3 & 0xffffffff; bad += not ok; T.setdefault(n, []).append((x0, x1, len(d)))
        if show or not ok: print('   %-22s nr %4d  %8.3f -> %7.3f ms  instr %8d -> %8d  gets %5d -> %5d  changed bytes %6d  %s' % (n, j.nr, x0[0] / 3.2e6, x1[0] / 3.2e6, x0[1], x1[1], x0[3], x1[3], len(d), 'equal' if ok else 'DIFFERENT: %d bytes, first %s, answers %x %x' % (len(diff), ' '.join('%x:%s/%s' % (k, *v) for k, v in diff[:6]), r0.r3, r1.r3)))
        if check: check(S, j, x0, x1)
        return r0
    S.spu = spu; r = S.picture(); print(sn, r.stop, 'different jobs', bad, ' '.join('%s %.3f -> %.3f ms (%d jobs)' % (n, sum(q[0][0] for q in L) / 3.2e6, sum(q[1][0] for q in L) / 3.2e6, len(L)) for n, L in T.items())); S.m.close(); return bad
if __name__ == '__main__':
    A = sys.argv[1:]
    for sn in A[0].split(','): run(sn, dict(x.split('=') for x in A[1].split(',')))
