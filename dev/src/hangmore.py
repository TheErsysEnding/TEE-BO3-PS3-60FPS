"""hangmore.py: the game hangs: labels of the chip, gcm context, header and counters of the part under test (read only, slow)"""
import sys, struct; sys.path.insert(0, '@BO3@/src'); A = sys.argv[1:]; sys.argv = ['x']
import playtest as PT
api = PT.Api(); p = [p for p, m in api.pids() if 'EBOOT' in m or 'BLES' in m][0]
def g(a, n):
    try: return api.get(p, a, n)
    except Exception as e: print('%x: %s' % (a, e)); return b''
def show(t, a, n):
    b = g(a, n); print(t); [print('  %08x: %s' % (a + i, b[i:i + 32].hex(' ', 4))) for i in range(0, len(b), 32)]; return b
c = show('Zeiger auf den Befehlspuffer', 0x2c7dd80, 16); q = struct.unpack('>I', c[:4])[0] if c else 0
if q: show('Befehlspuffer: Anfang, Ende, aktuelle Stelle', q, 32)
show('Labels f00..fff', 0x40300f00, 256)
for x in A:
    a, n = x.split(':'); show('Speicher', int(a, 16), int(n, 16))
