"""whole.py elfA elfB [snaps] [whos]: whole picture of the main thread / whole server frame with two finished ELF files on the same snapshot: memory at the end, instructions, system calls"""
import sys, os; A = sys.argv[1:]; sys.argv = ['x']; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
sys.path.insert(0, '@BO3@/build/wf1/r2_main'); import base
base.BLD = '@BO3@/build/wf1/attack_fig/bld/'; os.makedirs(base.BLD, exist_ok=True)
P = '@BO3@/build/patch/'; EA, EB = [P + x + '.elf' for x in A[:2]]; snaps = (A[2] if len(A) > 2 else 'fire,r20c').split(','); whos = (A[3] if len(A) > 3 else 'main,server').split(',')
def one(snap, who, elf):
    m = base.mk(snap, who, elf=elf); m.option('cleanstack', 1); m.keep(); r = base.go(m, who, snap, elf); M = {}
    for a, o, b in m.changed():
        for i in range(0, len(b)): M[a + i] = b[i]
    s = [x[0] for x in m.seen2]; w = m.where(r)[:160]; m2 = {a: m.read(a, 1)[0] for a in ()}; return M, r.n, w, s, r.stop, m
def groups(d, gap=16):
    g = []
    for x in d:
        if g and x - g[-1][1] <= gap: g[-1][1] = x; g[-1][2] += 1
        else: g.append([x, x, 1])
    return g
for snap in snaps:
    for who in whos:
        Ma, na, wa, sa, ta, m = one(snap, who, EA); m.close(); Mb, nb, wb, sb, tb, m = one(snap, who, EB)
        d = sorted({x & ~3 for x in set(Ma) | set(Mb) if Ma.get(x) != Mb.get(x)})
        rd = lambda M, q: ''.join('%02x' % M[q + i] if q + i in M else '..' for i in range(4))
        work = [x for x in d if 0x2c90000 <= x < 0x2ca0000]; stack = [x for x in d if 0xd0000000 <= x < 0xd0200000]; rest = [x for x in d if x not in set(work) and x not in set(stack)]
        print('%s %s: %s -> %s, %d -> %d instructions (%+.1f %%), words different: own work memory %d, stack %d, other %d; system calls %d / %d %s' % (snap, who, ta, tb, na, nb, 100 * (nb / na - 1), len(work), len(stack), len(rest), len(sa), len(sb), {n: (sa.count(n), sb.count(n)) for n in set(sa) | set(sb) if sa.count(n) != sb.count(n)}), flush=True)
        for g in groups(rest)[:25]: print('     %x..%x (%d) %s | %s' % (g[0], g[1] + 4, g[2], ' '.join(rd(Ma, g[0] + 4 * i) for i in range(4)), ' '.join(rd(Mb, g[0] + 4 * i) for i in range(4))))
        for g in groups(stack)[:6]: print('     stack %x..%x (%d) %s | %s' % (g[0], g[1] + 4, g[2], ' '.join(rd(Ma, g[0] + 4 * i) for i in range(4)), ' '.join(rd(Mb, g[0] + 4 * i) for i in range(4))))
        m.close()
