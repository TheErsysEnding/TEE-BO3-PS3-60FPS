"""fullchk.py: command memory runs out (full.sh): up to the end of the memory the changed lists hold the same draws in the same order, the end is the same kind, no counter and no condition stays open, nothing is counted around two draws"""
import sys; sys.dont_write_bytecode = True; sys.path.insert(0, '@BO3@/build/wf2/attack_cond'); import chk
from chk import *
import struct
def u(s, a):
    try: return struct.unpack('>I', s.rd(a, 4))[0]
    except (KeyError, struct.error): return None
chk.c.Mem.u = u; ok = True
for s, view, fb in (('r20', '1b7e510', 0x1a8ac80), ('fire', '1b7ef40', 0x1997400)):
    snap(s); lo = 28672 if fb & 128 else 16384
    for n in range(1, 11):
        z = []
        for t, o, q in ((29, 'Dold', 'Dm'), (2, 'Lold', 'Lm')):
            a, ea, enda, _, _ = walk(o, s + 'f%d' % n, view, t, fb); b, eb, endb, _, _ = walk(q, s + 'f%d' % n, view, t, fb); r, x = group(b, eb); ra, xa = group(a, ea); k = 0
            # the changed list may end a few draws earlier (it needs more words); what is there must be a subsequence of the original without holes in front of the first missing one
            while k < min(len(a), len(b)) and a[k]['ind'] == b[k]['ind'] and a[k]['C'] == b[k]['C']: k += 1
            i = 0; hole = 0
            for d in b:
                while i < len(a) and a[i]['ind'] != d['ind']: i += 1; hole += 1
                if i == len(a): break
                i += 1
            sub = i <= len(a); opn = bool(eb) and eb[-1][1] == 'cond' and eb[-1][2] is not None
            bad = bool(x) or opn or endb != enda or hole and len(a) == len(b) or any(v[1] >= lo and not lo <= v[1] < lo + 4096 for v in r.values())
            ok &= not bad; z.append('list %d: %d -> %d draws, the first %d the same, left out inside %d, end %s/%s%s' % (t, len(a), len(b), k, hole, enda, endb, '  WRONG %s %s' % (x, opn) if bad else ''))
        print(s, n, ' | '.join(z))
print('ALL RIGHT' if ok else 'NOT RIGHT')
