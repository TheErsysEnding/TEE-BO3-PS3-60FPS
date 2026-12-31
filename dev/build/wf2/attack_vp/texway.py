"""Is the way over the texture (behind the END bit) of the new figure programs seen in the recorded pictures? The simulator draws the picture with the new programs, but the way over the texture is made wrong on purpose: position far away. The pixels that change are those the way over the texture is responsible for.
texway.py recording mode   mode: ship = new programs as they are, broken = way over the texture wrong, check = the programs of checktab.py"""
import sys, struct, subprocess, os
D = '@BO3@/build/wf2/attack_vp/'; rec, mode = sys.argv[1:3]
def rd(p):
    b = open(D + p, 'rb').read(); n, = struct.unpack_from('<I', b); k = 4; R = {}
    for i in range(n): a, nw = struct.unpack_from('<2I', b, k); R[a] = list(struct.unpack_from('<%dI' % nw, b, k + 8)); k += 8 + 4 * nw
    return R
V, N = rd('v19.bin'), rd('check/out.bin' if mode == 'check' else 'ship/out.bin'); W = {a: list(N[a]) for a in N if N[a] != V[a]}; br = 0
ins = lambda i: 4 + 4 * i + (i >> 3)
for a, w in W.items():
    if w[5] >> 27 != 17 or mode != 'broken': continue
    t = (w[6] & 63) << 3 | w[7] >> 29                                      # where the way over the texture begins
    # its last instructions write the three bone lines; the constant shift of the texture address (c369, first instruction there) gets another component, so other bones are read
    i = t
    while not (w[ins(i) + 1] >> 27 == 9): i += 1                              # BRI back
    n = 0
    for j in range(t, i + 1):                                                 # every MAD / MUL / MOV of the last three vector operations writes into the wrong place
        q = ins(j)
    for j in range(i, t, -1):
        q = ins(j)
        if w[q + 1] >> 22 & 31 and n < 3: w[q] = (w[q] & ~(63 << 15)) | 63 << 15; w[q + 3] &= ~(15 << 13); n += 1
    br += 1
f = 'new_%s_%s.bin' % (mode, rec); open(D + 'ship/sim/' + f, 'wb').write(struct.pack('<I', len(W)) + b''.join(struct.pack('<2I', a, len(w)) + struct.pack('<%dI' % len(w), *w) for a, w in sorted(W.items())))
r = subprocess.run(['wsl', '-e', 'sh', '-c', 'cd @BO3_WSL@/build/wf2/attack_vp/ship/sim && ../../../vp/sim/rsxsim_vp ../../../../../logs/snap/%s/frame.cmd -vpmem %s' % (rec, f)], capture_output=True, text=True, stdin=subprocess.DEVNULL, env=dict(os.environ, MSYS_NO_PATHCONV='1'))
print(mode, rec, len(W), 'programs,', br, 'with a broken way over the texture'); print('\n'.join(l[:200] for l in r.stdout.split('\n') if 'RESULT' in l or 'pixels differ' in l), r.stderr[-400:])
