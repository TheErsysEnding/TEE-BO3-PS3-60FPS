"""coin.py : for the samples where the main thread is inside the kernel below a given function (or anywhere outside job waits): what do the other threads do at that moment"""
import sys; A = sys.argv[1:]; sys.argv = ['x']; sys.path.insert(0, '@BO3@/build/wf1/r2_main'); from csites import *
fn = [int(x, 16) for x in A] or [0x5d6e28]
for n in ('v20_1', 'v20_0'):
    J = json.load(open(prof.D + n + '.prj')); TH = J['threads']; pw = J.get('words', 14); R = prof.load(n, len(TH), pw).astype(np.int64); us = J['frame_ms'] / len(R); print(n, 'threads', TH, 'samples', len(R), 'ms per sample and picture %.4f' % us)
    for f in fn:
        C = collections.Counter(); D = {t: collections.Counter() for t in TH}; cnt = 0
        for r in R:
            q = r[4:4 + pw]
            c = prof.chain([int(q[0]) & 0x7fffffff] + [int(x) for x in q[1:]])
            if f not in c or not int(q[0]) >> 31: continue
            cnt += 1; aw = []
            for i, t in enumerate(TH):
                if i == 0: continue
                p = r[4 + pw * i:4 + pw * i + pw]; sl = int(p[0]) >> 31; cc = prof.chain([int(p[0]) & 0x7fffffff] + [int(x) for x in p[1:]])
                if not sl: aw.append(t)
                D[t][('sleeps ' if sl else 'AWAKE ') + '<'.join('%x' % x for x in cc[:3])] += 1
            C['+'.join(aw) or 'nobody'] += 1
        print('main in the kernel below %x: %d samples = %.3f ms' % (f, cnt, cnt * us), C.most_common(12))
        for t in TH[1:]: print('    %-8s' % t, D[t].most_common(5))
