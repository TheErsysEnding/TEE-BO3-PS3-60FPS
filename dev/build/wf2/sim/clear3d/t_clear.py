"""t_clear.py: the game's own function 43d278 (small HUD pictures, step 46) in the interpreter, original against patched, with the views of the snapshots and with thousands of made-up windows.
1. the chip commands are the same except for one scissor in front of the clear;
2. a model of the target (which pixels are not zero) goes through both command lists: behind every clear the whole target must be zero in both, no matter how the windows move from picture to picture"""
import sys, struct, json, random; import numpy as np; ARG = sys.argv[1:]; sys.argv = ['x']; sys.path[:0] = ['@BO3@/src/ppc']; sys.dont_write_bytecode = True
import ppcrun
P = '@BO3@/build/wf2/sim/clear3d/'; J = json.load(open(P + 'part.json')); AT = int(J['at'], 16); CLW = int(J['work'], 16); code = open(P + 'clear3d.bin', 'rb').read(); old = int(J['parts']['clear3d']['places'][0][1], 16); LI = 0x30100000
def cmds(b):
    i = 0; L = []; w = struct.unpack('>%dI' % (len(b) // 4), b)
    while i < len(w):
        k = w[i] >> 18 & 2047
        if w[i]: L.append((w[i] & 0xffff if w[i] & 3 == 0 else w[i], w[i + 1:i + 1 + k]))        # a word 0 only fills up to the next 16 bytes
        i += 1 + k
    return L
class Target:
    """dirty pixels of the target: every BEGIN/END is taken as if it filled its whole scissor"""
    def __init__(s): s.z = np.ones((544, 1024), bool)        # unknown at the start
    def run(s, L):
        sc = (0, 0, 1024, 544); ok = True
        for me, v in L:
            if me == 0x8c0: sc = (v[0] & 0xffff, v[1] & 0xffff, (v[0] & 0xffff) + (v[0] >> 16), (v[1] & 0xffff) + (v[1] >> 16))
            elif me == 0x1d94: assert v[0] == 0xf0; s.z[sc[1]:sc[3], sc[0]:sc[2]] = False; ok &= not s.z.any(); s.area = (min(sc[2], 1024) - sc[0]) * (min(sc[3], 544) - sc[1])
            elif me == 0x1808 and v[0]: s.z[sc[1]:sc[3], sc[0]:sc[2]] = True
        return ok
for sn in ARG or ('r20', 'fire'):
    m = ppcrun.Machine(ppcrun.BASE, snap='@BO3@/logs/snap/' + sn); m.map(LI, 0x100000)
    try: m.map(CLW & ~0xfff, 0x1000)
    except Exception as e: pass
    ctx = m.r32(0xa79bd4); c = m.r32(ctx + 160); m.w32(c + 8, LI); m.w32(c + 4, LI + 0x80000); m.hook(0xa3b684, ret=0); m.write(AT, code); m.write(CLW, bytes(32)); m.keep(); state = bytes(32); tb = [1 << 32]
    g = m.r32(0x1947d00); base = m.r32(g + 0xda2cc); print(sn, 'views at %x, list %x' % (base, c)); good = total = 0
    def go(on, vp, room=None, win=None, dt=1300000, typ=1, sw=0):
        """one call; for the patched one the work memory of the last call stays"""
        global state
        m.reset(); m.w32(0x43d538, 0x48000001 | (AT - 0x43d538) & 0x3fffffc if on else old); m.write(CLW, state)
        if room is not None: m.w32(c + 4, LI + room)
        for a, v in win or (): m.write(a, v)
        if on: tb[0] += dt
        m.w32(CLW, sw); m.option('tb', tb[0]); r = m.call(0x43d278, m.r32(vp + 1888), vp + 2196, m.r32(vp + 1908), typ, check=False); assert r.stop == 'ret' and not r.abi, (r.stop, r.abi)
        if on: state = m.read(CLW, 32)
        return m.read(LI, m.r32(c + 8) - LI), r
    def same(A, B):
        """B = A plus one scissor in front of the clear"""
        k = next((x for x in range(min(len(A), len(B))) if A[x] != B[x]), None); return k is not None and A[k:] == B[k + 1:] and B[k][0] == 0x8c0 and B[k + 1][0] == 0x1d90
    for i in range(4):
        vp = base + 2608 * i
        if not m.r32(vp + 1888): continue
        W = [struct.unpack('>4h', m.read(vp + 2196 + 8 * k, 8)) for k in range(22)]; used = [k for k in range(22) if m.read(vp + 2196 + 382 + k, 1) != b'\0']; state = bytes(32); TA, TB = Target(), Target()
        a, ra = go(0, vp); A = cmds(a); b, rb = go(1, vp); B = cmds(b); t1 = B == A and TA.run(A) and TB.run(B) and TB.area == 557056; b, rb = go(1, vp); B = cmds(b); t2 = same(A, B) and TB.run(B) and TB.area == 33348; total += 2; good += t1 + t2
        print('  view', i, 'windows', [W[x] for x in used], '| first call: whole clear, same bytes', t1, '| second call: one scissor more', t2, 'pixels cleared', TB.area, '| instructions', ra.n, rb.n)
        b, rb = go(1, vp, sw=1); total += 1; good += cmds(b) == A; b, rb = go(1, vp, dt=9000000); total += 1; good += cmds(b) == A; print('     switch 1: as the game; 0.11 s later: whole clear; both right:', good == total); TB.run(cmds(b))
        # windows that move, change their size, appear and disappear from picture to picture
        random.seed(5); bad = 0; ar = 0; N = 400
        for q in range(N):
            ww = [(vp + 2196 + 8 * k, struct.pack('>4h', *(W[k] if random.random() < .5 else (random.choice((0, 1, 2, random.randrange(900))), random.choice((0, 1, 2, random.randrange(480))), random.randrange(1, 124), random.randrange(1, 64))))) for k in used]
            ww += [(vp + 2196 + 382 + k, bytes([random.random() < .7])) for k in used[1:]]; dt = random.choice((900000, 1300000, 2600000, 7900000, 8100000, 90000000))
            A, B = cmds(go(0, vp, win=ww)[0]), cmds(go(1, vp, win=ww, dt=dt)[0]); o1, o2 = TA.run(A), TB.run(B); ok = o1 and o2 and (same(A, B) if dt < 7995392 else A == B); bad += not ok; ar += TB.area
        total += 1; good += not bad; print('     %d pictures with changing windows: target zero behind every clear and all other commands the same, wrong: %d (cleared on average %d pixels)' % (N, bad, ar // N))
        # no room for our three words: the clear function of the game asks for new memory, everything as in the original
        full = go(0, vp)[0]; w = struct.unpack('>%dI' % (len(full) // 4), full); at = next(x for x in range(len(w)) if w[x] == 0x41d90); cb = m.r32(m.r32(c + 12)); n = []
        def more(q): n.append(q.r32(c + 8)); q.w32(c + 4, LI + 0x80000); return 0
        m.hook(cb, py=more); go(1, vp)
        for left in (0, 4, 8): a, ra = go(0, vp, room=4 * at + left); b, rb = go(1, vp, room=4 * at + left); total += 1; good += a == b; print('     room ends %d bytes behind the place: same bytes as the original %s' % (left, a == b))
        a, ra = go(1, vp, room=4 * at + 12); b, rb = go(1, vp); total += 1; good += a == b and same(cmds(full), cmds(a)); print('     room for exactly three words: they are written', a == b); m.hook(cb, ret=0)
    print(sn, 'right', good, 'of', total, 'counters small / whole', struct.unpack('>2I', state[20:28])); m.close()
