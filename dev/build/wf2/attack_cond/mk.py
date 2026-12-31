"""mk.py: the changed words of the repaired part A (count2.S): writes words.json {program: [[image address, old, new], ...]} (sites and code);
with 'test' builds the jobs for the PC: Dm, Lm = whole part, Dh, Lh = only the shorter helper functions, Ds, Ls = whole part without the switch word"""
import sys, struct, json, subprocess, os
A = '@BO3@/build/wf2/attack_cond/'
IMG = {'depth': ('@BO3@/build/spe/r_draw_depth.bin', 0xbc8280), 'lit': ('@BO3@/build/spe/r_draw_lit.bin', 0xb81e80)}
ORG = {'depth': 0x968, 'lit': 0x1838}; MORE = {'depth': 0x15260, 'lit': 0x1f9d0}
SITE = {'depth': ((0x4874, 'fetch', 0x4728), (0x4af8, 'fetch', 0x4728), (0x4ab0, 'draw', 0x4428), (0x12108, 'hook', 0x1a8)), 'lit': ((0x8e6c, 'fetch', 0x83c0), (0x9420, 'fetch', 0x83c0), (0x92e0, 'draw', 0x80c8), (0x1c540, 'hook', 0x1258))}
brsl = lambda a, t: 0x33000000 | ((t - a >> 2) & 0xffff) << 7
def words(p, o='obj'):
    d = open(IMG[p][0], 'rb').read(); W = []; S = {l.split()[2]: int(l.split()[0], 16) for l in open(A + o + '/%s.sym' % p) if len(l.split()) == 3}
    for f, k in (('c', ORG[p]), ('m', MORE[p])):
        c = open(A + o + '/%s_%s.bin' % (f, p), 'rb').read(); assert len(c) == 624 if f == 'c' else len(c) <= 120 and len(c) % 4 == 0
        W += [[k + i, struct.unpack_from('>I', d, k + i)[0], struct.unpack_from('>I', c, i)[0]] for i in range(0, len(c), 4)]
    for a, l, old in SITE[p]: v = struct.unpack_from('>I', d, a)[0]; assert v == brsl(a, old), (hex(a), hex(v)); W.append([a, v, brsl(a, S[l])])
    return W, S
if __name__ == '__main__':
    o = [x[4:] for x in sys.argv if x.startswith('obj=')]; o = o[0] if o else 'obj'; tag = [x[4:] for x in sys.argv if x.startswith('tag=')]; tag = tag[0] if tag else ''
    R = {p: words(p, o)[0] for p in IMG}
    if o == 'obj': json.dump(R, open(A + 'words.json', 'w', newline='\n'))
    for p in R: print(p, len(R[p]), 'words, changed', sum(a[1] != a[2] for a in R[p]))
    for p, k in (('depth', 'D'), ('lit', 'L')):
        f = ['+' + A + o + '/%s_%s.bin@%x' % (q, p, k2) for q, k2 in (('c', ORG[p]), ('m', MORE[p]))]; s = ['%x=%08x' % (a, n) for a, _, n in R[p][-4:]]; sw = ['%x=%08x' % tuple(R[p][3][:2])]
        L = []
        if 'test' in sys.argv: L = [('m', s), ('h', []), ('s', s + sw)]
        elif 'one' in sys.argv: L = [('m', s)]
        for n, extra in L:
            r = subprocess.run([sys.executable, A + 'mkjob.py', p, k + n + tag] + f + extra, capture_output=True, text=True, env=dict(os.environ, PYTHONIOENCODING='utf8')); print(k + n + tag, (r.stdout + r.stderr).strip().split('\n')[-1])
