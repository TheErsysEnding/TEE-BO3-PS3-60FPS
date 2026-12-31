"""Script variables of the running game: gscvar.py dump name        (dumps the server's table over the plugin)
gscvar.py find name word ...   (shows variables with these names in a saved dump)"""
import sys, struct, time; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace')
from scrhash import h
N, SZ, D = 95000, 28, '@BO3@/logs/zm6/'
class Vars:
    def __init__(s, name): b = open(D + name + '.var', 'rb').read(); s.base = struct.unpack('>I', b[:4])[0]; s.b = b[4:]
    def get(s, i):
        o = s.b[i * SZ:i * SZ + SZ]; val, fl, a, val2, nm = struct.unpack('>5I', o[:20]); sib, prev, par, nxt = struct.unpack('>4H', o[20:28])
        return dict(id=i, addr=s.base + i * SZ, val=val, type=fl >> 19 & 31, flags=fl, name=nm, w8=a, w12=val2, parent=par | (fl >> 1 & 0x10000), h20=sib, h22=prev, nxt=nxt)
    def named(s, n):
        k = struct.pack('>I', h(n) if isinstance(n, str) else n); r = []; i = s.b.find(k)
        while i >= 0:
            if i % SZ == 16: v = s.get(i // SZ); v['type'] != 27 and r.append(v)
            i = s.b.find(k, i + 1)
        return r
def dump(name):
    from ps3 import ftp, get, T; from remote import send
    f = ftp(); a = send(f, 'r32 1103980 1; r32 1103900 1', 20); base = int(a.split('01103980: ')[1][:8], 16); print('Tabelle', hex(base)); time.sleep(1)
    print(send(f, 'dump %x %x' % (base, N * SZ), 40).strip()); time.sleep(1); d = get(f, T + 'tee_dump.bin'); f.quit(); print(len(d or b''), 'Byte')
    open(D + name + '.var', 'wb').write(struct.pack('>I', base) + d)
if __name__ == '__main__':
    if sys.argv[1] == 'dump': dump(sys.argv[2])
    else:
        V = Vars(sys.argv[2])
        for n in sys.argv[3:]:
            for v in V.named(n)[:8]: print('%-22s id %5d @%08x type %2d val %08x (%d) parent %d flags %08x' % (n, v['id'], v['addr'], v['type'], v['val'], v['val'] - (v['val'] >> 31 << 32), v['parent'], v['flags']))
