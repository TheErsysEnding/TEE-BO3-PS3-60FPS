"""fl.py [pkl]: the best orders of my two programs from the other agent's fast search (fpload/res/search_start_seeds.pkl), checked with my own tools"""
import sys, pickle; A = sys.argv[1:]; sys.argv = ['x']; sys.path[:0] = ['@BO3@/build/wf2/post', '@BO3@/src', '@BO3@/build/wf2/fpload']
import ir, forms13; from fx import asm, words, text
class U(pickle.Unpickler):
    def find_class(s, m, n):
        try: return super().find_class(m, n)
        except Exception: return type(n, (), {'__init__': lambda s, *a: None})
d = U(open(A[0] if A else '@BO3@/build/wf2/fpload/res/search_start_seeds.pkl', 'rb')).load(); print(type(d), list(d.keys())[:10])
T = {}; want = {k: ir.sem(ir.load(asm(t)), tab=T) for k, t in (('colour', forms13.CC8), ('edge', forms13.FX13))}
for n, Q in d['best'].items():
    if n[:4] not in ('edge', 'colo'): continue
    k = n.split()[0]
    for m, no, om, on, q in sorted(Q, key=lambda x: x[0]):
        print('==', n, no, 'best %.2f start %.2f' % (m, om), len(q), 'programs'); s = 0
        for x in sorted(q, key=lambda x: x[0])[:6]:
            P = [i for i in ir.load(x[2])]; F = [ir.OP[i.op] for i in P]
            try: ok = ir.sem([i for i in P if ir.OP[i.op] not in ('FENCT', 'FENCB')], tab=T) == want[k]
            except Exception as e: ok = str(e)
            print('  %.2f cycles, measured %d x, registers %s, %d instructions, same by my check: %s, fences %d' % (x[0], x[1], x[3], len(P), ok, F.count('FENCT') + F.count('FENCB')))
            if s < 1: s += 1; print('\n'.join('      ' + t for t in text(x[2])))
