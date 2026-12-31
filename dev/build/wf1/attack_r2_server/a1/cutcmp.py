"""cutcmp.py snap: the same picture with the old cut (30/128) and the new cut (15/60) of the fx_update_portalled jobs, jobs one after the other in the order of the queue.
Everything in memory is compared at 41e8e0 (all effect jobs and fx_post_update are ready)."""
import sys, struct, collections; sys.path.insert(0, '@BO3@/build/wf1/attack_r2_server/a1'); from sim import *
def f2w(x): return struct.unpack('>I', struct.pack('>f', x))[0]
def run(sn, a, b, order='lazy', elf=T35, stop=0x41e8e0, shuffle=None, ret=False):
    S = Sim(sn, elf, order=order, skip=['entity_offload_spu']); m = S.m; m.w32(0x43ea24, f2w(a), f2w(b)); m.keep(); st = {}
    def end(m): st['c'] = m.changed(stack=False); st['n'] = collections.Counter(S.name(j) for j in S.done); st['r'] = [(struct.unpack('>32I', j.b)[14:16]) for j in S.done if S.name(j) == 'fx_update_portalled']; st['t'] = [j.res[0] / 3.2e6 for j in S.done if S.name(j) == 'fx_update_portalled']; raise SystemExit
    m.hook(stop, py=end)
    try: S.clock(); r = S.m.call(0x1e4de4, check=False); print('did not reach the place', r.stop, m.where(r)[:300])
    except SystemExit: pass
    if ret: return S, st
    S.m.close(); return st
def bytesof(c):
    d = {}
    for a, o, w in c:
        for i in range(len(w)):
            if o[i] != w[i]: d[a + i] = w[i]
    return d
if __name__ == '__main__':
    for sn in sys.argv[1].split(','):
        A = run(sn, 30., 128.); B = run(sn, 15., 60.); print(sn, 'jobs old', A['r'], 'new', B['r']); print('   ms old', [round(x, 2) for x in A['t']], 'sum %.2f' % sum(A['t']), 'new', [round(x, 2) for x in B['t']], 'sum %.2f' % sum(B['t']))
        print('   other jobs', {k: (A['n'][k], B['n'][k]) for k in A['n'] | B['n'] if A['n'][k] != B['n'][k]})
        a, b = bytesof(A['c']), bytesof(B['c']); D = sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k)); print('   changed bytes', len(a), len(b), 'different', len(D)); R = []
        for k in D:
            if R and k - R[-1][1] <= 16: R[-1][1] = k + 1; R[-1][2] += 1
            else: R.append([k, k + 1, 1])
        for x, y, n in R[:60]: print('   %x..%x %d bytes  old %s new %s' % (x, y, n, ' '.join('%02x' % a[i] if i in a else '--' for i in range(x & ~3, min(y + 3 & ~3, (x & ~3) + 24))), ' '.join('%02x' % b[i] if i in b else '--' for i in range(x & ~3, min(y + 3 & ~3, (x & ~3) + 24)))))
        print('   places', len(R), flush=True)
