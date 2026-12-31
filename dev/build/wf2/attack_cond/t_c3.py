"""t_c3.py: sim's clear3d with own cases: the function 43d278 is called up to three times per picture with other window types (0, 1, 2), windows come and go, pauses, time register at its roll over, windows at the borders of the target.
Model of the target: 1 = not zero.  Strict rule: behind every clear the whole target is zero (as in the game); weaker rule (enough for the picture): every window in use with 2 pixels around it is zero behind the clear.
Deliberate mistakes in the part have to be found."""
import dis, inspect                                            # first: another folder in the path has a dis.py of its own
import sys, struct, random; sys.argv = ['x']; sys.path[:0] = ['@BO3@/build/wf2/attack_cond', '@BO3@/build/wf2/post']
from t_d import *; import numpy as np; from t_d2 import flat
AC, CL = 0xdc3200, 0x2c9e000; P = '@BO3@/build/wf2/sim/clear3d/clear3d.S'; SRC3 = open(P, encoding='utf8').read()
def build(s): p = H + 'out/c3.S'; open(p, 'w', newline='\n', encoding='utf8').write(s); return ppcrun.ppc([p], AC, defs=('CLW=%#x' % CL,), syms={'a427994': 0x427994}, out='attack_cond_far')
MUT = {'n1 last windows forgotten (right)': ('    add 11,11,6\n    lhz 8,10(12)', '    lhz 8,10(12)'), 'n2 last windows forgotten (left)': ('    add 9,9,6\n    lhz 8,6(12)', '    lhz 8,6(12)'), 'n3 last top forgotten': ('    add 10,10,6\n    bge 2f', '    bge 2f'),
       'n4 pause not looked at': ('    bge 2f\n    beq 1,2f', '    nop\n    beq 1,2f'), 'n5 left not limited to 0': ('    andc 9,9,6\n', ''), 'n6 room not looked at': ('    cmplw 0,11\n    bgt 2f', '    cmplw 0,11\n    nop')}
V = {'game': None, 'sim': build(SRC3)}
for k, (a, b) in MUT.items(): assert SRC3.count(a) == 1, (k, SRC3.count(a)); V[k] = build(SRC3.replace(a, b))
print('bytes', len(V['sim'][0]), 'same code as the finished file:', V['sim'][0][:296] == open('@BO3@/build/wf2/sim/clear3d/clear3d.bin', 'rb').read()[:296] or 'other address of the work memory')
def cmds(b):
    w = struct.unpack('>%dI' % (len(b) // 4), b); i = 0; L = []
    while i < len(w):
        k = w[i] >> 18 & 2047
        if w[i]: L.append((w[i] & 0xffff, w[i + 1:i + 1 + k]))
        i += 1 + k
    return L
class Tgt:
    def __init__(s): s.z = np.ones((544, 1024), bool); s.n = 0
    def run(s, L, win):
        sc = (0, 0, 1024, 544); strict = weak = True; odd = 0
        for me, v in L:
            if me == 0x8c0: sc = (v[0] & 0xffff, v[1] & 0xffff, (v[0] & 0xffff) + (v[0] >> 16), (v[1] & 0xffff) + (v[1] >> 16)); odd += v[0] >> 16 > 4096 or v[1] >> 16 > 4096 or v[0] & 0xffff > 4095 or v[1] & 0xffff > 4095
            elif me == 0x1d94:
                s.z[sc[1]:sc[3], sc[0]:sc[2]] = False; strict &= not s.z.any(); s.n += (min(sc[2], 1024) - sc[0]) * (min(sc[3], 544) - sc[1])
                for x, y, w, h in win: weak &= not s.z[max(y - 2, 0):y + h + 2, max(x - 2, 0):x + w + 2].any()
            elif me == 0x1808 and v[0]: s.z[sc[1]:sc[3], sc[0]:sc[2]] = True
        return strict, weak, odd
found = {}
for sn in ('r20', 'fire'):
    m, c = machine(sn); g = m.r32(0x1947d00); vp = m.r32(g + 0xda2cc); lst, p5 = m.r32(vp + 1888), m.r32(vp + 1908); WB = vp + 2196; rec = m.read(WB, 412); used = [k for k in range(22) if rec[382 + k]]
    print(sn, 'windows in use', [(struct.unpack_from('>4h', rec, 8 * k), 'type %d' % rec[272 + k], struct.unpack_from('>H', rec, 294 + 2 * k)[0], struct.unpack_from('>H', rec, 338 + 2 * k)[0]) for k in used], 'counts', struct.unpack_from('>2I', rec, 404))
    try: m.map(CL & ~0xfff, 0x1000)
    except Exception: pass
    m.keep()
    for v, X in V.items():
        rnd = random.Random(11); T = Tgt(); state = bytes(32); tb = 0xfff00000 - 40 * 1300000; bad = weakbad = odd = calls = drawn = 0
        for pic in range(90):
            R = bytearray(rec)
            for k in range(22):
                R[382 + k] = 0
                if rnd.random() < .3:
                    w, h = rnd.randrange(1, 300), rnd.randrange(1, 200); x, y = rnd.choice((0, 1, 2, 1024 - w, rnd.randrange(1024 - w))), rnd.choice((0, 1, 2, 544 - h, rnd.randrange(544 - h)))
                    struct.pack_into('>4h', R, 8 * k, x, y, w, h); R[272 + k] = rnd.randrange(3); struct.pack_into('>H', R, 294 + 2 * k, 1); struct.pack_into('>H', R, 338 + 2 * k, 1); R[382 + k] = 1
            for typ in (0, 1, 2):
                if rnd.random() < .2: continue
                m.reset(); m.write(AC, X[0] if X else bytes(4)); m.w32(0x43d538, 0x48000001 | (AC - 0x43d538) & 0x3fffffc if X else 0x4bfea45d); m.write(CL, state); m.write(WB, bytes(R)); room = rnd.random() < .1
                # little room in the command memory in front of the clear: the game's own function then asks for more, the part must not write over the end
                m.option('tb', tb & (1 << 64) - 1); q0 = m.r32(c + 8); r = m.call(0x43d278, lst, WB, p5, typ, check=False); assert r.stop == 'ret' and not r.abi, (r.stop, r.abi, r.msg)
                q1 = m.r32(c + 8); state = m.read(CL, 32); win = [struct.unpack_from('>4h', R, 8 * k) for k in range(22) if R[382 + k] and R[272 + k] == typ]
                if q1 > q0:
                    L = cmds(m.read(q0, q1 - q0)); s, w_, o = T.run(L, win); calls += 1; bad += not s; weakbad += not w_; odd += o; drawn += sum(x[0] == 0x1808 and x[1][0] != 0 for x in L)
                tb += rnd.choice((300000, 400000))
            tb += rnd.choice((500000, 1300000, 1300000, 2600000, 90000000))
            if rnd.random() < .04: T.z[:] = True; tb += 90000000            # the memory was used for something else during a long pause (loading)
        if v == 'game' or v == 'sim' or bad: print('   %-38s calls with commands %d, draws %d, target not all zero behind the clear %d, a window not clean %d, scissor out of range %d, pixels cleared on average %d' % (v, calls, drawn, bad, weakbad, odd, T.n // max(calls, 1)))
        if bad or odd: found[v] = found.get(v, 0) + bad + odd
    # end of the command memory: 0..40 free words in front of the call of the clear
    for v in ('sim', 'n6 room not looked at'):
        over = whole = 0
        for free in range(0, 60):
            X = V[v]; m.reset(); m.write(AC, X[0]); st = struct.pack('>I4H5I', 0, 10, 10, 200, 100, 0, tb - 1000 & 0xffffffff, 0, 0, 0); m.write(CL, st); m.write(WB, rec); m.option('tb', tb & (1 << 64) - 1)
            LI = 0x30100000; m.w32(c + 8, LI); m.w32(c + 4, LI + 4 * free); st4 = {}
            # stands directly in front of the part: call the part alone with a rectangle in the stack of the caller
            m.write(0x2c9e080, struct.pack('>4h', 20, 20, 50, 50)); m.hook(0x427994, stop=True); r = m.call(AC, 0x195ae70, 240, 0x2c9e0a0, 0, 0, 0x2c9e080, check=False); m.unhook(0x427994); e = m.r32(c + 8); over += e > LI + 4 * free; whole += e == LI
        print('   end of the command memory, %-26s 60 sizes: written over the end %d, whole clear instead %d' % (v, over, whole))
        if over: found[v] = found.get(v, 0) + over
    m.close()
print('found:', found); print('mistakes found %d of %d; sim %s' % (sum(k in found for k in MUT), len(MUT), 'WRONG' if 'sim' in found else 'right'))
