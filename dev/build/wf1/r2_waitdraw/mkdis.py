"""disassembles zm_t35s.elf once into t/dz.txt ("addr text" per line) + t/dz.idx (numpy)"""
import subprocess, re, numpy as np, sys
E = '@BO3@/build/patch/zm_t35s.elf'; O = '@BO3@/build/wf1/r2_waitdraw/t/'
p = subprocess.Popen(['@SDK@/cell/host-win32/ppu/bin/ppu-lv2-objdump.exe', '-d', '--no-show-raw-insn', E], stdout=subprocess.PIPE)
ad = []; st = []; pos = 0; f = open(O + 'dz.txt', 'wb', 1 << 20)
rx = re.compile(rb'^\s*([0-9a-f]+):\s+(.*?)\s*$')
for l in p.stdout:
    m = rx.match(l)
    if not m: continue
    a = int(m[1], 16)
    t = re.sub(rb'\s*<.*?>', b'', m[2]).replace(b'\t', b' ')
    t = re.sub(rb' +', b' ', t)
    b = t + b'\n'; ad.append(a); st.append(pos); f.write(b); pos += len(b)
f.close(); np.save(O + 'dz_a.npy', np.array(ad, dtype=np.int64)); np.save(O + 'dz_s.npy', np.array(st, dtype=np.int64)); print(len(ad), pos, hex(ad[0]), hex(ad[-1]))
