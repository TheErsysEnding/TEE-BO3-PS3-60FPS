"""stores.py [file]: every store of the main processor's code of all parts whose address is made of constants: does it go into the program text (write protected on the console = stop), or into the work memory of another part?
Straight reading with constant registers (lis / addi / ori / addis / oris / mr); a call forgets r0, r3 .. r12."""
import json, struct, sys, collections
name = sys.argv[1] if len(sys.argv) > 1 else '@BO3@/build/patch/zm_talls'
P = json.load(open(name + '.parts.json', encoding='utf8'))['parts']; d = open(name + '.elf', 'rb').read()
ph = struct.unpack('>Q', d[32:40])[0]; n = struct.unpack('>H', d[56:58])[0]; seg = []
for i in range(n):
    t, f, o, v, p, fs, ms, al = struct.unpack('>IIQQQQQQ', d[ph + 56 * i:ph + 56 * i + 56])
    if t == 1 and ms: seg.append((v, fs, ms, o, f))
def at(a, k):
    for v, fs, ms, o, f in seg:
        if v <= a < v + fs: return d[o + a - v:o + a - v + k]
def kind(a):
    for v, fs, ms, o, f in seg:
        if v <= a < v + ms: return 'text' if f & 1 else 'data' if f & 2 else 'readonly'
    return 'outside'
if __name__ == '__main__': print(['%x..%x flags %x' % (v, v + ms, f) for v, fs, ms, o, f in seg])
own = []
for k, q in P.items():
    if q.get('work'):
        w = q['work']; own.append((k, w))
def sx(x): return x - 0x10000 if x & 0x8000 else x
ST = {36: 'stw', 37: 'stwu', 38: 'stb', 39: 'stbu', 44: 'sth', 45: 'sthu', 47: 'stmw', 52: 'stfs', 53: 'stfsu', 54: 'stfd', 55: 'stfdu'}
SX = {151: 'stwx', 215: 'stbx', 407: 'sthx', 149: 'stdx', 150: 'stwcx.', 214: 'stdcx.', 231: 'stvx', 487: 'stvxl', 663: 'stfsx', 727: 'stfdx', 647: 'stvlx', 679: 'stvrx', 1014: 'dcbz', 183: 'stwux', 199: 'stvewx', 983: 'stfiwx', 181: 'stdux', 662: 'stwbrx'}
LD = {32, 33, 34, 35, 40, 41, 42, 43, 58, 46}
def scan(a0, size):
    b = at(a0, size); r = {}; out = []
    for i in range(len(b) // 4):
        w = struct.unpack('>I', b[4 * i:4 * i + 4])[0]; a = a0 + 4 * i; op = w >> 26; D = w >> 21 & 31; A = w >> 16 & 31; B = w >> 11 & 31; im = w & 0xffff
        if op == 15: r[D] = (0 if A == 0 else r.get(A)); r[D] = None if r[D] is None else (r[D] + (sx(im) << 16)) & 0xffffffff
        elif op == 14: r[D] = sx(im) & 0xffffffff if A == 0 else None if r.get(A) is None else (r[A] + sx(im)) & 0xffffffff
        elif op == 24: r[A] = None if r.get(D) is None else r[D] | im
        elif op == 25: r[A] = None if r.get(D) is None else r[D] | im << 16
        elif op in ST or op == 62:
            dd = sx(im & 0xfffc if op == 62 else im)
            if A and r.get(A) is not None: out.append((a, ST.get(op, 'std'), (r[A] + dd) & 0xffffffff, 1))
            if op in (37, 39, 45, 53, 55) or (op == 62 and im & 3 == 1): r[A] = None if r.get(A) is None else (r[A] + dd) & 0xffffffff
        elif op == 31:
            xo = w >> 1 & 1023
            if xo in SX:
                x = 0 if A == 0 else r.get(A); y = r.get(B)
                if x is not None and y is not None: out.append((a, SX[xo], (x + y) & 0xffffffff, 1))
                elif (A and x is not None and x > 0x10000) or (y is not None and y > 0x10000): out.append((a, SX[xo], x if A and x is not None and x > 0x10000 else y, 0))
                if xo in (183, 181): r[A] = None
            elif xo == 444: r[A] = r.get(D) if D == B else None                                    # or / mr
            elif xo in (28, 60, 124, 284, 316, 412, 476, 24, 27, 536, 539, 792, 794, 824, 413, 826, 827, 922, 954, 986, 26, 58): r[A] = None
            elif xo in (0, 32, 4, 68, 598, 854, 86, 54, 278, 246, 467, 144, 982): pass
            elif xo >> 0 & 0x1ff == 266 and r.get(A) is not None and r.get(B) is not None: r[D] = (r[A] + r[B]) & 0xffffffff
            else: r[D] = None
        elif op in LD: r[D] = None
        elif op in (20, 21, 23, 26, 27, 28, 29, 30): r[A] = None
        elif op in (7, 8, 12, 13): r[D] = None
        elif op == 18 and w & 1 or op == 19 and w & 1 or op == 16 and w & 1:
            for x in [0] + list(range(3, 13)): r[x] = None
        elif op == 18 or op == 19 and (w >> 1 & 1023) in (16, 528) and D & 0x14 == 0x14: r = {}
    return out
if __name__ == '__main__':
    W = []
    for k, w in own: W.append((k, w))
    print('work memory of', len(own), 'parts:', str(own[:6])[:400]); bad = 0; tot = 0; res = collections.OrderedDict()
    for k, q in P.items():
        for a, m, t, full in scan(int(q['at'], 16), int(q['size'])):
            tot += 1; res.setdefault((k, kind(t), t >> 7 << 7), []).append((a, m, t, full))
    print(tot, 'stores with a constant address')
    for (k, kd, p), v in res.items():
        if kd != 'data' and kd != 'outside': bad += len(v); print('  !! %-24s %-8s %6x  %s' % (k, kd, p, ', '.join('%x %s %x%s' % (a, m, t, '' if f else '+?') for a, m, t, f in v[:6])))
    print(bad, 'into the program text')
