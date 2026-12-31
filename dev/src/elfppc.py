import struct, bisect
class Elf:
    def __init__(s, path):
        f = s.f = open(path, 'rb').read()
        s.phoff = struct.unpack_from('>Q', f, 32)[0]; s.phn = struct.unpack_from('>H', f, 56)[0]
        s.ph = [list(struct.unpack_from('>IIQQQQQQ', f, s.phoff + 56*i)) for i in range(s.phn)]
        t0 = s.ph[0]; s.B = t0[3]; n = t0[5] // 4
        s.W = struct.unpack_from('>%dI' % n, f, t0[2]); s.end = s.B + 4*n
        s.calls = {}
        for i, x in enumerate(s.W):
            if x >> 26 == 18 and x & 3 == 1:
                t = s._t(s.B + 4*i, x)
                if s.B <= t < s.end: s.calls.setdefault(t, []).append(s.B + 4*i)
        s.T = {}
        for p in s.ph:
            if p[0] == 0x60000002: d = struct.unpack_from('>8I', f, p[2])
        a = d[6]
        while a < d[7]:
            nf = struct.unpack_from('>H', f, s.o(a) + 6)[0]; L = s.cs(s.u(a+16))
            for k in range(nf): s.T[s.u(s.u(a+24) + 4*k)] = (L, s.u(s.u(a+20) + 4*k), s.u(a+24) + 4*k)
            a += f[s.o(a)]
        # a call target is a function start only if the code before it cannot run into it
        # (data words that look like "bl" otherwise cut real functions in half)
        st = set()
        for t in s.calls:
            k = (t - s.B)//4 - 1
            while k >= 0 and s.W[k] == 0x60000000: k -= 1
            p = s.W[k] if k >= 0 else 0
            if s.W[(t - s.B)//4] >> 16 == 0xf821 or p in (0x4e800020, 0x4e800420) or p >> 26 == 18 and not p & 1 or p >> 26 not in range(7, 64): st.add(t)
        for i, x in enumerate(s.W):
            if x >> 16 == 0xf821: st.add(s.B + 4*i)
        s.starts = sorted(st)
    @staticmethod
    def _t(a, x): return (a + (((x & 0x3fffffc) ^ 0x2000000) - 0x2000000)) & 0xffffffff
    def target(s, c):
        x = s.W[(c - s.B)//4]
        return s._t(c, x) if x >> 26 == 18 and x & 3 == 1 else None
    def o(s, a):
        for p in s.ph[:2]:
            if p[3] <= a < p[3] + p[5]: return a - p[3] + p[2]
    def u(s, a): return struct.unpack_from('>I', s.f, s.o(a))[0]
    def cs(s, a):
        o = s.o(a); return s.f[o:s.f.index(b'\0', o)].decode('latin1')
    def fend(s, a):
        i = bisect.bisect_right(s.starts, a); return s.starts[i] if i < len(s.starts) else s.end
    def callsites(s, fn):
        return [a for a in range(fn, s.fend(fn), 4) if s.target(a) is not None]
    # does code read r0/r11/r12/cr0/cr7 before writing them (would break an inserted stub)?
    def uses_scratch(s, c, t):
        for start, what in ((c + 4, 'after call'), (t, 'callee entry')):
            live = {0, 11, 12}
            for k in range(24):
                x = s.W[(start - s.B)//4 + k]
                if x == 0x60000000: continue
                op = x >> 26; rd, ra, rb = x >> 21 & 31, x >> 16 & 31, x >> 11 & 31
                rds, wr = set(), None
                if op in (14, 15): rds = {ra} - {0}; wr = rd
                elif op in (7, 8, 12, 13): rds = {ra}; wr = rd
                elif op in (10, 11): rds = {ra}
                elif op in (24, 25, 26, 27, 28, 29, 21, 30): rds = {rd}; wr = ra
                elif op == 20: rds = {rd, ra}; wr = ra
                elif op in (32, 33, 34, 35, 40, 41, 42, 43, 58): rds = {ra} - {0}; wr = rd
                elif op in (36, 37, 38, 39, 44, 45, 62): rds = {rd} | ({ra} - {0})
                elif 48 <= op <= 55: rds = {ra} - {0}
                elif op == 31:
                    xo = x >> 1 & 0x3ff
                    if xo == 339: wr = rd
                    elif xo == 467: rds = {rd}
                    elif xo in (371, 19): wr = rd
                    elif xo in (954, 986, 922, 26, 58): rds = {rd}; wr = ra
                    else: rds = {ra, rb} | ({rd} if xo in (28, 444, 124, 316, 24, 27, 536, 539, 26, 58, 922, 954, 986, 824, 151, 149, 183, 215, 407, 150, 214, 60, 412, 476, 284, 792, 794, 826, 827) else set()); wr = ra if xo in (28, 444, 124, 316, 24, 27, 536, 539, 26, 58, 922, 954, 986, 824, 60, 412, 476, 284, 792, 794, 826, 827) else rd
                elif op in (16, 18, 19, 17):
                    if op == 16 and (x >> 21 & 4) == 0 : pass
                    if op == 16 and (x >> 18 & 7) in (0, 7) and k == 0: return what + ' cr'
                    break
                bad = rds & live
                
                if bad: return '%s r%s' % (what, sorted(bad))
                live.discard(wr)
        return None
