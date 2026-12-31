"""Which kinds of game objects are active in the running game: ents.py name [dump]   (handler number = byte 506, think function from the table)"""
import sys, struct, collections, time; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace')
P = '@BO3@/logs/zm6/' + sys.argv[1] + '.ent'; A, N, S = 0x17bb2e8, 1200, 848
if len(sys.argv) > 2:
    from ps3 import ftp, get, T; from remote import send
    f = ftp(); print(send(f, 'dump %x %x' % (A, N * S), 40).strip()); time.sleep(1); d = get(f, T + 'tee_dump.bin'); f.quit(); open(P, 'wb').write(d)
d = open(P, 'rb').read(); from strref import e; T0 = 0xe07c00; C = collections.Counter(); X = {}
for i in range(len(d) // S):
    o = d[i * S:i * S + S]
    if not o[467] >> 6 & 1: continue                          # not in use
    h, ty = o[506], o[359]; think = struct.unpack('>i', o[536:540])[0]; flags = struct.unpack('>I', o[8:12])[0]
    p = e.u(T0 + 44 * h) if h < 32 else 0; fn = e.u(p) if 0xdd0000 < p < 0xe00000 else 0
    k = ('Typ %d' % ty, 'Handler %d' % h, 'Think %x' % fn, 'geplant' if think > 0 else '-', 'verlinkt' if struct.unpack('>I', o[712:716])[0] else '-'); C[k] += 1; X.setdefault(k, []).append(i)
print(sum(C.values()), 'aktiv')
for k, n in C.most_common(): print('%4d ' % n, *k, X[k][:6])
