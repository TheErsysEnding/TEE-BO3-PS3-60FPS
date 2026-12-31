"""dan.py snap [prog]: reads of the drawing jobs: sizes, distinct lines, what a cache of n lines would leave"""
import sys, pickle, collections
D = '@BO3@/build/wf1/spe_draw/'
def sim(R, lines, ways, mx=128, flush=True, line=128, wr=True):
    sets = lines // ways; C = [[] for _ in range(sets)]; miss = hit = byp = 0
    for k, sz, ea, pc, lr in R:
        if k in (2, 3) and flush: C = [[] for _ in range(sets)]; continue
        if k == 1 and wr:
            for a in range(ea // line, (ea + sz - 1) // line + 1):
                s = C[a % sets]
                if a in s: s.remove(a)
            continue
        if k != 0: continue
        if sz > mx: byp += 1; continue
        m = 0
        for a in range(ea // line, (ea + sz - 1) // line + 1):
            s = C[a % sets]
            if a in s: s.remove(a); s.append(a)
            else:
                m += 1; s.append(a)
                if len(s) > ways: s.pop(0)
        if m: miss += 1
        else: hit += 1
    return miss, byp
if __name__ == '__main__':
    sn = sys.argv[1]; L = pickle.load(open(D + 'sim/out/dl_%s.pkl' % sn, 'rb')); only = sys.argv[2:]
    for n in ('r_draw_depth', 'r_draw_lit', 'r_draw_lit_bsp', 'r_draw_lit_static_model', 'r_shaderpatch_ps3'):
        if only and n not in only: continue
        q = [x for x in L if x[0] == n]; H = collections.Counter(); T = collections.Counter()
        for _, _, R, x in q:
            for k, sz, ea, pc, lr in R:
                if k == 0: H[sz] += 1
                T[k] += 1
        print('%s: %d jobs, kinds %s, sizes %s' % (n, len(q), dict(T), ' '.join('%d:%d' % v for v in H.most_common(14))))
        for ln, w in ((16, 4), (32, 4), (64, 4), (128, 4), (256, 4)):
            r = [sim(R, ln, w) for _, _, R, x in q]; f = [sim(R, ln, w, flush=False) for _, _, R, x in q]; print('   %3d lines: waits left %d (+ %d big) with emptying at atomics, %d without' % (ln, sum(a for a, b in r), sum(b for a, b in r), sum(a for a, b in f)))
