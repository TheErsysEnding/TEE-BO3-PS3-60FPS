"""mkseeds.py: adds the edge smoothing forms without condition codes (LRP chooses) to res/seeds.pkl, for the other agent's search (every form = a family of its own there); checks every start program with ir.py and with the search's own generator"""
import os, sys, pickle, random; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); sys.argv = ['x']; W = '@BO3@/build/wf2/fpload/'; sys.path[:0] = ['@BO3@/build/wf2/post', '@BO3@/src', W]
import forms13, forms14, ir, cyc; from fx import asm
import importlib.util
s = importlib.util.spec_from_file_location('gen', W + 'gen.py'); gen = importlib.util.module_from_spec(s); s.loader.exec_module(gen)
F = '@BO3@/build/wf2/post/res/seeds.pkl'; D = pickle.load(open(F, 'rb')); G = gen.Gen(build=False); R = random.Random(7); O = []
for name, P, ctl, head in D:
    if name.startswith('edge'):
        P = [b for b in P if ir.sem(ir.load(b), tab=(T := {})) == ir.sem(ir.load(asm(forms13.FX13)), tab=T)]; n0 = len(P)
        for f in ('FX15B', 'FX15', 'FX15M', 'FX15A'):
            b = asm(getattr(forms14, f)); T = {}; L = ir.load(b); want = ir.sem(L, ('H', 0), T); P.append(bytes(b)); cur = L; k = 0
            for q in range(400):
                x = ir.mutate(cur, R, 8, ('H', 0), want, T, tries=60)
                if x is not None: cur = x; k += 1
                if q % 100 == 99: assert ir.sem(cur, ('H', 0), T) == want; P.append(bytes(ir.save(cur)))
            print(f, 'orders', 5, 'changes', k)
        print('edge smoothing: %d + %d start programs' % (n0, len(P) - n0))
    vol = gen.VOL | 1 << 1 if 'colour' in name else gen.VOL; r = [G.add(bytes(b), ctl, vol) for b in P]; print(name, 'accepted', sum(x[0] >= 0 for x in r), 'of', len(P), 'registers', sorted({x[1] for x in r})); assert all(x[0] >= 0 for x in r)
    for x in r[::5]: L = [y for y in G.make(x[0], 40, 3, 8) if y]; print('   variants of one start: %d of 40, all the same calculation: %s' % (len(L), all(G.same(x[0], G.add(y[0], ctl, vol)[0]) for y in L[:10])))
    O.append((name, [bytes(b) for b in P], ctl, head))
G.close(); pickle.dump(O, open(F, 'wb')); print('written', F, [(n, len(p)) for n, p, _, _ in O])
