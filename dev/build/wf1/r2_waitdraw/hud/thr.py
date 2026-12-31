import sys; sys.path.insert(0,'@BO3@/build/wf1/r2_waitdraw/sim'); from sim import *
m = ppcrun.Machine(T35, snap='@BO3@/logs/snap/fire'); N = {a: n for a, n in m.names.items() if 'thread_create' in str(n) or 'get_stack' in str(n)}; print({hex(a): n for a, n in N.items()})
sys.path.insert(0, '@BO3@/src'); sys.argv = ['x']; from strref import *
for a in N: print(hex(a), ['%x(in %x)' % (c, own(c)) for c in e.calls.get(a, [])])
# workers
w = m.r32(0xded9f8); n = m.r32(0xe46700); print('workers', n, 'at %x' % w)
for i in range(n): q = m.r32(w + 0xa0 * i, 40); print(i, ' '.join('%x' % x for x in q))
m.close()
