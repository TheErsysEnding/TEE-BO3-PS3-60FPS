"""hide3.py file.S size: objects with 97 to 128 bones: hidden bones behind number 95 (word +24 of the object). Table filled with the object as it is, then one bone 96.. is hidden (or shown), then asked again; right answer = the original"""
import sys, struct, os, collections, random; os.environ['BUILD'] = 'bo3zmt35s'; os.environ['OPENBLAS_NUM_THREADS'] = '1'; sys.path[:0] = ['@BO3@/src/ppc', '@BO3@/src']; import ppcrun
F, SIZE = sys.argv[1], int(sys.argv[2]); sys.argv = ['x', '@BO3@/build/wf1/attack_r2_server/t/x']; import partlive as PL
AT, WK = 0xd3ed00, 0x2c96600
for snap in ('fire', 'r20c'):
    m = ppcrun.Machine(ppcrun.BASE, snap='@BO3@/logs/snap/' + snap); m.quiet(); m.option('strict', 1); m.map(0xd30000, 0x20000); m.thread('server')
    b, sym = PL.build('t_h3', [F], {'WORK': WK}, AT); m.write(AT, b); m.write(WK, bytes(SIZE))
    O = []
    for e in range(1024):
        for k, a in (('server', m.call(0x5b8b04, e).r3 & 0xffffffff), ('client', m.call(0x5b91c8, e, 0).r3 & 0xffffffff)):
            if a: O.append((k, e, a))
    m.map(0x40000000, 0x10000); OUT = 0x40000100; m.keep()
    H = collections.Counter(); big = []
    for k, e, a in O:
        nb = m.r32(a + 152) >> 16; h = m.r32(a + 12, 6); n = m.read(a + 154, 1)[0]
        H['%s bones %s' % (k, '<=96' if nb <= 96 else '97..128' if nb <= 128 else '>128')] += 1
        if any(h): H['%s with hidden bones' % k] += 1
        if any(h[3:]): H['%s hidden bones behind 95' % k] += 1
        if 96 < nb <= 128 and n <= 6: big.append((k, e, a, nb, n))
    print(snap, len(O), 'objects', dict(H)); print('   objects with 97..128 bones and up to 6 models:', len(big), sorted(collections.Counter(x[3] for x in big).items()))
    def ask(s, k, a, mk): m.write(OUT, bytes(32)); m.call(sym[s + k], a, *((mk, OUT) if k == 'geo' else (OUT,))); return m.read(OUT, 24)
    bad = n = 0; ex = []; kinds = collections.Counter()
    for k, e, a, nb, nm in big:
        for bit in range(96, nb):
            m.reset()
            for kk, mk in (('hit', 0), ('geo', 0x2806831)): ask('.pb_', kk, a, mk)
            w = a + 24; m.w32(w, m.r32(w) ^ (0x80000000 >> (bit - 96)))
            for kk, mk in (('hit', 0), ('geo', 0x2806831)):
                g, r = ask('.pb_', kk, a, mk), ask('.o_', kk, a, mk); n += 1
                if g != r: bad += 1; kinds[kk] += 1; ex.append((k, e, '%x' % a, 'bones', nb, 'bone', bit, kk, 'table', g[:16].hex(), 'original', r[:16].hex()))
    print('  ', n, 'questions after hiding one bone behind 95,', bad, 'wrong', dict(kinds)); [print('     ', x) for x in ex[:3]]; m.close()
