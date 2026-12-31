"""swlit.py: switch values, full command memory, counters and all other writes to the main memory of the complete job r_draw_lit with my program at its end (memory copies r20 and fire)"""
import os, sys, re, subprocess; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); sys.argv = ['x']; sys.path[:0] = ['@BO3@/build/wf2/models/v2/lit']
from litrun import *
r0 = msim.run
def writes(m, kind, which, fd, sw):
    """places that a run writes: (address & size of every put, lines of atomic writes), in order"""
    box = []
    def run(prog, regs, s, name='t', env={}):
        W = msim.W; H_ = H + 'spu/'; open(H_ + name + '.reg', 'w', newline='\n').write(''.join('%s %x %x %x\n' % (W(f) if f != '-' else '-', a, n, o) for f, a, n, o in regs)); open(H_ + name + '.scr', 'wb').write(s.b)
        r = subprocess.run(['wsl', '-e', 'sh', '-c', "cd %s && LOG=1 /tmp/models2_%s %s.reg %s.scr %s.out | grep 'dma 2\\|putllc'" % (W(H_), prog, name, name, name)], capture_output=True, text=True, stdin=subprocess.DEVNULL, env=dict(os.environ, MSYS_NO_PATHCONV='1')); box.append(r.stdout); return [], '', 1
    msim.run = run
    try: job(m, kind, which, sw=sw, fd=fd)
    except SystemExit: pass
    msim.run = r0; R = []
    for l in box[0].splitlines():
        q = re.match(r'\s*dma 2. ls \w+ ea (\w+) n (\w+)', l)
        if q: R.append((int(q[1], 16), int(q[2], 16)))
        else: q = re.match(r'\s*putllc (\w+)', l); R.append((int(q[1], 16) & ~127, 128))
    return R
def content(m, kind, which, fd, sw, A):
    """contents of these places at the end of a run"""
    def ex(s, m, pool): pass
    keep = msim.Script.X
    def X(s, pc, tag=None, limit=0):
        keep(s, pc, tag, limit)
        for a, n in A: s.D(a, n, 'w%x' % a)
    msim.Script.X = X; box = []
    def run(*a, **k): r = r0(*a, **k); box.append(r); O = [o for o in r[0] if not str(o[1]).startswith('w')]; return O, r[1], r[2]
    msim.run = run
    try: job(m, kind, which, sw=sw, fd=fd)
    finally: msim.run = r0; msim.Script.X = keep
    return [o[2] for o in box[0][0] if str(o[1]).startswith('w')]
for snap in ('r20', 'fire'):
    m = J.Mem(snap); fd = m.u(0xe0be58); used = m.u(fd + 0xda268); pool = m.u(fd + 0xca508)
    for kind in (2, 13):
        o = writes(m, kind, 'o', fd, 61); n = writes(m, kind, 'n', fd, 61); out = lambda R: [x for x in R if not pool <= x[0] < pool + 0x400000]; a, b = out(o), out(n); A = sorted(set(a + b)); co = content(m, kind, 'o', fd, 61, A); cn = content(m, kind, 'n', fd, 61, A); d = [(hex(A[i][0]), A[i][1], co[i][:32].hex(' ', 4), cn[i][:32].hex(' ', 4)) for i in range(len(A)) if co[i] != cn[i]]
        print('%s lit %d: writes outside of the command memory: %d before, %d after, the same places in the same order: %s; places with other contents at the end: %s' % (snap, kind, len(a), len(b), a == b, d))
    if snap == 'fire': break
    for kind in (2, 13):
        Xo, bb, mo, uo, lo, hd = job(m, kind, 'o', fd=fd); old = J.follow(m, bb, mo, hd, used)
        def go(label, sw, head={}, same=False):
            Xn, bb, mn, un, ln, h = job(m, kind, 'n', fd=fd, sw=sw, head=head); T = J.compare(m, old, J.follow(m, bb, mn, hd, used), bb, mn); eq = bool((mo == mn).all()); st = struct.unpack_from('>16I', ln, J.SYM['st'])
            print('  %-36s list %2d: memory as the game\'s: %s; draws %d, unchanged %d, empty %d, indices %d -> %d, wrong %d, memory %x -> %x, %.3f ms%s' % (label, kind, eq, T['draws'], T['same'], T['empty'], T['idx'], T['left'], T['wrong'], uo, un, Xn[2] / 3.192e6, '; memory refused %d' % st[9] if sw & (16 if kind == 13 else 32) else '')); assert T['wrong'] == 0 and (eq or not same); return T
        go('switch 0', 0, same=True); go('switch d (first part only)', 13, same=True); go('switch 10 (only list 13)', 16, same=kind == 2); go('switch 20 (only list 2)', 32, same=kind == 13); go('switch 3d', 61); go('smallest draw 37 indices', 61, {'h2': 37})
        for z in (0, 0x4000, 0x8000, 0x10000): go('command memory ends %x behind' % z, 61, {'h3': used + uo + z})
print('all right')
