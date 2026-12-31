"""late.py snaps [prog]: like cmp.py, but the new program (and for a check of the method the old one too) runs with transfers that happen at the last moment, and with the local store of the job before (no loading between jobs)"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/spe_fx/ov'); from cmp import *
def msg(m, v):
    try: m.call(SPUOPT, 14, v)
    except ppcrun.RunError as e: return str(e).split('handler: ')[-1].split(' | ')[0]
def one(sn, names=None):
    J = json.load(open(O + 'live.json')); S = Sim(sn, T35, order='lazy', skip=['entity_offload_spu']); m = S.m; real = S.spu; at = setup(S, J, names); bad = {'old late': 0, 'new late': 0}; nest = [0]; info = {}; cnt = {}; ti = {}
    m.call(SPUOPT, 11, 1, 1, 0)
    def spu(j, prog, size, a):
        n = S.name(j)
        if n not in at or nest[0]: return real(j, prog, size, a)
        nest[0] = 1; R = {}
        for k, p, l in (('old late', (prog, size), 1), ('new late', at[n], 1), ('old', (prog, size), 0)):
            m.keep(); msg(m, l); r = real(j, *p, a); info.setdefault((n, k), []).append(msg(m, 0)); x = struct.unpack('>10Q', m.read(S.spustat, 80)); m.w32(S.spustat, *[0] * 20); R[k] = (ch(m), r.r3 & 0xffffffff); ti[n, k] = ti.get((n, k), 0) + x[0]
            if k != 'old': m.reset()
        m.write(S.spustat, struct.pack('>10Q', *x)); nest[0] = 0; cnt[n] = cnt.get(n, 0) + 1
        for k in ('old late', 'new late'):
            c0, c1 = R['old'][0], R[k][0]; d = sorted(q for q in set(c0) | set(c1) if c0.get(q) != c1.get(q) and not pad(q))
            if d or R['old'][1] != R[k][1]: bad[k] += 1; print('  %s nr %d %s: %d bytes %s answers %x %x' % (n, j.nr, k, len(d), ' '.join('%x:%s/%s' % (q, c0.get(q), c1.get(q)) for q in d[:8]), R['old'][1], R[k][1]))
        return r
    S.spu = spu; r = S.picture(); print(sn, r.stop, 'jobs', cnt, 'different', bad)
    for k, l in info.items(): print('  ', k, {q: l.count(q) for q in set(l)})
    m.close(); return bad
if __name__ == '__main__':
    A = sys.argv[1:]
    for sn in (A[0] if A else 'fire,r20c').split(','): one(sn, A[1].split(',') if len(A) > 1 and A[1] != '-' else None)
