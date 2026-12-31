"""vplive.py: ALL vertex programs of the map in the RUNNING game against the shorter ones (made by the converter c/vpregen.c, the same code as in the patch), switched with one command.
  vplive.py make [recording] [forms]   PC: reads all programs out of a recording of THIS session (logs/snap/frame2 by default), makes the new ones -> live/live.pkl.  forms: safe,dual,full (default)
  vplive.py list                       PC: what is in it
  vplive.py test [recording]           PC: the switch code in the PPC interpreter on the memory of the recording
  vplive.py load                       console: checks that the room is free, loads, checks every program (sum over all words); answer: how many programs are ready
  then switch with  mcall d50000 0 (old) | 1 (safe) | 2 (dual) | 3 (full) | 4 (the OLD programs behind the same jumps: the fair base for 1 to 3), or in place without jumps (see CMD)
  vplive.py cmd [names]                PC: prints the variants for stepts.py and pausab.py, names out of: alt sprung safe dual full alt_im safe_im dual_im full_im (im = written into the old place, as in the patch)
  vplive.py bild [scene]               console: pictures old / safe / old / dual / old / full / old in the frozen scene against each other
  vplive.py out                        console: old programs back, room zero again: ALWAYS before leaving the map
safe = only instruction forms the game's own compiler uses; dual = also 'result into an output AND a register' with MUL/ADD/DPx; full = also EX2 and DPH paired with a scalar/vector operation."""
import sys, os, struct, pickle, re; sys.path[:0] = ['@BO3@/src', '@BO3@/build/wf2/vp', '@BO3@/build/wf2/vp/c']; A = sys.argv[1:]; sys.argv = ['x']
L = '@BO3@/build/wf2/vp/live/'; AT = int(os.environ.get('VPAT', 'd50000'), 16); AREAS = ((0x32a40000, 0x32b80000), (0x39017000, 0x392f0000), (0x37ea6000, 0x37fb0000), (0x38295000, 0x38440000), (0x38697000, 0x38840000)); KIND = {1: 'model/wall', 2: 'figure', 3: 'rain'}
def make(rec, forms, other=None, extra=()):
    """other = function(R, P, form) -> {address: (kind, number of instructions, words)} for test programs, extra = further programs that get the jumps too"""
    from simall import recblocks, convert, Mem; import cload; cload.O = L
    m, R, P = recblocks(rec); N = {f: (other or (lambda R, P, f: convert(R, f)))(R, P, f) for f in forms}; ch = sorted(set().union(*N.values()) | {a for a in extra if a in R}); assert ch; bl = []; seen = {}
    # room: free (zero) in the recording and in two older ones
    old = [Mem().snap(x) for x in ('r20', 'fire')]; need = 0; V = 2 + len(forms); T = 16 + 4 * len(ch) * (3 + V) + 127 & ~127
    def short(w):
        i = 0
        while w[i] != 0x20000: i += 1 + (w[i] >> 18 & 0x7ff)
        return tuple(w[:i + 1])
    need = T + sum(4 * len(w) + 127 & ~127 for w in {short(N[f][a][2]) for f in forms for a in N[f]} | {short(R[a]) for a in ch}); area = None
    for a, e in AREAS:
        e = min(e, a + need + 4095 & ~4095)
        if e - a >= need and all((b := x.b(a, e - a)) is None and x is not m or b is not None and not any(b) for x in [m] + old): area = (a, e); break
    assert area, 'no free room of %d bytes' % need; at = area[0] + T; rows = []
    def put(w):
        nonlocal at
        if w not in seen: seen[w] = at; bl.append((at, struct.pack('>%dI' % len(w), *w))); at = at + 4 * len(w) + 127 & ~127
        return seen[w]
    for a in ch:
        w = R[a]; s = 0; assert w[0] == 0x81e9c
        for x in w[1:]: s = s * 31 + x & 0xffffffff
        rows += [a, len(w), s, 0x81e9c] + [0x20000000 | put(short(N[f][a][2])) - 0x30000000 if a in N[f] else 0x20000000 | put(short(w)) - 0x30000000 for f in forms] + [0x20000000 | put(short(w)) - 0x30000000]
    assert at <= area[1]; tab = struct.pack('>%dI' % (4 + len(rows)), len(ch), V, *area, *rows); code, y = cload.build([L + 'vpsw.c'], AT, ['TABLE=%d' % area[0], 'AREA0=%d' % area[0], 'AREA1=%d' % area[1]], 'vpsw')
    entry = y.get('.vpsw', AT); assert entry == AT, hex(entry); info = {a: [N[f][a][:2] if a in N[f] else None for f in forms] + [len(P[a][0])] for a in ch}; noim = [f for f in forms if any(len(short(N[f][a][2])) > len(R[a]) for a in N[f])]
    J = dict(rec=rec, forms=forms, noim=noim, area=area, tab=(area[0], tab), blocks=bl, code=code, n=len(ch), info=info); pickle.dump(J, open(PKL, 'wb')); print('%s: %d programs, %d rewritten, forms %s, %d bytes in %x..%x (free also in older recordings), switch code %d bytes at %x' % (rec, len(R), len(ch), ','.join(forms), need, *area, len(code), AT)); return J
def cmd(nm):
    """commands of a variant; the variants in place first send the chip to a copy of the old programs, then the places are written"""
    J = get(); V = 1 + len(J['forms']); c = lambda k: 'mcall %x %x' % (AT, k); n, _, im = nm.partition('_'); assert not (im and n in J.get('noim', ())), 'longer than the old place'; k = 0 if n == 'alt' else V if n == 'sprung' else 1 + J['forms'].index(n)
    back = [c(V), 'wait 120', c(0x20), 'wait 20', c(0)]; return ','.join([c(V), 'wait 120', c(0x20 + k), 'wait 20', c(0)] if im else back if nm == 'alt' else [c(k)])
PKL = L + os.environ.get('VPPKL', 'live.pkl')
def get(): return pickle.load(open(PKL, 'rb'))
def test(rec):
    from tppc import Cpu; from simall import recblocks; from vplib import parse_block; J = get(); m, R, P = recblocks(rec); s = Cpu(); s.ov = {AT + i: struct.unpack_from('>I', J['code'], i)[0] for i in range(0, len(J['code']), 4)}; W = {}
    base = s.byte; s.byte = lambda a: s.m[a] if a in s.m else (m.b(a, 1) or b'\0')[0] if a >= 0x30000000 else base(a)
    def call(v): s.g[1] = 0x2f000000; s.g[3] = v; s.st = []; s.n = 0; s.lr = 0xdead0000; s.run(AT, 40000000); return s.g[3] & 0xffffffff
    J['area'], x = (J['area'][0], J['area'][0] + 0x400), 0
    for a, b in J['blocks'] + [J['tab']]:
        for i, c in enumerate(b): s.m[a + i] = c
    keep = dict(s.m); n = call(0x100); assert n == J['n'], (n, J['n']); print('check', n, 'instructions', s.n)
    nv = len(J['forms']) + 2
    for v in (list(range(1, nv - 1)) + [0, nv - 2, 1, 0, nv - 1, 0, nv] if J.get('noim') else (1, 2, 3, 0, 3, 1, 0, nv - 1, 0, nv)):
        r = call(v); wr = [(a, x) for a, k, x in s.st if a >= 0x30000000]
        if v == nv: assert r == 0xffffffff and not wr; continue
        assert r == J['n'] == len(wr) and {a for a, x in wr} == set(J['info']); t = 0
        for a, x in wr:
            if x == 0x81e9c: continue
            p = parse_block(lambda q: s.rd(q, 4), 0x30000000 + (x & 0x1ffffffc)); assert p and len(p[0]) and p[0][-1] is not None; t += 1
        print('version', v, 'jumps', t, 'instructions', s.n)
    if J.get('noim'): assert {a: c for a, c in s.m.items() if a >= 0x30000000 and a not in keep and c != (m.b(a, 1) or b'?')[0]} == {}; print('all words as before'); return
    from simall import convert; N = {f: convert(R, f) for f in J['forms']}; call(0x21); assert not [1 for a, k, x in s.st if a >= 0x30000000]; print('writing in place is refused while the chip uses the place')
    for v in (1, 0, 2, 3, 0):
        call(nv - 1); r = call(0x20 + v); assert r == J['n']; call(0)
        for a in J['info']:
            w = R[a]; want = w if not v or a not in N[J['forms'][v - 1]] else N[J['forms'][v - 1]][a][2]; got = [s.rd(a + 4 * i, 4) for i in range(len(w))]; assert got == want, '%x' % a
        print('version', v, 'written in place: every word as the converter makes it')
    assert {a: c for a, c in s.m.items() if a >= 0x30000000 and a not in keep and c != (m.b(a, 1) or b'?')[0]} == {}; print('all words as before')
    a = sorted(J['info'])[5]; s.wr(a, 4, 0x12345678); assert call(1) == J['n'] - 1 and s.rd(a, 4) == 0x12345678; print('a program that was overwritten by somebody else is left alone')
if __name__ == '__main__' and A:
    c = A[0]
    if c == 'make': make(A[1] if len(A) > 1 else 'frame2', A[2].split(',') if len(A) > 2 else ['safe', 'dual', 'full'])
    elif c == 'sim': sys.exit(1)
    elif c == 'list':
        J = get(); print(J['rec'], J['forms'], '%x..%x' % J['area'])
        for a, q in J['info'].items(): print('%x %3d instructions -> %s  %s' % (a, q[-1], ' / '.join(str(x[1]) if x else '-' for x in q[:-1]), KIND.get(next((x for x in q[:-1] if x), (0,))[0], '?')))
    elif c == 'cmd':
        # klein = also in a window of 8x8 pixels in step 15 (only the work on the corners); the first variant opens the window again
        kl = 'klein' in A; nm = [x for x in A[1:] if x != 'klein'] or ['alt', 'sprung'] + [x + '_im' for x in get()['forms']]; o = ['"%s=%s"' % (n, ('clip 0 0 0,' if kl else '') + cmd(n)) for n in (nm[:1] if kl else nm)]
        if kl: o += ['"k_%s=clip 15 8 8,%s"' % (n, cmd(n)) for n in nm]
        print(' '.join(o))
    elif c == 'test': test(A[1] if len(A) > 1 else 'frame2')
    else:
        from ps3 import ftp; from remote import send; import ldfile; f = ftp(); J = get(); sw = 'mcall %x ' % AT; num = lambda t: int(re.search(r'call -> ([0-9a-f]+)', t)[1], 16)
        try:
            if c == 'load':
                ldfile.load(f, [(AT, J['code'])]); t = send(f, sw + '200', 15, 1.5); assert num(t) == 0, 'the room %x..%x is not free (loaded already? then first: vplive.py out): %s' % (*J['area'], t[-200:])
                print(ldfile.load(f, J['blocks'] + [J['tab']]).strip()[-90:]); n = num(send(f, sw + '100', 15, 1.5)); print(n, 'of', J['n'], 'programs are the same as in the recording and ready' + ('' if n == J['n'] else ': the others stay as they are (other session? then: vplive.py out, new recording, make)'))
            elif c == 'out': print(send(f, cmd('alt').replace(',', '; ') + '; wait 500', 15, 1.5).strip()[-60:]); a, e = J['area']; print(ldfile.load(f, [(x, bytes(min(0x40000, e - x))) for x in range(a, e, 0x40000)]).strip()[-90:]); print('not free words:', num(send(f, sw + '200', 15, 1.5)))
            elif c == 'bild':
                import crowd, zpic; from zpic import shot, np as N; sc = int(A[1]) if len(A) > 1 else 0; SC = [(857, -5331, 0), (857, -5331, 90), (1400, -5335, 180), (857, -5331, 180), (1400, -5335, 0), (1400, -5335, 90), (857, -5331, 45), (1400, -5335, 270)]; x, y, yaw = SC[sc]
                send(f, sw + '0; w32 %x 1f4; tp %d %d 128 0 %d; wait 4000; tp %d %d 128 0 %d; wait 300; pad 150 0008; wait 1500' % (crowd.total(), x, y, yaw, x, y, yaw), 40, 1.5, 6); o = [0] + [q for v in range(1, 1 + len(J['forms'])) for q in (v, 0)]; P = []; nm = ['old'] + J['forms']
                try:
                    for i, v in enumerate(o): send(f, sw + '%d; wait 700' % v, 20, 1.2); P.append(shot(f, 'vplive_%d_%02d' % (sc, i)))
                    for i in range(len(P)):
                        for j in (i + 1, i + 2):
                            if j < len(P): d = N.abs(P[i] - P[j]).max(2); d[:250, :300] = 0; d[:140] = 0; d[670:] = 0; print('%-5s %-5s largest %3d, pixels >0: %6d, >2: %6d, >8: %6d' % (nm[o[i]], nm[o[j]], d.max(), (d > 0).sum(), (d > 2).sum(), (d > 8).sum()), flush=True)
                finally: print(send(f, cmd('alt').replace(',', '; ') + '; pad 150 0008; wait 500; where', 15, 1.5).strip()[-200:])
            else: print(__doc__)
        finally: f.quit()
