"""t_ppu.py: the parts of fxl for the main processor in the interpreter (bytes and words of partlive.py): 1. live form, mcall .cld_live 32b7e000: copy right, work words right; 2. final form: the game's own function that makes the buffer (3e4e88), original against changed"""
import sys, os, json, struct; os.environ['BUILD'] = 'bo3zmt35s'; sys.argv = ['x']; sys.path[:0] = ['@BO3@/src/ppc', '@BO3@/src', '@BO3@/src/layout', '@BO3@/build/wf2/fx/pc']
import numpy as np, ppcrun, partlive as pl; from cell import L as LF; import subprocess
D = '@BO3@/build/wf2/fx/lit/pc/'; PERM = np.array([(i >> 7) * 128 + ((i >> 5) & 3) * 32 + (i & 15) * 2 + (i >> 4 & 1) for i in range(1024)]); WORK = 0x2c9e700
def part(j): pl.O = os.path.dirname(D + j) + '/'; return pl.make(json.load(open(D + j)))
def sym(j): return {l.split()[2]: int(l.split()[0], 16) for l in subprocess.run(['wsl', '-e', 'nm', '@BO3_WSL@/build/wf2/fx/lit/pc/%s/fxl.elf' % j.split('/')[0]], stdin=subprocess.DEVNULL, capture_output=True, text=True).stdout.split('\n') if len(l.split()) == 3}
raw = lambda m, a: np.frombuffer(m.read(a, 6144), '>i2').reshape(-1, 3)
B, V, _ = part('live/part.json'); s = sym('live/part.json'); m = ppcrun.Machine(ppcrun.BASE, snap='@BO3@/logs/snap/fire'); [m.write(a, b) for a, b in B]; r = m.call(s['.cld_live'], 0x32b7e000); assert r.stop == 'ret' and not r.abi; buf = 0x30000000 + (m.r32(0x19678ec) & 0x7fffffff); w = m.r32(WORK, 4)
assert (raw(m, 0x32b7e000)[PERM] == raw(m, buf + 16)[LF]).all() and w[1] == m.r32(0x19678ec) + 16 and w[2] == 0x82b7e000 and w[0] == w[3] == 0; print('live: mcall %x 32b7e000: copy right, work words' % s['.cld_live'], ['%x' % x for x in w], 'instructions', r.n); m.close()
for J in ('part/part.json', 'part/part_marks.json'):
    B, V, _ = part(J); R = []
    for new in (0, 1):
        m = ppcrun.Machine(ppcrun.BASE, snap='@BO3@/logs/snap/fire'); A = []; rs = [7]
        if new: [m.write(a, b) for a, b in B]; [m.w32(a, w) for a, w in V['1'] if a < 0xb00000]
        else: m.write(WORK, bytes(16))
        def rnd(m): rs[0] = (rs[0] * 1103515245 + 12345) & 0x7fffffff; return rs[0] >> 1
        def alloc(m): A.append([m.regs.r[i] & 0xffffffff for i in range(3, 9)]); return 0x36000080
        m.hook(0x94a814, py=rnd, log=False); m.hook(0x5895f0, py=alloc); m.hook(0x58991c, ret=0); m.hook(0x3e4b7c, ret=0x36010000); m.write(0x36000000, b'\xee' * 0x6000); r = m.call(0x3e4e88); assert r.stop == 'ret' and not r.abi, (r.stop, r.abi); R.append((m.read(0x36000080, 12304), m.read(0x36010000, 24576), m.r32(0x19678ec), raw(m, 0x36000090), raw(m, 0x36000080 + 12304), m.read(0x36000080 + 12304 + 6144, 64), m.r32(WORK, 4), A[0][0], r.n)); m.close()
    a, b = R; assert a[:3] == b[:3] and (b[4][PERM] == b[3][LF]).all() and b[5] == b'\xee' * 64 and b[7] >= 12304 + 6144 and b[6][1] == b[2] + 16 and b[6][2] == b[6][1] + 12288; print(J, ': memory asked for', a[7], '->', b[7], ', buffer and index list the same, copy right, nothing written behind it, work words', ['%x' % x for x in b[6]], 'instructions', a[8], '->', b[8])
