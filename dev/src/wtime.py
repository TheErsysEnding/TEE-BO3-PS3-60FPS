"""What the main thread does while it waits: wtime.py log t1 t2 (its own job time against its wait time, ms per frame)"""
import sys, re
A = sys.argv; sys.argv = ['x', A[1]]
import ana
from statistics import mean
W = [w for w in ana.W if int(A[2]) <= w['t'] <= int(A[3])]; R = []
for w in W:
    v = {int(a, 16): float(b) for a, b in re.findall(r'T([0-9a-f]{8})=\s*([\d.]+)%', w['raw'])}
    q = sum(x[0] for k, x in w['P'].items() if k in ('0061e5b8', '0061e150') and x[3] == 'Warten')
    R.append((w['ms'], q, v.get(1, 0) * 10 / w['fps'], v.get(2, 0) * 10 / w['fps'], v.get(0x100, 0) * 10 / w['fps']))
print('n=%d  Bild %.2f ms | Hauptthread in jqFlush %.2f ms | davon eigene Job-Arbeit %.2f ms | PPE-Worker 2: %.2f ms | PPE-Worker 9: %.2f ms' % ((len(R),) + tuple(mean(r[i] for r in R) for i in range(5))))
