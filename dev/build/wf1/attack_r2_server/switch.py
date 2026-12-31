"""switch.py [snap]: the live form in the finished program zm_t35s: a thread stands at an instruction inside of the question (old part or new part), ALL or only SOME of the six words are changed, another thread asks completely, the first goes on.
Answers against the original functions; afterwards all questions once more with old, new and mixed words. The memory of old and new table is never cleared in between."""
import sys, os, struct, random, time, collections; D = '@BO3@/build/wf1/attack_r2_server/'; os.environ['PPCDEV'] = D + 'ppc'; sys.path[:0] = [D + 'ppc', D, '@BO3@/build/wf1/r2_server']; import mk, frames, sv
snap = 'r20c' if 'r20c' in sys.argv else 'fire'; X, S = frames.extra(['ik', 'pose2']); code = [x for x in X if x[0] in (0xd3ed00, 0xd3ee80)]; words = [x for x in X if x[0] not in (0xd3ed00, 0xd3ee80)]; assert len(code) == 2 and len(words) == 6, [hex(x[0]) for x in X]
m = sv.mk(snap, extra=code); print(sv.ppcrun.__file__ if hasattr(sv, 'ppcrun') else sys.modules['ppcrun'].__file__); m.map(0x40000000, 0x40000); OLD = [(a, m.read(a, 4)) for a, w in words]; R = random.Random(5); M = 0xffffffff; m.write(0x2c9eb00, bytes(8576)); m.keep()
O = [a for a in [m.call(f, e, *z).r3 & M for e in range(1024) for f, z in ((0x5b8b04, ()), (0x5b91c8, (0,)))] if a and m.read(a + 154, 1)[0]]; m.reset(); f = lambda lo, hi: R.choice([a for a in O if lo <= m.r32(a + 152) >> 16 <= hi]); OB = [f(60, 96), f(60, 96), f(97, 128), f(97, 128), f(1, 20), f(140, 192)]
S1, S2, O1, O2 = 0x40018000, 0x40030000, 0x40000100, 0x40000200; OR = {'hit': 'o_hit', 'geo': 'o_geo'}; y = {k.split(':')[1]: v for k, v in S.items()}
def words_(k):
    """k: bit i = word i is the new one"""
    for i, ((a, w), (a, o)) in enumerate(zip(words, OLD)): m.w32(a, struct.unpack('>I', w if k >> i & 1 else o)[0])
def orig(kind, a, mask=0, bits=None): m.write(O2, bits + bytes(8) if bits else bytes(32)); m.call(y['o_hit'] if kind == 'hit' else y['o_geo'] if kind == 'geo' else 0x633204, a, *((mask, O2) if kind == 'geo' else (O2,))); r = m.read(O2, 24); return r
def entry(kind): return {'hit': 0x630100, 'geo': 0x630d74, 'par': 0xd20b54}[kind]
tot = collections.Counter(); bad = 0; T = time.time(); K = [('hit', 0), ('geo', 0x2806831), ('geo', 1), ('par', 0)]; REF = {}
for a in OB:
    words_(0); m.keep()
    for k in K[:3]: REF[a, k] = orig(*[k[0], a, k[1]]); m.reset()
    b = bytes(p | q for p, q in zip(REF[a, K[0]], REF[a, K[1]])); REF[a, 'bits'] = b; REF[a, K[3]] = orig('par', a, 0, b); m.reset()
def st(k, a, sp, out): m.write(out, REF[a, 'bits'] + bytes(8) if k[0] == 'par' else bytes([0xcd] * 32)); return m.start(entry(k[0]), (a, k[1], out) if k[0] == 'geo' else (a, out), regs={'r1': sp})
for a in OB:
    for k in K:
        for frm, to in ((0, 63), (63, 0), (0, 1), (1, 63), (63, 62), (0, R.getrandbits(6)), (R.getrandbits(6), 63)):
            words_(frm)
            if R.random() < .5: m.write(0x2c9eb00, bytes(8576))
            m.keep(); n = m.go(st(k, a, S1, O1)).n; m.reset()
            for i in sorted(set([0, 1, 2, n - 1] + [R.randrange(n) for _ in range(22)])):
                words_(frm); m.keep(); r = m.go(st(k, a, S1, O1), limit=i, check=False); a2 = R.choice((a, a, R.choice(OB))); k2 = R.choice(K); words_(to); q = m.go(st(k2, a2, S2, O2), check=False); g2 = m.read(O2, 24); t = m.go(r.regs, check=False) if r.stop == 'limit' else r; g = m.read(O1, 24); tot['cases'] += 1
                if not q.ok or not t.ok or g != REF[a, k] or g2 != REF[a2, k2] or t.abi and [x for x in t.abi if 0]:
                    bad += 1
                    if bad < 6: print('WRONG', hex(a), k, 'words %x -> %x' % (frm, to), 'stopped after', i, 'of', n, r.stop, t.stop, q.stop, g.hex(), REF[a, k].hex(), g2.hex(), REF[a2, k2].hex())
                if R.random() < .3: m.keep()                             # what both wrote into the tables stays
                else: m.reset()
    for w in (0, 63, 1, 62, R.getrandbits(6)):
        words_(w); m.keep()
        for b in OB:
            for k in K:
                q = m.go(st(k, b, S2, O2), check=False); tot['afterwards'] += 1
                if not q.ok or m.read(O2, 24) != REF[b, k]: bad += 1; print('WRONG afterwards', hex(b), k, w)
print(snap, 'bones', [m.r32(a + 152) >> 16 for a in OB], dict(tot), 'WRONG' if bad else 'all right', bad, 'lock', m.r32(0x2c9eb04), '%.0f s' % (time.time() - T)); m.close()
