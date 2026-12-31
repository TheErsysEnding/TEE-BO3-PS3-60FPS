"""headfind.py: head of the program shortener (mark 2b0b3) in the builds and its table 'worth it / not' in the snapshots"""
import sys, struct, os, collections, numpy as np; sys.path[:0] = ['@BO3@/build/wf2/fpload']
from snapmem import Snap
for f in ('@BO3@/build/patch/zm_all10.elf', '@BO3@/build/bo3zm19s.elf', '@BO3@/build/bo3zm20c.elf', '@BO3@/build/bo3zmt26s.elf', '@BO3@/build/patch/zm_t30.elf', '@BO3@/build/patch/zm_t31s.elf'):
    if not os.path.exists(f): print('no', f); continue
    b = np.memmap(f, np.uint8, 'r'); w = np.frombuffer(b[:len(b) & ~3], '>u4'); hdr = bytes(b[:64]); ph = struct.unpack_from('>Q', hdr, 32)[0]; n = struct.unpack_from('>H', hdr, 56)[0]; seg = [struct.unpack_from('>IIQQQQQQ', bytes(b[ph + 56 * i:ph + 56 * i + 56])) for i in range(n)]
    for i in np.nonzero(w == 0x2b0b3)[0]:
        o = 4 * int(i); va = next((s[3] + o - s[2] for s in seg if s[0] == 1 and s[2] <= o < s[2] + s[5]), None)
        print(os.path.basename(f), 'file %x' % o, 'address', '%x' % va if va else None, [hex(int(x)) for x in w[i:i + 8]])
for sn in ('fire', 'r20c'):
    S = Snap(sn)
    for a in (0xdc8400,):
        if S.ok(a, 32): print(sn, 'head at %x' % a, [hex(int(x)) for x in S.words(a, 8)])
