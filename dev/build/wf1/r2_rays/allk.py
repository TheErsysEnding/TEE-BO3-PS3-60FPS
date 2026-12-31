"""allk.py snap: all objects in use: how many kinds (server, client, together)"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); from tpic import *
m = rig(A[0], 'server'); K = collections.defaultdict(list); NO = 0; bad = 0; hid = 0
import re
def name(a):
    try: return m.read(m.r32(a), 48).split(b'\0')[0].decode('latin1')
    except Exception: return '?'
for i in range(2084):
    o = 0x22ce060 + 160 * i; b = m.read(o, 160); ml, sk = struct.unpack_from('>I', b, 8)[0], struct.unpack_from('>I', b, 44)[0]; n = b[154]
    if not n or n > 32 or ml < 0x10000 or not sk: continue
    try: mods = m.r32(ml, n) if n > 1 else (m.r32(ml),); at = m.read(ml + 4 * n, 2 * n)
    except Exception: bad += 1; continue
    NO += 1; h = struct.unpack_from('>6I', b, 12); fl = struct.unpack_from('>H', b, 156)[0]
    if any(h): hid += 1
    K[(n, struct.unpack_from('>H', b, 152)[0], struct.unpack_from('>H', b, 128)[0], struct.unpack_from('>I', b, 132)[0], mods, at)].append((i, fl & 1, struct.unpack_from('>H', b, 148)[0] - 1))
print('objects %d, unreadable %d, hidden bones %d, kinds %d' % (NO, bad, hid, len(K)))
Z = {k: v for k, v in K.items() if 'zombie' in name(k[4][0])}
print('zombie kinds %d: only server %d, only client %d, both %d' % (len(Z), sum(all(x[1] for x in v) for v in Z.values()), sum(not any(x[1] for x in v) for v in Z.values()), sum(any(x[1] for x in v) and not all(x[1] for x in v) for v in Z.values())))
print('zombies: server %d client %d' % (sum(x[1] for v in Z.values() for x in v), sum(not x[1] for v in Z.values() for x in v)))
for k, v in sorted(K.items(), key=lambda x: -len(x[1]))[:int(A[1]) if len(A) > 1 else 0]: print(len(v), 'n %d bones %d dup %d off %x' % k[:4], name(k[4][0]), 'server %d' % sum(x[1] for x in v), [x[2] for x in v][:12])
m.close()
