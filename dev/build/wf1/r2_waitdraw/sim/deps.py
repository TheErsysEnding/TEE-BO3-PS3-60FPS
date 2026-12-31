"""deps.py snap [from]: can 3e93ec / 3e8050 / 3e8480 and the jobs r_sceneents_* come earlier (at 41e8a0 instead of 41e9b4)?
W  = what is written between 41e8a0 and 41e9b4 (main, helper jobs, SPE jobs), R2 = what is read there; W2, R = the same for the block that shall move, with its jobs.  Any common byte is printed"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_waitdraw/sim'); from sim import *; import bisect
sn = sys.argv[1]; FROM = int(sys.argv[2], 16) if len(sys.argv) > 2 else 0x41e8a0; S = Sim(sn, T35, order='lazy', skip=[]); m = S.m; st = {}; LOG = D + 'sim/out/spulog.bin'; ran = []
run0 = S.run
def run(j):
    if st.get('on'): ran.append(S.name(j))
    return run0(j)
S.run = run
def spelog():
    m.call(SPUOPT, 2); L = open(LOG, 'rb').read(); g = {}; p = {}; job = '?'
    for i in range(0, len(L), 16):
        k, sz, ea, pc = struct.unpack_from('<4I', L, i)
        if k == 4: job = PROG.get(ea, '%x' % ea); continue
        d = p if k in (1, 3) else g
        for a in range(ea & ~15, ea + max(sz, 1), 16): d.setdefault(a, set()).add(job)
    return g, p
HOLD = ('fx_update', 'fx_post_update', 'fx_update_remaining', 'fx_update_portalled', 'fx_add_mark', 'fx_elemsetup', 'fx_draw', 'fx_draw_sprite_geo', 'fx_draw_trail_geo', 'r_add_bsp', 'r_add_staticmodel', 'r_add_bsp_sun', 'r_add_staticmodel_sun')      # as late as possible
def wait(m):
    c = (m.regs.r[3] & 0xffffffff) or S.m.r32(G) + 0x58; t = m.regs.r[4]; idle = 0
    while S.pair(c) > t:
        L = [j for j in S.jobs if S.can(j)]; F = [j for j in L if S.name(j) not in HOLD]; own = [j for j in L if c - 0x18 == j.mod or c == j.grp]; j = (own or F or L)[0]
        if idle > len(own): j = L[idle % len(L)]
        S.jobs.remove(j); ok = S.run(j); idle = 0 if ok else idle + 1; assert idle < 400
    return 0
PROG = {}
def spu(j, prog, size, a, real=S.spu): PROG[prog] = S.name(j); return real(j, prog, size, a)
S.spu = spu
def begin(m):
    keep = m.regs.copy()
    for w in (0xe0ceb0, 0xe0d030, 0xe0d000, 0xe0d060): m.call(0x61e640, w)
    m.regs = keep; m.keep(); m.option('track', 1); m.call(SPUOPT, 1); st['on'] = 1; ran.clear(); return 'original'
def blocks(L): return {a: 1 for x, y in L for a in range(x & ~15, y, 16)}
def end(m):
    if 'done' in st or 'on' not in st: return 'original'
    st['done'] = 1; keep = m.regs.copy(); r20 = m.regs.r[20] & 0xffffffff; R2p = blocks(m.wasread()); m.option('track', 0); W = m.changed(stack=True); R2s, W1s = spelog(); print('ran in between:', dict(collections.Counter(ran))); ran.clear()
    m.keep(); m.option('track', 1); m.call(SPUOPT, 1)
    m.call(0x3e93ec, r20); m.call(0x3e8050, 0x1c24cd0, 0x30, 0x1c24d00, 0x30); m.call(0x3e8480, r20, 0x1c24cd0, 0x1c24d00)
    for j in [j for j in S.jobs if S.name(j).startswith('r_sceneents') or S.name(j) == 'r_model_skin']: S.jobs.remove(j); S.run(j)
    Rp = blocks(m.wasread()); m.option('track', 0); W2 = m.changed(stack=True); Rs, W2s = spelog(); print('moved block ran:', dict(collections.Counter(ran)))
    sp = r1 = keep.r[1] & 0xffffffff
    def show(title, X, *Y):
        """X: list of changed ranges, Y: dicts of 16 byte blocks"""
        o = {}
        for a, old, new in X:
            for i in range(len(new)):
                if old[i] != new[i]:
                    b = a + i & ~15
                    for k, y in enumerate(Y):
                        if b in y: o.setdefault(b, [set(), []])[0].update(y[b] if isinstance(y[b], set) else ['ppe']); 
                    if b in o: o[b][1].append((a + i, old[i], new[i]))
        L = sorted(o); g = []
        for b in L:
            if g and b - g[-1][1] <= 32 and o[b][0] == g[-1][2]: g[-1][1] = b
            else: g.append([b, b, o[b][0]])
        print('==', title, len(L), 'blocks of 16 bytes')
        for a, b, w in g:
            if sp - 0x4000 <= a < sp + 0x40: continue                              # stack of main below its frame
            c = o[a][1][0][0] & ~3; print('   %8x..%8x  %-60s first word %x: %08x' % (a, b + 16, ' '.join(sorted(w))[:60], c, m.r32(c)))
    show('W and R: written in between and read by the moved block', W, Rp, Rs); show('W2 and R2: written by the moved block and read in between', W2, R2p, R2s); w = {a & ~15: 1 for q, o, n in W for a in range(q, q + len(n)) if o[a - q] != n[a - q]}; show('W2 and W: written by both', W2, w)
    raise SystemExit
waith = [a for a, h in m.hooks.items() if h[1] == S.wait or getattr(h[1], '__name__', '') == 'wait']; print('wait hook', ['%x' % a for a in waith]); [m.hook(a, py=wait) for a in waith]; m.hook(FROM, py=begin); m.hook(0x3e93ec, py=lambda m: end(m) if m.regs.lr & 0xffffffff == 0x41e9b8 else 'original')
try: S.picture()
except SystemExit: pass
S.m.close()
