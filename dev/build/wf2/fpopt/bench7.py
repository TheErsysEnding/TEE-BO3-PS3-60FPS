"""bench7.py set[,set] [rounds] [scene]: pieces of whole pixel programs, the game's own ones (old) and those of fpopt (new), in the test bench (runner of src/fpbench.py): what does the ARRANGEMENT of real programs cost?
All texture accesses are replaced by one cheap access.  Sets: n1 (programs 1 and 930), n2 (1460 and 1477).  bench7.py list [set ...] = print only (offline).  The pieces are made on this PC by chunks.py (chunks_a.pkl, chunks_b.pkl)"""
import sys
src = open('@BO3@/src/fpbench.py', encoding='utf8').read()
cut = src.index('def variants(names):')
more = r'''
import pickle
for n_, tag in (('n1', 'a'), ('n2', 'b')): S[n_] = {k: [[list(w), K] for w, K in L] for k, L in pickle.load(open('@BO3@/build/wf2/fpopt/chunks_%s.pkl' % tag, 'rb')).items()}
for n_ in ('n1', 'n2'):
    for k in S[n_]: assert len(prog(W(S[n_][k]))) <= LEN, (k, len(prog(W(S[n_][k]))))
'''
argv = sys.argv; sys.argv = ['fpbench.py'] + argv[1:]
code = src[:cut] + more + src[cut:]
code = code.replace("print('%-24s %6.3f ms  %+7.3f +- %.3f ms  %6.1f Takte je Pixel%s'", "print('%-90s %6.3f ms  %+7.3f +- %.3f ms  %6.2f Takte je Pixel%s'").replace("print('%-24s keine Zeitstempel' % k)", "print('%-90s keine Zeitstempel' % k)").replace("print('%-8s %-20s", "print('%-8s %-90s")
exec(compile(code, 'fpbench.py', 'exec'), {'__name__': '__main__'})
