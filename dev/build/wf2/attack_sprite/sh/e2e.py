"""e2e.py [fire|r20] [name ...]: whole chain: records of the drawing loop -> whole shortener job, once with the shortener switched off (dc8404 = 0: the game's own code fills the numbers into the program, nothing is shortened) and once on.
For every record: program of the job with the shortener = the same calculation as the full program (fpotest, random inputs)?  Lengths, registers, bytes written."""
import sys, struct, pickle, subprocess, os; H = '@BO3@/build/wf2/attack_sprite/sh/'; A = sys.argv[1:]; sn = A[0] if A else 'fire'; NM = A[1:] or ['old', 'new']; J = '@BO3_WSL@/build/wf2/attack_sprite/sh'
def wsl(c): r = subprocess.run(['wsl', '-e', 'sh', '-c', c], stdin=subprocess.DEVNULL, capture_output=True, env=dict(os.environ, MSYS_NO_PATHCONV='1')); return (r.stdout + r.stderr).decode('utf8', 'replace')
def puts(f):
    b = open(f, 'rb').read(); o = 0; L = []
    while o < len(b): a, n = struct.unpack_from('>2I', b, o); L.append((a, b[o + 8:o + 8 + n])); o += 8 + n
    return L
sc = 'W=/tmp/atksprite/sh; cd %s/run; [ -x $W/fpotest ] || gcc -O2 -w -o $W/fpotest @BO3_WSL@/src/spe/fpotest.c @BO3_WSL@/src/spe/fpo.c -lm; ' % J
for nm in NM:
    d = pickle.load(open(H + '%s_%s.pkl' % (nm, sn), 'rb'))
    for v, pk in (('on', 'dc8404=1'), ('full', 'dc8404=0')): sc += 'MEMF=%s/%s_%s.mem POKE=%s INL="0 40010000 %x 0000000" $W/job @BO3_WSL@/logs/snap/%s/mem.bin $W/e_%s_%s_%s.out 0 | tail -1; cp $W/e_%s_%s_%s.out %s/; ' % (J, nm, sn, pk, d['end'], sn, nm, sn, v, nm, sn, v, J)
print(wsl(sc).strip()); ALL = {}
import importlib.util
def recs(nm):
    s = open(H + 'look.py', encoding='utf8').read(); s = s[:s.index("for name in ('old'")]; g = {'__name__': 'l'}; sys.argv = ['x', sn]; exec(s, g); return g['recs'](nm)
for nm in NM:
    R, d = recs(nm); X = {}
    for v in ('on', 'full'):
        P = puts(H + 'e_%s_%s_%s.out' % (nm, sn, v)); i = 0; T = []
        for r in R:
            j = next(j for j in range(i, len(P)) if P[j][0] == r[4]); prog = next(P[k] for k in range(j - 1, -1, -1) if P[k][0] >= 0xc0000000); w = struct.unpack('>%dI' % (len(P[j][1]) // 4), P[j][1]); assert w[0] == 0x408e4 and (w[1] & ~3) == (prog[0] - 0xc0000000) & ~3 and w[1] & 3 == 1, (hex(w[0]), hex(w[1]), hex(prog[0])); i = j + 1; T.append((prog[1], w))
        X[v] = T
    def blob(T, f):
        with open(H + f, 'wb') as g:
            g.write(struct.pack('>I', len(T)))
            for i, (p, w) in enumerate(T): g.write(struct.pack('>4I', i, 8 << 24 | 0x400, len(p) // 16, 1) + p)
    blob(X['full'], 'a.blob'); blob(X['on'], 'b.blob'); print('==', sn, nm, 'records', len(R), '| program units full / shortened:', ' '.join('%d/%d' % (len(a[0]) // 16, len(b[0]) // 16) for a, b in zip(X['full'], X['on'])))
    print(wsl('cd %s; /tmp/atksprite/sh/fpotest cmp a.blob b.blob | tail -6' % J).strip()); ALL[nm] = (R, d, X)
pickle.dump(ALL, open(H + 'e2e_%s.pkl' % sn, 'wb'))
