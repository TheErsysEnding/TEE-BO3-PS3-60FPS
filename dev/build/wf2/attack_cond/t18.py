"""t18.py: who can write into the target of the small HUD pictures (index 18, chip memory 6e0000..900000)?
1. rest of the target table and overlaps; 2. every call that selects a target (426fc0, 426ffc): where does its number come from; 3. in the recordings: every target, clear and copy that touches the range"""
import dis, inspect                                            # first: another folder in the path has a dis.py of its own
import sys, struct, re; sys.path[:0] = ['@BO3@/build/wf2/attack_cond', '@BO3@/build/wf2/post', '@BO3@/build/wf2/sim']; sys.argv = ['x']
from t_d import *
E = open('@BO3@/build/patch/zm_all10.elf', 'rb').read(); w = lambda a: struct.unpack_from('>I', E, a - 0x10000)[0]; LO, HI = 0x6e0000, 0x900000
m, c = machine('r20'); T = 0x1b8db80; BPP = 4
for i in range(48, 80):
    x = m.r32(T + 32 * i, 8)
    if x[1] or x[3]: print('  entry %d' % i, ' '.join('%08x' % q for q in x), '%dx%d' % (x[7] >> 16, x[7] & 0xffff))
ov = []
for i in range(80):
    x = m.r32(T + 32 * i, 8); W, Hh = x[7] >> 16, x[7] & 0xffff
    if not W or W > 4096: continue
    for a, p in ((x[1], x[2]), (x[3], x[4])):
        if a and p > 0x40 and a < HI and a + p * Hh > LO and i != 18: ov.append((i, hex(a), hex(a + p * Hh)))
print('targets of the table that touch 6e0000..900000 besides 18:', ov)
def src(a, reg):
    """last instruction before a that writes reg (straight back, 30 words)"""
    for q in range(a - 4, a - 124, -4):
        x = w(q); op = x >> 26
        if op == 14 and x >> 21 & 31 == reg: return 'li %d' % ((x & 0xffff) - (x & 0x8000) * 2) if not x >> 16 & 31 else 'r%d%+d' % (x >> 16 & 31, (x & 0xffff) - (x & 0x8000) * 2)
        if op in (32, 34, 40, 42) and x >> 21 & 31 == reg: return '%s %d(r%d)' % ({32: 'lwz', 34: 'lbz', 40: 'lhz', 42: 'lha'}[op], (x & 0xffff) - (x & 0x8000) * 2, x >> 16 & 31)
        if op == 24 and x >> 16 & 31 == reg: r2 = x >> 21 & 31; return 'r%d <- %s' % (r2, src(q, r2)) if r2 != reg else src(q, reg)
        if op == 31 and (x >> 21 & 31 == reg and x >> 1 & 1023 in (87, 23, 279, 266, 40) or x >> 16 & 31 == reg and x >> 1 & 1023 in (444, 28, 26)): return 'calculated at %x' % q
        if op == 18 and x & 1 and reg < 13: return 'result of a call at %x' % q if reg == 3 else 'behind a call'
    return '?'
import collections
for fn, reg in ((0x426fc0, 4), (0x426ffc, 5)):
    L = collections.defaultdict(list)
    for a in range(0x10000, 0xd00000, 4):
        x = w(a)
        if x >> 26 == 18 and not x & 2:
            d = x & 0x3fffffc; d -= (d & 0x2000000) * 2
            if a + d == fn: L[src(a, reg)].append(a)
    print('%x:' % fn, sum(map(len, L.values())), 'calls')
    for k, v in sorted(L.items(), key=lambda q: -len(q[1])): print('    %-34s %3d  %s' % (k, len(v), ' '.join('%x' % q for q in v[:14])))
m.close()
