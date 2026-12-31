"""Reads the queue of every job from the running game: qread.py"""
import sys, re, time; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace')
import cmds; from ps3 import *; from remote import send
Q = {0: '-', 0xe467d0: 'PPE (Haupt+Arbeiter)', 0xe46850: 'SPE vorn', 0xe46810: 'SPE', 0xe46750: 'Haupt+SPE', 0xe46790: 'alle, vorn', 0xe46890: 'alle, hinten'}
T0 = [x for x in cmds.table() if x[0] and x[3]]; f = ftp(); R = {}
for i in range(0, len(T0), 30):
    a = send(f, '; '.join('r32 %x 1; r32 %x 1' % (p[0] + 20, m + 20) for m, n, t, p in T0[i:i + 30]), 25)
    for m in re.finditer(r'([0-9a-f]{8}): ([0-9a-f]{8})', a): R[int(m[1], 16)] = int(m[2], 16)
f.quit()
for m, n, t, p in sorted(T0, key=lambda x: (R.get(x[3][0] + 20, 0), x[1])):
    q, r = R.get(p[0] + 20), R.get(m + 20); print('%-30s %s  Auftrag %-22s Modul %s' % (n, ('SPE', 'PPE', 'bd ')[t], Q.get(q, hex(q or 0)), Q.get(r, hex(r or 0))))
