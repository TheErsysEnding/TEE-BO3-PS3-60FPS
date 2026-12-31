"""hangread.py addr len(hex) file : reads memory of the hanging game over webMAN's memory page (slow, read only) into logs/<file>"""
import sys; sys.path.insert(0, '@BO3@/src'); A = sys.argv[1:]; sys.argv = ['x']
import playtest as PT
api = PT.Api(); p = [p for p, m in api.pids() if 'EBOOT' in m or 'BLES' in m][0]; a = int(A[0], 16) & ~15; n = int(A[1], 16) + 15 & ~15
b = b''.join(api.get(p, a + i, min(256, n - i)) for i in range(0, n, 256)); open('@BO3@/logs/' + A[2], 'wb').write(b); print(hex(a), len(b))
