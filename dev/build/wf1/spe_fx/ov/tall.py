"""tall.py elf [snaps] [cmp|rows]: my part inside a whole build: the images in the ELF must be the old ones + exactly my words + the word of A4; then every job old (my words taken out) against new out of the same state, and whole pictures on 1, 2, 3 SPEs without loading"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/spe_fx/ov'); import cmp; from cmp import *; from late import msg
REC = {'fx_update_portalled': 0x1cc598c, 'fx_update_remaining': 0x1cc59b4, 'fx_update': 0x1cc5964, 'fx_spawn': 0x1cc5b1c}; PL = {'fx_update_portalled': (0x2cd6280, 0xd46280), 'fx_update_remaining': (0x2ceee80, 0xd5ee80), 'fx_update': (0x2cbf780, 0xd2f780), 'fx_spawn': (0x2d07300, 0xd77300)}; GC = {'fx_update_portalled': 0x84a0, 'fx_update_remaining': 0x8450, 'fx_update': 0x7d58, 'fx_spawn': 0x86f0}
W = json.load(open(D + os.environ.get('FDIR', 'final2') + '/words.json')); BIN = open(D + os.environ.get('FDIR', 'final2') + '/fx.bin', 'rb').read()
def words(elf):
    """where are the images in this ELF, what is changed there; answer {name: (address, old image with the word of A4)}"""
    S = segm(elf); rd = lambda a, n: next(b[a - v:a - v + n] for v, (b, ms) in S.items() if v <= a < v + len(b)); R = {}; blk = None
    for n, rec in REC.items():
        g = open(D + 'spe/%s.bin' % n, 'rb').read(); a = next(x for x in PL[n] if any(v <= x < v + len(b) for v, (b, ms) in S.items()) and rd(x, 0x300)[8:0x300] == g[8:0x300]); b = rd(a, len(g)); mine = {x: w for x, o, w in W['prog'].get(n, {'words': []})['words']}; old = bytearray(g); extra = []
        hi = next((struct.unpack_from('>I', b, x - 0x4000)[0] >> 7 & 0xffff for x, w in mine.items() if w == 0x4100004c), None)
        if hi is not None: lo = next(struct.unpack_from('>I', b, x - 0x4000)[0] >> 7 & 0xffff for x, w in mine.items() if w == 0x6080004c); blk = hi << 16 | lo; assert rd(blk, len(BIN)) == BIN, 'the block is another one'
        for i in range(0, len(g), 4):
            w, o = struct.unpack_from('>I', b, i)[0], struct.unpack_from('>I', g, i)[0]; x = 0x4000 + i; m_ = mine.get(x)
            if m_ is not None: m_ = m_ | (blk >> 16) << 7 if m_ == 0x4100004c else m_ | (blk & 0xffff) << 7 if m_ == 0x6080004c else m_; assert w == m_, '%s %x: %08x, mine %08x' % (n, x, w, m_)
            elif w != o: extra.append((x, o, w)); struct.pack_into('>I', old, i, w)
        assert not extra or [q[0] for q in extra] == [GC[n]], (n, [tuple(map(hex, q)) for q in extra][:10]); R[n] = (a, bytes(old)); print('  %s at %x: %d words of mine, others: %s' % (n, a, len(mine), ' '.join('%x:%08x' % (x, w) for x, o, w in extra)))
    print('  block at %x' % blk); return R, blk
def sim(elf, sn):
    S = Sim(sn, elf, order='lazy', skip=['entity_offload_spu']); S.m.write(0x2ca0000, segm(elf)[0x2ca0000][0]); return S          # the moved images of the SPE programs come out of the ELF, not out of the snapshot
def olds(S, R):
    """the images without my words at 41200000.."""
    at = 0x41200000; S.m.map(at, 0x100000); q = {}
    for n in W['prog']: a, g = R[n]; S.m.write(at, g); q[n] = (at, len(g)); at += len(g) + 0x3fff & ~0x3fff
    return q
def jobs(elf, sn, R):
    S = sim(elf, sn); m = S.m; real = S.spu; at = olds(S, R); T = {}; bad = 0; nest = [0]; m.call(SPUOPT, 11, 0, 1, 0)
    def spu(j, prog, size, a):
        nonlocal bad
        n = S.name(j)
        if n not in at or nest[0]: return real(j, prog, size, a)
        prog = R[n][0]
        nest[0] = 1; m.keep(); r0 = real(j, *at[n], a); x0 = struct.unpack('>10Q', m.read(S.spustat, 80)); m.w32(S.spustat, *[0] * 20); c0 = ch(m); m.reset(); r1 = real(j, prog, size, a); x1 = struct.unpack('>10Q', m.read(S.spustat, 80)); m.w32(S.spustat, *[0] * 20); c1 = ch(m); m.write(S.spustat, struct.pack('>10Q', *x1)); nest[0] = 0
        d = sorted(k for k in set(c0) | set(c1) if c0.get(k) != c1.get(k) and not pad(k)); ok = not d and r0.r3 & 0xffffffff == r1.r3 & 0xffffffff; bad += not ok; T.setdefault(n, []).append((x0[0] / 3.2e6, x1[0] / 3.2e6))
        if not ok: print('  %s nr %d DIFFERENT %d bytes %s' % (n, j.nr, len(d), ' '.join('%x:%s/%s' % (k, c0.get(k), c1.get(k)) for k in d[:8])))
        return r1
    S.spu = spu; r = S.picture(); print(sn, r.stop, 'different jobs %d |' % bad, ' | '.join('%s %d jobs %.3f -> %.3f ms, longest %.3f -> %.3f' % (n, len(L), sum(q[0] for q in L), sum(q[1] for q in L), max(q[0] for q in L), max(q[1] for q in L)) for n, L in T.items())); m.close(); return bad
def pic(elf, sn, R, spes, new, over=None):
    S = sim(elf, sn); m = S.m; real = S.spu; m.keep(); at = {} if new else olds(S, R); m.call(SPUOPT, 11, 1, 7 + spes, 1); msg(m, 1); k = [0]; row = collections.Counter(); last = {}
    def spu(j, prog, size, a):
        n = S.name(j); top = S.spudepth == 0
        if top: k[0] += 1; b = (k[0] * 5 % 7) % spes if spes > 1 else 0; S.spudepth = b * 2 if b * 2 < 7 else 0
        d = S.spudepth; p = at.get(n, (R[n][0] if n in R else prog, size)); row[n, last.get(d) == p] += 1; last[d] = p
        try: return real(j, *p, a)
        finally:
            if top: S.spudepth = 0
            m.w32(S.spustat, *[0] * 20)
    S.spu = spu; r = S.picture(); t = msg(m, 0); C = sorted({(a, len(w)) for a, o, w in m.changed(stack=False)} | set(over or [])); D_ = {}
    for a, n in C:
        b = m.read(a, n)
        for i in range(n): D_[a + i] = b[i]
    m.close(); return r.stop, C, D_, {n: (row[n, False], row[n, True]) for n in W['prog']}
if __name__ == '__main__':
    A = sys.argv[1:]; elf = '@BO3@/build/patch/%s.elf' % A[0]; what = A[2] if len(A) > 2 else 'cmp,rows'; print(A[0]); R, blk = words(elf)
    for sn in (A[1] if len(A) > 1 else 'fire,r20c').split(','):
        if 'cmp' in what: jobs(elf, sn, R)
        if 'rows' in what:
            for spes in (1, 3):
                s0, C0, D0, r0 = pic(elf, sn, R, spes, 0); s1, C1, D1, r1 = pic(elf, sn, R, spes, 1, C0); d = [q for q in set(D0) | set(D1) if D0.get(q) != D1.get(q) and not pad(q)]
                print('%s %d SPE: old %s %s, new %s %s (loaded, not loaded), %d bytes changed, different %d %s' % (sn, spes, s0, r0, s1, r1, len(D0), len(d), ' '.join('%x:%s/%s' % (q, D0.get(q), D1.get(q)) for q in sorted(d)[:10])))
