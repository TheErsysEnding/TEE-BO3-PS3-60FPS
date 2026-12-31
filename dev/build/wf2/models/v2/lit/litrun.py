"""litrun.py build [33]            translates the job r_draw_lit as it is and with my hook + lit.bin + filt.bin
litrun.py snap(r20|fire) [kinds] [sw=n]   runs the whole job (from its start code to its last function) on the memory of the running game, old and new, and compares: every command the same, only draws differ, new list = old list without
some triangles, each left out triangle stays invisible with the tolerance (own calculation in double precision); all other memory the same. BASE=33: the job out of the build bo3zmt33s"""
import sys, os, struct, collections, numpy as np; sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
sys.path[:0] = ['@BO3@/build/wf2/models/v2', '@BO3@/build/wf2/models/v2/lit']; import msim, mkjob, mklit, jobrun as J; from msim import P32
H = '@BO3@/build/wf2/models/v2/'; SUF = os.environ.get('BASE', ''); IMG = H + 'hook/lit_bo3zmt33s.bin' if SUF else mklit.IMG; FIN = 0x1c2e0; EA = 0xd98000; FN = os.path.getsize(H + 'filt/filt.bin'); RCD = 0xe0cd60
def images():
    R = mklit.build()
    for k, d in (('o', bytearray(open(IMG, 'rb').read())), ('n', mklit.image(R, EA + FN, IMG))): d[FIN:FIN + 4] = P32(0x307fff80); open(H + 'lit/lit%s_%s.img' % (SUF, k), 'wb').write(d)
def job(m, kind, which, sw=61, fd=None, head={}, extra=None, dump=0x240000, prof=None):
    fd = fd or m.u(0xe0be58); view = m.u(fd + 0xda2cc); Q = [0] * 32; Q[7] = RCD; Q[9:12] = [0x2552200, 0xe13740, 0xe137c0]; Q[12] = fd; Q[13] = fd + 0xda2d0 + 1872 * m.u(view + 388); Q[14] = view; Q[15] = m.u(view + 1904) + 48 * kind; Q[16] = 0 << 24 | 1 << 16 | (kind & 255) << 8 | kind & 255; Q[30] = mklit.EXE; Q[31] = os.path.getsize(mklit.IMG)
    pool = m.u(fd + 0xca508); used = m.u(fd + 0xda268); s = msim.Script(); img = open(H + 'lit/lit%s_%s.img' % (SUF, which), 'rb').read(); s.L(0x4000, img); s.M(mklit.EXE, img); s.L(0x3f80, P32(*Q)); s.L(0x3e00, P32(0, 0, 0, 0)); s.M(EA, J.blob(sw, **head)[:FN] + open(H + 'lit/lit.bin', 'rb').read()); s.R(0, 0x3fffc); s.R(1, 0x3ffd0, 0x3ffd0 - 0x30000); s.R(3, *[0x3f80] * 4)
    z = Q[13] + 128 + 48 * kind; hd = m.u(z + 20); s.M(z, P32(hd, hd + 0x3ff0, hd + 0x80))
    if extra: extra(s, m, pool)
    s.X(0x4000, None, 60); s.D(pool, used + dump, 'pool'); s.D(fd + 0xda260, 16, 'cnt'); s.d(0, 0x40000, 'ls')
    O, txt, rc = msim.run('jlit' + SUF + which, m.regions() + [('-', 0x03f00000, 0x1000, 0)], s, 'r_lit' + SUF + which, dict(SECS=100, **(dict(PROF=prof) if prof else {})))
    if rc or len(O) < 4: raise SystemExit('failed: ' + txt[-3000:])
    return O[0][2], pool, np.frombuffer(O[1][2], '>u4'), struct.unpack('>4I', O[2][2])[2] - used, O[3][2], hd
if __name__ == '__main__':
    A = sys.argv[1:]
    if A[0] == 'build':
        images()
        for k in 'on': mkjob.make('jlit' + SUF + k, ['%slit/lit%s_%s.img@4000' % (H, SUF, k)] + ([H + 'filt/filt.bin@27000', H + 'lit/lit.bin@24800'] if k == 'n' else []))
        sys.exit()
    m = J.Mem(A[0]); sw = [int(x[3:]) for x in A if x.startswith('sw=')] or [61]; K = [int(x) for x in A[1:] if x.isdigit()] or [2, 13]
    for kind in K:
        fds = [m.u(0xe0be58)]; fds.append({0x1a8ac80: 0x1997400, 0x1997400: 0x1a8ac80}[fds[0]])
        for fd in fds:
            try: Xo, b, mo, uo, lo, hd = job(m, kind, 'o', fd=fd)
            except SystemExit as e: print(A[0], kind, 'fd %x' % fd, 'the original does not run:', str(e)[-600:]); continue
            for w in sw:
                Xn, b, mn, un, ln, hd = job(m, kind, 'n', fd=fd, sw=w); fr = m.u(fd + 0xda268); same = bool((mo == mn).all())
                print('%s lit %d fd %x switch %d: original %.3f ms, %d transfers, memory %x; new %.3f ms, %d transfers, memory %x; all memory the same: %s' % (A[0], kind, fd, w, Xo[2] / 3.192e6, Xo[6], uo, Xn[2] / 3.192e6, Xn[6], un, same))
                old = J.follow(m, b, mo, hd, fr); new = J.follow(m, b, mn, hd, fr)
                h = [a for a, x, v in old if x == 'jump' and v[0] == a]; assert all(a % 16 == 0 for a in h); L4 = {a >> 4 for a in h} | {(a >> 4) + 1 for a in h}; ch = {(b + 4 * int(i)) >> 4 for i in np.nonzero(mo != mn)[0]}            # places of pixel programs: a jump to itself at a multiple of 16, 32 bytes
                d = [i for i in range(0x4000, 0x4000 + os.path.getsize(mklit.IMG), 4) if lo[i:i + 4] != ln[i:i + 4]]; hw = {int(x[0], 16) - mklit.EXE + 0x4000 for x in mklit.build()} if d else set(); d = [x for x in d if x not in hw]; assert not d, 'the program of the job is changed at the end: %d words from %x to %x' % (len(d), d[0], d[-1])         # the next job on this SPE may run without loading it again
                assert lo[0x3f80:0x4000] == ln[0x3f80:0x4000], 'job block'
                print('   places for pixel programs: %d; changed 16 byte lines: %d, shared with them: %d' % (len(h), len(ch), len(L4 & ch))); assert not L4 & ch
                T = J.compare(m, old, new, b, mn); st = [J.stack(l) for l in (lo, ln)]; print('   deepest stack %x -> %x; %s' % (st[0], st[1], dict(T)))
