"""hangchip.py [base of the reports, hex]: the game hangs, how far did the graphics chip get? Reads over webMAN's memory page (slow, read only): put / get / ref of the chip and the
time stamps that the measuring tool ('gpu 1') lets the chip write before and after each of the 48 drawing steps (4 pictures in turn). The step with a beginning and no (newer) end is the one in which the chip stands."""
import sys, time, struct, os; sys.path[:0] = ['@BO3@/src', '@BO3@/build/wf2/mem']; A = sys.argv[1:]; sys.argv = ['x']
import playtest as PT
from stepts import NAME
base = int(A[0], 16) if A else 0x39d00000 + 16 * 7808
api = PT.Api(); P = [p for p, m in api.pids() if 'EBOOT' in m or 'BLES' in m]
if not P: print('kein Spielprozess'); sys.exit(1)
p = P[0]; c = struct.unpack('>4I', api.get(p, 0x40100040, 16)); print('Chip: put %08x get %08x ref %08x' % c[:3])
m = b''.join(api.get(p, base + i, 256) for i in range(0, 4 * 48 * 32, 256)); open('@BO3@/logs/hang_reports.bin', 'wb').write(m)
T = []
for s in range(4):
    for k in range(48):
        for e in range(2):
            t, v, z = struct.unpack_from('>QII', m, 32 * (48 * s + k) + 16 * e)
            if t: T.append((t, s, k, 'Ende' if e else 'Anfang', v))
T.sort(); n = T[-1][0] if T else 0
for t, s, k, e, v in T[-34:]: print('%12.3f ms  Bild %d  Schritt %2d %-6s %-16s %d' % ((t - n) / 1e6, s, k, e, NAME.get(k, ''), v))
