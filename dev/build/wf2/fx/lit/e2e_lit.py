"""e2e_lit.py fire|r20 [fxp|fxp4]: whole chain on the PC: surfaces of the changed job fx_draw -> r_draw_lit with my words and piece -> its records -> the whole shortener job (r_shaderpatch_ps3 + our shortener, attack_sprite's translation) with the programs of the part;
every finished program is compared with the program that the game's own code fills in without shortening (random inputs); SPE time"""
import sys, os, subprocess; A_0 = sys.argv[1:]; sn = A_0[0]; nm = A_0[1] if len(A_0) > 1 else 'fxp4'; H_ = '@BO3@/build/wf2/fx/lit/'; os.environ.setdefault('BUILD', 'bo3zmt35s')
if nm == 'ndz': os.environ.setdefault('NDZ', '1')
elif not os.path.exists(H_ + 'x/%s_%s.pkl' % (nm, sn)): print(subprocess.run([sys.executable, H_ + 'fxpmem.py', sn, nm], capture_output=True, text=True, stdin=subprocess.DEVNULL).stdout[-300:])
sys.argv = ['x', sn]; exec(open(H_ + 't_marks.py', encoding='utf8').read().split("AD = {}")[0]); import pickle
LD = EXTRA if nm == 'ndz' else pickle.load(open(H_ + 'x/%s_%s.pkl' % (nm, sn), 'rb')); JW = '@BO3_WSL@/build/wf2/fx/lit/x'
def wsl(c): r = subprocess.run(['wsl', '-e', 'sh', '-c', c], stdin=subprocess.DEVNULL, capture_output=True, env=dict(os.environ, MSYS_NO_PATHCONV='1')); return (r.stdout + r.stderr).decode('utf8', 'replace')
def recs(x):
    L = []; cur = {}
    for i, (a, d) in enumerate(x.puts):
        if len(d) == 16 and d[0] == 0xca:
            v = x.puts[i + 1][1]; mk = int.from_bytes(v[:16], 'big'); q = 16; cur = {} if d[7] else dict(cur)
            for k in range(128):
                if mk >> (127 - k) & 1: cur[k] = v[q:q + 16]; q += 16
            L.append((a, d[7], d[6], *struct.unpack_from('>2I', d, 8), cur, 16 + len(v)))
    assert all(p[0] + p[6] == n[0] for p, n in zip(L, L[1:])), 'records not one behind the other'; return L
def puts(f):
    b = open(f, 'rb').read(); o = 0; L = []
    while o < len(b): a, n = struct.unpack_from('>2I', b, o); L.append((a, b[o + 8:o + 8 + n])); o += 8 + n
    return L
def blob(T, f):
    with open(f, 'wb') as g:
        g.write(struct.pack('>I', len(T)))
        for i, p in enumerate(T): g.write(struct.pack('>4I', i, 8 << 24 | 0x400, len(p) // 16, 1) + p)
sc = 'cd @BO3_WSL@/build/wf2/attack_sprite/sh/run; '; RR = {}
for v_, x in (('old', XA), ('new', XB)):
    R = recs(x); RR[v_] = R; q = R[-1][0] + R[-1][6]
    with open(H_ + 'x/%s_%s.mem' % (v_, sn), 'wb') as f:
        for a, d in LD + [(a, d) for a, d in x.puts if 0x30000000 <= a < 0x39f00000]: f.write(struct.pack('>2I', a, len(d)) + d)
    for t_, pk in (('on', 'dc8404=1'), ('full', 'dc8404=0')): sc += 'MEMF=%s/%s_%s.mem POKE=%s INL="0 %x %x 0000000" /tmp/atksprite/sh/job @BO3_WSL@/logs/snap/%s/mem.bin %s/e_%s_%s_%s.out 0 | tail -1; ' % (JW, v_, sn, pk, R[0][0], q, sn, JW, v_, sn, t_)
print(wsl(sc).strip())
for v_ in ('old', 'new'):
    R = RR[v_]; X = {}
    for t_ in ('on', 'full'):
        P_ = puts(H_ + 'x/e_%s_%s_%s.out' % (v_, sn, t_)); T_ = []; i = 0
        for r in R:
            j = next(j for j in range(i, len(P_)) if P_[j][0] == r[4]); prog = next(P_[k] for k in range(j - 1, -1, -1) if P_[k][0] >= 0xc0000000); w = struct.unpack('>%dI' % (len(P_[j][1]) // 4), P_[j][1]); assert w[0] == 0x408e4 and (w[1] & ~3) == (prog[0] - 0xc0000000) & ~3; i = j + 1; T_.append(prog[1])
        X[t_] = T_
    blob(X['full'], H_ + 'x/a.blob'); blob(X['on'], H_ + 'x/b.blob'); C = collections.Counter((len(a) // 16, len(b) // 16) for a, b in zip(X['full'], X['on'])); print('==', sn, nm, v_, 'records', len(R), 'different finished programs', len(set(X['on'])), '| units full / shortened: records', sorted(C.items()))
    print(wsl('cd %s; /tmp/atksprite/sh/fpotest cmp a.blob b.blob | tail -4' % JW).strip())
