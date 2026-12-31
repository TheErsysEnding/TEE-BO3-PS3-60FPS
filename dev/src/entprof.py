"""entprof.py name thread: share of the waiting that goes to the client entities (stride 0x638 at [f373fc]) and other parts of the cg structure, by line inside the entity and by loop"""
import sys, json, collections; AA = sys.argv[1:]; sys.argv = ['x', AA[0], AA[1]]
exec(open('@BO3@/src/dataprof.py', encoding='utf8').read().split("if __name__ == '__main__':")[0])
import mmap, struct
SN = json.load(open('@BO3@/logs/snap/r20/snap.json')); mm = open('@BO3@/logs/snap/r20/mem.bin', 'rb')
def rd(a, n=4):
    for b, l, f, o in SN['regions']:
        b = int(b, 16)
        if b <= a < b + l: mm.seek(o + a - b); return mm.read(n)
cg = struct.unpack('>I', rd(0xf373f4))[0]; base = struct.unpack('>I', rd(0xf373fc))[0]; print('cg %x, Objekte ab %x' % (cg, base))
T = collections.Counter(); L = collections.Counter(); E = collections.Counter(); PL = collections.defaultdict(collections.Counter); C2 = collections.Counter(); par = collections.defaultdict(collections.Counter); PO = collections.Counter()
for q, pc, ea, k, lr, ch in S:
    if ea is None: continue
    if base <= ea < base + 2048 * 1592: n, o = divmod(ea - base, 1592); T['Objekte'] += k; L[o >> 7 << 7] += k; E[n] += k; PL[o >> 7 << 7][q] += k; par[prof.fstart(q)][o >> 7 << 7] += k
    elif cg <= ea < base: T['cg'] += k; C2[(ea - cg) >> 7 << 7] += k
    elif ea >= base + 2048 * 1592 and ea < cg + 0x500000: T['hinter Objekten'] += k; C2[(ea - cg) >> 7 << 7] += k
print({a: round(b, 2) for a, b in T.items()}); print('Objekte gesehen', len(E), [(n, round(m, 3)) for n, m in E.most_common(40)])
print('Zeile im Objekt (Versatz): ms'); 
for o, m in sorted(L.items()): print('  +%03x %.3f ms  %s' % (o, m, '  '.join('%x(%x) %.3f' % (q, prof.fstart(q), z) for q, z in PL[o].most_common(7))))
print('cg-Zeilen:', [('%x' % o, round(m, 3)) for o, m in C2.most_common(24)])
print('je Funktion:'); 
for f, c in sorted(par.items(), key=lambda x: -sum(x[1].values()))[:30]: print('  %x %.3f ms: %s' % (f, sum(c.values()), ' '.join('+%x %.3f' % (o, z) for o, z in sorted(c.items()) if z > .002)))
print('Aufrufketten:'); CH = collections.Counter(); CL = collections.defaultdict(collections.Counter)
for q, pc, ea, k, lr, ch in S:
    if ea is None or not base <= ea < base + 2048 * 1592: continue
    c = [prof.fstart(pc)]
    for x in ch:
        f = prof.fstart(x) if 0x10000 <= x < 0xdd0000 else 0
        if f and f != c[-1]: c.append(f)
    key = ' < '.join('%x' % f for f in c[:5]); CH[key] += k; CL[key][(ea - base) % 1592 >> 7 << 7] += k
for c, m in CH.most_common(45): print('  %.3f %s   %s' % (m, c, ' '.join('+%x %.3f' % x for x in CL[c].most_common(4))))
