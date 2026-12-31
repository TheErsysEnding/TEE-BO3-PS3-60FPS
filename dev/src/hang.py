"""hang.py [kB]: the game does not answer any more. Reads over webMAN's memory page (one request after the other, read only) which measured calls
are open, where level time and time stamps stand (twice), and which functions lie on the stacks of the main, server and drawing thread."""
import sys, time, struct, json, os; sys.path.insert(0, '@BO3@/src'); A = sys.argv[1:]; sys.argv = ['x']; os.environ.setdefault('BUILD', 'bo3zm18m')
import playtest as PT, prof
J = json.load(open('@BO3@/build/%s.json' % os.environ['BUILD'])); REC = J['recs']; NS = J['sites']; KB = float(A[0]) if A else 3
from elfppc import Elf; _p = '@BO3@/build/%s.elf' % os.environ['BUILD']; EB = Elf(_p) if os.path.exists(_p) else prof.E       # the program that runs, with our own code
NAME = {0x5b5dec: 'Com_Frame', 0x5e8168: 'G_RunFrame', 0x5e81c0: 'SendClientMessages', 0x5b598c: 'UpdateScreen', 0x1e3d98: 'Szene', 0x1e4d48: 'Bildende', 0x3c73b0: 'Swap', 0x3c7730: 'ExecuteFrame'}
def call(a):
    """is a an address behind a call instruction?"""
    if not (prof.B0 + 4 <= a < 0xdce560) or a & 3: return False
    try: w = EB.u(a - 4)
    except TypeError: return False
    return w & 0xfc000003 == 0x48000001 or w & 0xfc00fffe == 0x4c000420 and w & 1 or w & 0xfc0007ff in (0x4c000421, 0x4c000021)
def main():
    api = PT.Api(); P = [p for p, m in api.pids() if 'EBOOT' in m or 'BLES' in m]
    if not P: print('kein Spielprozess'); return
    p = P[0]; g = lambda a, n: api.get(p, a, n); recs = b''.join(g(REC + i, 256) for i in range(0, 64 * NS, 256)); top = {}
    for i in range(NS):
        own, lr, r1, _, _, cnt = struct.unpack_from('>6I', recs, 64 * i); acc, mx, st = struct.unpack_from('>3Q', recs, 64 * i + 24)
        print('%-19s %-7s Aufrufe %7d  im Mittel %6.2f ms, laengster %7.1f ms, Beginn %.3f s, Thread %08x r1 %08x' % (NAME.get(lr - 4, '%x' % (lr - 4)), 'OFFEN' if own else 'zu', cnt, acc / max(cnt, 1) / 79800, mx / 79800, st / 79.8e6, own, r1))
        if own and (own not in top or r1 < top[own][0]): top[own] = (r1, NAME.get(lr - 4, '%x' % (lr - 4)))
    for k in range(2): print('Levelzeit %d ms, Abfrage-Stempel %s' % (struct.unpack('>I', g(0x1744a00 + 2412, 16)[:4])[0], g(0x2c96040, 32)[:4].hex()))
    h = g(0xe12f00, 256); print('Waechter des Spiels (hang detect): letztes Lebenszeichen %d ms, %s; nach 30 s ohne Lebenszeichen laesst er das Spiel absichtlich abstuerzen (alle Threads stehen dann)' % (struct.unpack_from('>I', h, 0x98)[0], 'an' if h[0x9c] else 'aus'))
    for own, (r1, n) in top.items():
        lo = (r1 - int(KB * 1024)) & ~255; m = b''
        for a in range(lo, r1 + 256, 256): m += g(a, 256)
        q = lambda a: struct.unpack_from('>Q', m, a - lo)[0]; nx = {}
        for a in range(lo, r1, 16):
            v = q(a)
            if a < v <= r1 and not v & 15 and v + 24 <= lo + len(m) and not q(v + 16) >> 32 and call(prof.back(q(v + 16))): nx[a] = v
        ok = {r1}
        for a in sorted(nx, reverse=True):
            if nx[a] in ok: ok.add(a)
        inner = [a for a in sorted(ok) if a not in nx.values()][:6]; print('Thread %08x in %s, Stapel ab %08x:' % (own, n, r1))
        for a in inner:
            c = []; b = a
            while b != r1: b = nx[b]; c.append('%x' % prof.fstart(prof.back(q(b + 16)) - 4))
            print('   %4x tief: %s' % (r1 - a, ' < '.join(c)))
if __name__ == '__main__': main()
