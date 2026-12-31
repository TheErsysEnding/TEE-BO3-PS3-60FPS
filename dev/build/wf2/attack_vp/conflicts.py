"""all part files of all agents: code areas, work memory, changed words; what touches my part (d51000, work 2c98800, place 1f34c0)"""
import json, glob, os, re, sys; sys.stdout.reconfigure(encoding='utf8', errors='replace')
me = '@BO3@/build/wf2/attack_vp/new/part_vpregen_dual5.json'; size = os.path.getsize('@BO3@/build/wf2/attack_vp/new/vpregen.bin'); MA, MB = 0xd51000, 0xd51000 + size; WA, WB = 0x2c98800, 0x2c98820
print('mine: code %x..%x (%d bytes), work %x..%x' % (MA, MB, size, WA, WB)); L = []
for f in sorted(set(glob.glob('@BO3@/build/wf2/**/*.json', recursive=True) + glob.glob('@BO3@/build/live/*.json'))):
    f = f.replace(os.sep, '/')
    if 'attack_vp' in f: continue
    try: J = json.load(open(f, encoding='utf8'))
    except Exception: continue
    if not (isinstance(J, dict) and 'parts' in J and 'at' in J): continue
    at, wk = int(J['at'], 16), int(J.get('work', '0'), 16); names = []
    for n, p in J['parts'].items():
        P = [q[0] for q in p.get('places', [])]; z = p.get('zero', 0); b = os.path.dirname(f) + '/' + n + '.bin'; sz = os.path.getsize(b) if os.path.exists(b) else 0; names.append(n)
        bad = []
        if any(int(x, 16) == 0x1f34c0 for x in P): bad.append('SAME WORD 1f34c0')
        if sz and at < MB and at + sz > MA: bad.append('CODE OVERLAPS %x..%x' % (at, at + sz))
        if not sz and MA - 0x8000 < at < MB: bad.append('code starts at %x, size not known' % at)
        if z and wk < WB and wk + z > WA: bad.append('WORK OVERLAPS %x..%x' % (wk, wk + z))
        L.append((f.split('build/')[1], n, at, sz, wk, z, len(P), bad)); at = at + sz + 63 & ~63; wk = wk + z + 127 & ~127 if z else wk
print('%d part files with %d parts' % (len({x[0] for x in L}), len(L)))
for x in L:
    if x[7]: print('  ', x[0], x[1], 'at %x size %d work %x+%d' % x[2:6], x[7])
use = {}
for x in L:
    if x[0].startswith('wf2') and x[3]: use.setdefault((x[2], x[3], x[4], x[5]), []).append(x[0] + ':' + x[1])
print('areas used by others in wf2:')
for (a, s, w, z), v in sorted(use.items()): print('  %x..%x work %x+%d  %s' % (a, a + s, w, z, ', '.join(v[:3]) + (' ..' if len(v) > 3 else '')))
