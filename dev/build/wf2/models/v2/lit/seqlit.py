"""seqlit.py snap(r20|fire) [chain ..]: SEVERAL jobs r_draw_lit one behind the other in ONE local store without loading the program again (the job kernel does it like this when the next job has the same program: kernel 12e0..1384).
LIT=lit/wrong/lit.bin: with another driver (program jlitw). chain = list numbers with commas. Old and new program; every list of the chain is followed and compared; between two jobs everything outside of the program image (4000..24680) and the kernel (below 3f80) can be filled with random numbers (POISON=1).
BASE=33: the job program out of the build bo3zmt33s"""
import sys, os, struct, numpy as np; sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
sys.path[:0] = ['@BO3@/build/wf2/models/v2', '@BO3@/build/wf2/models/v2/lit']; import msim, mklit, jobrun as J, litrun as L; from msim import P32
POI = int(os.environ.get('POISON', '0')); LIT = os.environ.get('LIT', L.H + 'lit/lit.bin')
def chain(m, K, which, sw=61, fd=None, dump=0x240000):
    fd = fd or m.u(0xe0be58); view = m.u(fd + 0xda2cc); pool = m.u(fd + 0xca508); used = m.u(fd + 0xda268); s = msim.Script(); img = open(L.H + 'lit/lit%s_%s.img' % (L.SUF, which), 'rb').read(); s.L(0x4000, img); s.M(mklit.EXE, img); HD = []; rng = np.random.default_rng(len(K) * 1000 + K[0])
    s.M(L.EA, J.blob(sw)[:L.FN] + open(LIT, 'rb').read())
    for i, kind in enumerate(K):
        Q = [0] * 32; Q[7] = L.RCD; Q[9:12] = [0x2552200, 0xe13740, 0xe137c0]; Q[12] = fd; Q[13] = fd + 0xda2d0 + 1872 * m.u(view + 388); Q[14] = view; Q[15] = m.u(view + 1904) + 48 * kind; Q[16] = 0 << 24 | 1 << 16 | (kind & 255) << 8 | kind & 255; Q[30] = mklit.EXE; Q[31] = os.path.getsize(mklit.IMG)
        if POI and i: a = 0x4000 + (len(img) + 127 & ~127); s.L(a, rng.integers(0, 256, 0x3fc00 - a, np.uint8).tobytes())
        s.L(0x3f80, P32(*Q)); s.L(0x3e00, P32(0, 0, 0, 0)); s.R(0, 0x3fffc); s.R(1, 0x3ffd0, 0x3ffd0 - 0x30000); s.R(3, *[0x3f80] * 4)
        z = Q[13] + 128 + 48 * kind; hd = m.u(z + 20); HD.append(hd); s.M(z, P32(hd, hd + 0x3ff0, hd + 0x80)); s.X(0x4000, None, 60)
    s.D(pool, used + dump, 'pool'); s.D(fd + 0xda260, 16, 'cnt'); s.d(0, 0x40000, 'ls')
    O, txt, rc = msim.run('jlit' + L.SUF + (which if 'LIT' not in os.environ or which == 'o' else 'w'), m.regions() + [('-', 0x03f00000, 0x1000, 0)], s, 'r_seq' + L.SUF + which, dict(SECS=200))
    n = sum(1 for o in O if o[0] == 'X')
    if rc or len(O) < len(K) + 3: raise SystemExit('job %d of the chain (list %s) does not come back: %s' % (n, K[min(n, len(K) - 1)], txt[-700:].replace('\n', ' | ')))
    return [o[2] for o in O[:len(K)]], pool, np.frombuffer(O[len(K)][2], '>u4'), struct.unpack('>4I', O[len(K) + 1][2])[2] - used, O[len(K) + 2][2], HD
if __name__ == '__main__':
    m = J.Mem(sys.argv[1]); fd = m.u(0xe0be58); fr = m.u(fd + 0xda268); bad = 0
    for c in sys.argv[2:] or ['2,2', '13,2', '2,13', '13,13', '2,9', '13,2,9,18,17,14,15,19,16', '2,13,2,13']:
        K = [int(x) for x in c.split(',')]
        try: To, b, mo, uo, lo, HD = chain(m, K, 'o')
        except SystemExit as e: print('%s chain %s: THE ORIGINAL does not run: %s' % (m.name, c, str(e)[:900])); continue
        try: Tn, b, mn, un, ln, HD = chain(m, K, 'n')
        except SystemExit as e: print('%s chain %s: STOPPED, %s' % (m.name, c, str(e)[:900])); bad = 1; continue
        d = [i for i in range(0x4000, 0x4000 + os.path.getsize(mklit.IMG), 4) if lo[i:i + 4] != ln[i:i + 4]]; hw = {int(x[0], 16) - mklit.EXE + 0x4000 for x in mklit.build()}; d = [x for x in d if x not in hw]; R = []
        if lo[:0x3f80] != ln[:0x3f80]: print('   the memory of the job kernel (0..3f80) differs'); bad = 1
        if d: print('   the program of the job is changed at the end: %d words from %x to %x' % (len(d), d[0], d[-1])); bad = 1
        for i, k in enumerate(K):
            if k in K[i + 1:]: R.append('%d: written again later' % k); continue
            o = J.follow(m, b, mo, HD[i], fr); n = J.follow(m, b, mn, HD[i], fr)
            try: T = J.compare(m, o, n, b, mn)
            except (SystemExit, AssertionError) as e: R.append('%d: DIFFERENT %s' % (k, str(e)[:200])); bad = 1; continue
            R.append('%d: %d commands, %d draws, wrong %d, same %d, indices %d -> %d' % (k, len(o), T['draws'], T['wrong'], T['same'], T['idx'], T['left'])); bad |= T['wrong'] > 0
        print('%s chain %s%s: ms old %s, new %s; memory %x -> %x; %s' % (m.name, c, ' poison' if POI else '', '+'.join('%.3f' % (x[2] / 3.192e6) for x in To), '+'.join('%.3f' % (x[2] / 3.192e6) for x in Tn), uo, un, '; '.join(R)))
    print('SEQUENCE NOT RIGHT' if bad else 'sequence right'); sys.exit(bad)
