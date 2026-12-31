"""A2: r_dpvs_dynmodel runs at once when it is issued (the most the front queue can do) against as late as possible (in the wait of the main thread, after all others): is the memory the same?"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf1/attack_r2_server/a1'); import sim; from cutcmp import *
T36 = '@BO3@/build/patch/zm_t36s.elf'
class F(Sim):
    mode = 0
    def wake(s, m):
        n = len(s.jobs); s.fetch()
        for j in s.jobs[n:]:
            if s.name(j) == 'r_dpvs_dynmodel':
                s.info.append((j.nr, QN.get(j.q, '%x' % j.q), j.cond, j.val, len(s.done), collections.Counter(s.name(k) for k in s.jobs if k is not j)))
                if s.mode == 1: keep = m.regs.copy(); s.jobs.remove(j); ok = s.run(j); m.regs = keep; s.ans.append(ok)
        return 0
    def wait(s, m):                                                                # late: these jobs behind all others
        if s.mode == 2: s.jobs.sort(key=lambda j: (s.name(j) == 'r_dpvs_dynmodel', j.nr))
        return Sim.wait(s, m)
def run(sn, mode, elf=T36, stop=0x3e8d08):
    F.mode = mode; F.info = []; F.ans = []; S = F(sn, elf, order='lazy', skip=['entity_offload_spu']); m = S.m; m.keep(); st = {}
    def end(m): st['c'] = m.changed(stack=False); raise SystemExit
    m.hook(stop, py=end)
    try: S.clock(); r = S.m.call(0x1e4de4, check=False); print('did not reach the place', r.stop, m.where(r)[:300])
    except SystemExit: pass
    st['info'] = list(S.info); st['ans'] = list(S.ans); st['tries'] = [(j.tries, j.res[0] / 3.2e6) for j in S.done if S.name(j) == 'r_dpvs_dynmodel']; st['sl'] = dict(S.sleeps); S.m.close(); return st
if __name__ == '__main__':
  for sn in sys.argv[1].split(','):
      A = run(sn, 2); B = run(sn, 1); print(sn, 'jobs', len(B['info']), 'queues', collections.Counter(x[1] for x in B['info']), 'conditions', {(x[2], x[3]) for x in B['info']}, 'answers', B['ans'], 'sleeps', B['sl'], A['sl'])
      print('   others waiting when they are issued:', [dict(x[5]) for x in B['info'][:2]], '...'); print('   tries, ms', [(t, round(q, 4)) for t, q in B['tries']])
      a, b = bytesof(A['c']), bytesof(B['c']); D2 = sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k)); print('   changed bytes', len(a), len(b), 'different', len(D2)); R = []
      for k in D2:
          if R and k - R[-1][1] <= 16: R[-1][1] = k + 1; R[-1][2] += 1
          else: R.append([k, k + 1, 1])
      for x, y, n in R[:40]: print('   %x..%x %d bytes  late %s front %s' % (x, y, n, ' '.join('%02x' % a[i] if i in a else '--' for i in range(x & ~3, min(y + 3 & ~3, (x & ~3) + 24))), ' '.join('%02x' % b[i] if i in b else '--' for i in range(x & ~3, min(y + 3 & ~3, (x & ~3) + 24)))))
      print('   places', len(R), flush=True)
