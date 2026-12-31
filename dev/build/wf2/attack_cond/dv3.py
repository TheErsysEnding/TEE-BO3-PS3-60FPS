"""dv3.py: names of the three switches (1974518 / 151c / 4520 / 4524) out of the register code and the values in the snapshots"""
import struct, sys; sys.path.insert(0, 'src/ppc'); import ppcrun
E = open('build/patch/zm_all10.elf', 'rb').read(); base = 0x10000; w = lambda a: struct.unpack_from('>I', E, a - base)[0]
def st(a):
    try: return E[a - base:E.index(b'\0', a - base)].decode('latin1')
    except Exception: return '?'
# registers by a small walk of lis / addi / ori in the function before the stores
import re
fn = 0x3fb49c
while w(fn) >> 16 != 0xf821: fn -= 4
R = {}; last = []
for a in range(fn, 0x3fb700, 4):
    x = w(a); op = x >> 26; d = x >> 21 & 31; s = x >> 16 & 31; i = x & 0xffff; si = i - ((i & 0x8000) << 1)
    if op == 15: R[d] = ((R.get(s, 0) if s else 0) + (si << 16)) & 0xffffffff
    elif op in (12, 13, 14): R[d] = ((R.get(s, 0) if s or op != 14 else 0) + si) & 0xffffffff
    elif op == 24: R[s] = R.get(d, 0) | i
    if op == 18 and x & 1: last = [(r, R.get(r)) for r in range(3, 9)]
    if op == 36 and (R.get(s, 0) + si) & 0xffffffff in range(0x1974500, 0x1974540, 4):
        t = (R.get(s, 0) + si) & 0xffffffff
        print('%x: store to %x | call regs' % (a, t), [(r, '%x' % v if v is not None else None, st(v) if v and 0x10000 < v < 0xf00000 else '') for r, v in last])
for sn in ('r20', 'fire'):
    m = ppcrun.Machine(ppcrun.BASE, snap='@BO3@/logs/snap/' + sn)
    for t in range(0x1974510, 0x1974530, 4):
        p = m.r32(t)
        if p and m.mapped(p, 32): print(sn, '%x -> %x' % (t, p), m.read(p, 24).hex(' ', 4), end=' | ')
        q = m.r32(p) if p and m.mapped(p, 4) else 0
        print(m.read(q, 40).split(b'\0')[0] if q and m.mapped(q, 40) else '')
    m.close()
