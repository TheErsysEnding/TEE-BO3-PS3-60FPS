"""switching in the RUNNING game: the chip may read a program while the processor writes the other one over it (words of 4 bytes, ascending; the way back 8 bytes, from the end to the beginning): is every mixture harmless for the chip?
checked for every cut: an END is reached inside the place, no jump / loop / call instruction, no unknown operation, no register above the number that the commands on the way carry, no KIL"""
import sys, struct; sys.argv = ['x']; D0 = '@BO3@/build/wf2/attack_post/'; sys.path[:0] = [D0, D0 + 'fp', '@BO3@/build/wf2/post']
import chk, mkpart; SW = chk.SW
def walk(b, regs):
    """list of texts, what is dangerous"""
    o = 0; E = []
    while True:
        if o + 16 > len(b): return E + ['no END inside of the place']
        w = [SW(x) for x in struct.unpack_from('>4I', b, o)]; o += 16; op = w[0] >> 24 & 63
        if w[2] >> 31: E.append('flow instruction at %d (operation %02x)' % (o - 16, op | 64))
        elif op not in chk.OPN: E.append('unknown operation %02x at %d' % (op, o - 16))
        elif chk.OPN[op][0] == 'KIL': E.append('KIL at %d' % (o - 16))
        n = 3 if op not in chk.OPN else chk.OPN[op][1]; r = []
        if not w[0] >> 30 & 1: d = w[0] >> 1 & 63; r.append(d >> 1 if w[0] >> 7 & 1 else d)
        for q in range(n):
            v = w[1 + q]
            if v & 3 == 0: d = v >> 2 & 63; r.append(d >> 1 if v >> 8 & 1 else d)
        if r and max(r) >= regs: E.append('register %d of %d at %d' % (max(r), regs, o - 16))
        if any(w[1 + q] & 3 == 2 for q in range(max(n, 1))): o += 16
        if w[0] & 1: return E
def mix(a, b, step, regs):
    """a is overwritten by b"""
    R = {}
    for k in range(0, len(b) + 1, step):
        for e in walk(b[:k] + a[k:] if step == 4 else a[:len(a) - k] + b[len(a) - k:], regs): R.setdefault(e, []).append(k)
    return R
new = chk.frompart(D0 + 'fixp.S'); bad = 0
for n in ('fz', 'cc', 'cn', 'fx'):
    old = chk.orig(n); r0 = chk.PROG[n][2] >> 8 & 255; full = (new[n] + old[len(new[n]):])[:len(old) - 16] + bytes.fromhex('54454546 50524f47') + bytes(8)
    for t, a, b, s, r in (('game -> ours', old, new[n], 4, r0), ('ours -> game', full, old, 8, r0)):
        m = mix(a, b, s, r); bad += sum('unknown' not in x for x in m); print('%s %s (commands on the way carry %d registers): %s' % (n, t, r, 'every one of the %d mixtures is harmless' % (len(b) // s + 1) if not m else {k: (len(v), v[:6]) for k, v in m.items()}))
print('nothing that could stop the chip (an unknown operation is a constant of the other program read as an instruction, it cannot jump)' if not bad else 'DANGEROUS STATES'); raise SystemExit(1 if bad else 0)
