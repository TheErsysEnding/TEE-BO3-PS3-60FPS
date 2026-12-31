"""second piece: our own code behind the program (dc36c8..dd0000) out of the raw segment"""
import subprocess, re, numpy as np, sys; sys.path.insert(0, '@BO3@/src')
from elfppc import Elf
E = Elf('@BO3@/build/patch/zm_t35s.elf'); O = '@BO3@/build/wf1/r2_waitdraw/t/'
for p in E.ph: print([hex(x) for x in p])
a0, a1 = 0xdc36cc, 0xdd0000
p = E.ph[0]; hi = p[3] + p[5]; a1 = min(a1, hi); print(hex(hi))
open(O + 'cave.bin', 'wb').write(E.f[E.o(a0):E.o(a0) + a1 - a0])
r = subprocess.run(['@SDK@/cell/host-win32/ppu/bin/ppu-lv2-objdump.exe', '-D', '-b', 'binary', '-m', 'powerpc:common64', '-M', 'cell', '-EB', '--adjust-vma=0x%x' % a0, '--no-show-raw-insn', O + 'cave.bin'], capture_output=True)
print(r.stderr[:500])
A = list(np.load(O + 'dz_a.npy')); S = list(np.load(O + 'dz_s.npy')); f = open(O + 'dz.txt', 'ab'); pos = f.tell()
rx = re.compile(rb'^\s*([0-9a-f]+):\s+(.*?)\s*$'); n = 0
for l in r.stdout.splitlines():
    m = rx.match(l)
    if not m: continue
    a = int(m[1], 16)
    if a <= A[-1]: continue
    t = re.sub(rb'\s*<.*?>', b'', m[2]).replace(b'\t', b' '); b = t + b'\n'; A.append(a); S.append(pos); f.write(b); pos += len(b); n += 1
f.close(); np.save(O + 'dz_a.npy', np.array(A, dtype=np.int64)); np.save(O + 'dz_s.npy', np.array(S, dtype=np.int64)); print(n, hex(A[-1]))
