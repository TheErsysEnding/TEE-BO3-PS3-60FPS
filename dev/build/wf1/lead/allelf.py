"""allelf.py new.elf snap [main|server|both] [old=elf]: like allpic.py, but for a finished program: whole picture of the main thread and whole server frame out of a snapshot, version 19 against the new ELF (all differences of the program are put into the memory of the snapshot)."""
import sys, os, json, time, struct; A = [x for x in sys.argv[1:] if '=' not in x]; O = dict(x.split('=', 1) for x in sys.argv[1:] if '=' in x); OO = dict(O); NEW = A[0]; OLD = O.get('old', '@BO3@/build/patch/zm_all10.elf')
src = open('@BO3@/build/wf1/lead/allpic.py', encoding='utf8').read(); sys.argv = ['x', '@BO3@/build/live/ready1.json'] + A[1:3]; head, tail = src.split('def machine1', 1); exec(head)
def segs(p):
    f = open(p, 'rb').read(); h = struct.unpack_from('>Q', f, 32)[0]; R = []
    for i in range(3):
        t, fl, o, v, q, fs, ms, al = struct.unpack_from('>IIQQQQQQ', f, h + 56 * i)
        if t == 1 and ms: R.append((v, f[o:o + fs], ms))
    return R
S0, S1 = segs(OLD), segs(NEW); B = []; MAP = []
import numpy as np
for v, b, ms in S1:
    old = next((x for x in S0 if x[0] == v), None)
    if not old: MAP.append((v & ~0xffff, (len(b) + 0xffff) & ~0xffff)); B.append((v, b)); continue
    n = max(len(b), len(old[1])); x = np.frombuffer(b + bytes(n - len(b)), 'u1'); y = np.frombuffer(old[1] + bytes(n - len(old[1])), 'u1'); D = np.nonzero(x != y)[0]
    if len(D):
        c = np.split(D, np.nonzero(np.diff(D) > 64)[0] + 1); B += [(v + int(q[0]), x[q[0]:q[-1] + 1].tobytes()) for q in c]
    if ms > old[2]: B.append((v + old[2], bytes(ms - old[2])))
print('%d pieces, %d bytes different' % (len(B), sum(len(b) for a, b in B))); V = {'1': []}; SETS = ['1']
tail = tail.replace("    if k != '0':\n", "    m.write(S0[0][0], S0[0][1])                                           # some snapshots also hold the program text of the measuring build with loaded parts: always the pure program\n    if k != '0':\n        for a, n in MAP: m.map(a, n)\n"); assert 'MAP' in tail; LO, HI, DT = 0x2c96300, 0x2ca0000, int(OO.get('dt', '20')); FULL = OO.get('full', '1') == '1'; CLEAN = OO.get('clean', '0') == '1'
PRE = []; pj = os.path.splitext(NEW)[0] + '.parts.json'
if os.path.exists(pj):
    for n, q in json.load(open(pj))['parts'].items(): PRE += [int(v, 16) for k, v in q.get('sym', {}).items() if k == '.sb_build']      # the second tree of the static models is built at the end of the map load
a0 = "    m.keep(); m.seen2 = seen; return m"; assert a0 in tail; tail = tail.replace(a0, "    if k != '0':\n        for x in PRE: m.call(x, check=False)\n" + a0)
exec('def machine1' + tail)
