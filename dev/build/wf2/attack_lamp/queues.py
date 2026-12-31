"""queues.py: the job queues of the game (records of 48 bytes from e0c7f0 on): which one is waited for at the end of the picture (61e7cc), with names"""
import sys, os; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); sys.path[:0] = ['@BO3@/src/ppc']; sys.dont_write_bytecode = True
import ppcrun
m = ppcrun.Machine('@BO3@/build/bo3zmt35s.elf', snap='@BO3@/logs/snap/r20')
wait = [0xe10000 + d for d in (-12000, -12528, -12432, -12480, -13152, -13104, -13248, -13200, -12720, -12624, -12672, -12576, -12288, -12240, -12192, -12384, -12144, -12768, 14464, -14352, 14512)]
def s(a):
    try:
        b = m.read(a, 48); b = b[:b.index(0)]; return b.decode('ascii') if len(b) > 2 and all(32 <= c < 127 for c in b) else ''
    except Exception: return ''
A = sorted(set(wait) | set(range(0xe0cc40, 0xe0d2a0, 48)))
for a in A:
    w = m.r32(a, 12); print('%x %s %s | %s' % (a, 'WAIT' if a in wait else '    ', ' '.join('%08x' % x for x in w), ' '.join(s(x) for x in w if 0x10000 < x < 0x40000000)))
m.close()
