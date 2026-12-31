"""joinable.py rec: draws that follow the one before without any change of state (could be one draw with several index ranges), per step; with the limit T for reports"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf2/mem')
from frame import *
def draws(rec):
    m = Mem(rec); H = starts(m); base, slot = m.h[14], m.h[15]; st = 0; seq = []; O = []; n = 0; ia = (0, 0); has = 0; fi = None; ran = []
    for a, me, V in walk(m, H[0]):
        if isinstance(me, str): break
        k = me & 0xffff
        if k == 0x1800:
            q = ((V[0] & 0xffffff) >> 4) - base - slot * 96
            if 0 <= q < 96:
                if q % 2 == 0: st = q // 2
                seq.append((0, 0)); continue
            if O: O[-1]['rep'] = (V[0] & 0xffffff) >> 4
            continue
        if k == 0x1e98:
            cur = (V[0] & 0xffffff) >> 4 if V[0] >> 24 == 2 else None; has = cur; continue
        if k == 0x100 or k == 0x17c8 or k == 0x1714: continue
        if k == 0x181c: ia = (V[0], V[1]); continue
        if k == 0x1808 and V[0]: n = 0; ran = []; prim = V[0]; continue
        if k == 0x1808: O.append(dict(st=st, n=n, ia=ia, seq=tuple(seq), rep=has if st != 12 else None, a=a, ran=ran, prim=prim)); seq = []; has = None; continue
        if k == 0x1824: n += sum((v >> 24) + 1 for v in V); ran = ran + list(V); continue
        seq.append((k, tuple(V)))
    return O
if __name__ == '__main__':
    for rec in sys.argv[1:] or ['frame2']:
        O = draws(rec); print(rec, len(O)); by = collections.defaultdict(list)
        for i, d in enumerate(O): by[d['st']].append(d)
        for s in (8, 9, 12, 15, 16, 17, 18, 19, 31):
            L = by[s]; r = ['step %2d draws %5d' % (s, len(L))]; pl = [i for i in range(1, len(L)) if not L[i]['seq'] and L[i]['ia'][1] == L[i - 1]['ia'][1] and L[i]['prim'] == L[i - 1]['prim']]; r.append('no state change before %5d' % len(pl))
            for T in (12, 24, 64, 9999): r.append('T=%d: %d' % (T, sum(1 for i in pl if L[i]['n'] <= 3 * T and L[i - 1]['n'] <= 3 * T or s in (8, 9, 15))))
            nx = sum(1 for i in pl if L[i]['ia'][0] + 2 * (L[i]['ran'][0] & 0xffffff) == L[i - 1]['ia'][0] + 2 * (L[i - 1]['ran'][0] & 0xffffff) + 2 * L[i - 1]['n']); up = sum(1 for i in pl if L[i]['ia'][0] > L[i - 1]['ia'][0]); r.append('index data directly behind %d, higher %d' % (nx, up)); print('  '.join(r))
            c = collections.Counter(tuple('%x' % k for k, v in d['seq']) for d in L); print('      before the draw:', '; '.join('%d x %s' % (n, ' '.join(k)[:70] or '-') for k, n in c.most_common(7)))
