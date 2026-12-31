"""tall_glow.py: the glow part as it stands in the complete build (ELF=build/patch/zm_talls.elf). Made from t_glow.py: test in the interpreter: the game's own function draws the post-processing on the snapshot; the command lists before / after are played through a small model of the chip's registers:
at every draw all registers must be the same, except for the ones that belong to the change; behind the last draw everything must be the same"""
import json, os
os.environ.setdefault('ELF', '@BO3@/build/patch/zm_talls.elf')
import sys; sys.path[:0] = ['@BO3@/build/wf2/attack_rep/glow1', '@BO3@/build/wf2/post']
from t_cube import *; import glowup; sys.path[:0] = ['@BO3@/build/wf2/attack_rep/glow1']
import pm, glowp; from fx import asm
TP = json.load(open(os.environ['ELF'].replace('.elf', '.parts.json'), encoding='utf8'))['parts']; G = TP['glow_glow']; J = {'parts': {'glow': {'places': [['3d580c', '60000000', 'bl glow_split'], ['3d5908', '60000000', 'bl glow_apply']]}}}; wk = int(G['work'], 16); LO = min(int(v['work'], 16) for v in TP.values() if v['work']); f1 = pm.M('frame1', None); T = 0xc31dc600; HD = 0x30642490; sym = {}
sym = {k: int(v, 16) for k, v in G['sym'].items()}; WORDS = [m.r32(0x3d580c), m.r32(0x3d5908)]; print('complete build: glow at %s, work memory %x (all parts: %x.. set to zero), words %08x %08x' % (G['at'], wk, LO, WORDS[0], WORDS[1]))
m.write(LO, bytes(0x2c9f000 - LO)); m.w32(0x3d580c, 0x60000000); m.w32(0x3d5908, 0x60000000)
at = sym['glow_split']; m.map(0xc31c0000, 0x50000); m.write(0xc31c7000, f1.rd(0xc31c7000, 0x38000)); ref = m.read(0xc31c7000, 0x38000); print('room of the program: head %08x %08x' % (m.r32(HD), m.r32(HD + 12)))
def lists():
    p0 = m.r32(c + 8); r = m.call(0x3d5ae0, vp); assert not r.abi, r.abi; p1 = m.r32(c + 8); return (m.read(p0, p1 - p0) if p1 > p0 else b''), r.n
def play(b):
    """list of (registers, words of the draw) at every BEGIN; registers at the end"""
    R = {}; D = []; X = cmds(b); i = 0
    while i < len(X):
        h, v = X[i]
        if h & 0x3ffff == 0x1808 and v and v[0]:
            j = i; Q = []
            while True:
                Q.append(X[j])
                if X[j][0] & 0x3ffff == 0x1808 and X[j][1] == (0,): break
                j += 1
            D.append((dict(R), Q)); i = j + 1; continue
        if h & 0x40000000: 
            for q in v: R[h & 0xfffc] = R.get(h & 0xfffc, ()) if (h & 0xfffc) in (0x1efc,) else q
        elif h & 0xfffc in (0x1efc,): R[('const', v[0])] = v[1:]
        else:
            for k, q in enumerate(v): R[(h & 0xfffc) + 4 * k] = q
        i += 1
    return D, R
OK = {0x1b14, 0x1ff4}
def fence(k): return False
def diff(a, b): return {k: (a.get(k), b.get(k)) for k in set(a) | set(b) if a.get(k) != b.get(k)}
f = lambda d: ' '.join('%s:%s>%s' % ('%x' % k if isinstance(k, int) else k, '-' if x is None else '%x' % x if isinstance(x, int) else x, '-' if y is None else '%x' % y if isinstance(y, int) else y) for k, (x, y) in sorted(d.items(), key=str))
vt = lambda Q: [(h & 0x3ffff, len(v)) for h, v in Q]
lists(); A, na = lists(); DA, RA = play(A); print('the game: %d draws, %d instructions' % (len(DA), na))
def verts(D): return [Q for _, Q in D]
def show(t, B, nb, want):
    DB, RB = play(B); w = m.r32(wk, 9); print('%s: %d draws, %+d instructions, %+d bytes of commands; work: switch %d split %d drawn %d left %d installed %d unknown %d head %x place %x' % ((t, len(DB), nb - na, len(B) - len(A)) + w[:8])); extra = [i for i in range(len(DB))]
    if len(DB) == len(DA) + 1: ex = DB[11]; rest = DB[:11] + DB[12:]; print('   extra draw against the last glow pass:', f(diff(DB[10][0], ex[0]))); print('   its triangle is the same:', [x[1] for x in ex[1]] == [x[1] for x in DB[10][1]])
    else: rest = DB
    ok = True
    for i, ((ra, qa), (rb, qb)) in enumerate(zip(DA, rest)):
        d = diff(ra, rb); same = len(qa) == len(qb) and all(x == y for x, y in zip(qa, qb))
        if d or not same: print('   draw %d: %s%s' % (i, f(d), '' if same else ', other words in the triangle')); ok = False
        if not same: print('       ', [('%x' % x[0], ['%x' % z for z in x[1]], '%x' % y[0], ['%x' % z for z in y[1]]) for x, y in zip(qa, qb) if x != y][:4], len(qa), len(qb))
    print('   behind the last draw:', f(diff(RA, RB)) or 'every register as before'); assert (len(DB) == len(DA) + 1) == want; return ok
if __name__ == '__main__':
    for x, o, n in J['parts']['glow']['places']: x = int(x, 16); assert m.r32(x) == int(o, 16), (hex(x), hex(m.r32(x))); m.w32(x, 0x48000001 | (sym[n.split()[1]] - x) & 0x3fffffc); assert m.r32(x) in WORDS
    m.w32(wk, 1); show('switch 1 (as the game)', *lists(), False); m.w32(wk, 0); show('first picture', *lists(), True); show('second picture', *lists(), True)
    now = m.read(0xc31c7000, 0x38000); ch = [i for i in range(0x38000) if now[i] != ref[i]]; o = T - 0xc31c7000; print('changed bytes in the chip memory: %x..%x (place %x..%x)' % (0xc31c7000 + min(ch), 0xc31c7000 + max(ch), T, T + 896), 'our programs stand there:', now[o:o + 208] == asm(glowup.SQU) and now[o + 256:o + 624] == asm(glowup.CCU), 'head %08x' % m.r32(HD + 12))
    lists(); B, nb = lists(); print('fourth picture: %+d instructions against the game, distances' % (nb - na), m.r32(wk + 36, 12))
    m.close()
