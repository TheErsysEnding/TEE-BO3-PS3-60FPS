"""chk.py [depth version] [light version]: own check of the command lists of the changed jobs against the original ones (out/o, run.sh); follows both lists like the chip and compares for every draw the COMPLETE state.
Allowed differences: our counters (17c8 + 1800), our conditions, and a6c = 206 instead of 204 for exactly the draws that carry one of our counters.
For every counted / asked draw: plain state in the registers of the chip (depth test, function, no offset, no alpha test, back faces turned away), one draw per counter, numbers in our range, partner in the other list.
Prints ALL RIGHT or the first mistakes; returns 1 when something is wrong (mut.py puts mistakes in and looks whether they are found)"""
import sys, struct, json, numpy as np; sys.dont_write_bytecode = True
AR = sys.argv[1:]; sys.argv = ['x', 'a', 'b', '0']; sys.path.insert(0, '@BO3@/build/wf2/sim/cond'); import cmplist as c
D = '@BO3@/build/wf2/attack_cond/out/o/'; V_ = c.V_; W0 = V_.w; bad = []
def snap(n):
    j = json.load(open('@BO3@/logs/snap/%s/snap.json' % n)); V_.D = '@BO3@/logs/snap/%s/' % n; r = j['regions'][0][2]
    V_.mm = np.memmap(V_.D + (r if isinstance(r, str) and '/' not in r else 'mem.bin'), np.uint8, 'r'); V_.REG = [(int(a, 16), l, o) for a, l, f, o in j['regions']]
def walk(ver, s, view, t, fb):
    V_.w = lambda a: fb if a == 0xe0be58 else W0(a); m = c.Mem(D + '%s_%s_%s_%d.bin' % (ver, s, view, t)); start = V_.w(fb + 0xda2d0 + 128 + 48 * t + 8); Q, _ = c.records(m, t)
    G = {}; C = {}; T = []; L = []; cond = None; cur = None; nw = 0; end = None; Ev = []
    for a, me, V in c.walk(m, start, Q):
        if isinstance(me, str): end = me; break
        if me == 0x20001: G[-1] = V[0]; continue
        if me == 0x20002: G[-2] = V[0]; continue
        ni = me >> 16; me &= 0xffff; nw += 1 + len(V)
        if me == 0x1efc:
            for i, v in enumerate(V[1:]): C[4 * V[0] + i] = v
            continue
        for i, v in enumerate(V):
            q = me + (0 if ni else 4 * i)
            if q == 0x1e98: cond = None if v >> 24 == 1 else (v >> 24, (v & 0xffffff) >> 4); Ev.append((len(L), 'cond', cond))
            elif q == 0x17c8: Ev.append((len(L), 'clear', v))
            elif q == 0x1800: Ev.append((len(L), 'rep', (v >> 24, (v & 0xffffff) >> 4)))
            elif q == 0x1824: T.append((G.get(0x181c, 0) + 2 * (v & 0xffffff), (v >> 24) + 1))
            elif q == 0x1808:
                if v: T = []; prim = v
                elif T: L.append(dict(ind=tuple(T), n=sum(x[1] for x in T), st={k: x for k, x in G.items() if k not in c.NO}, prim=prim, C=dict(C), cond=cond)); T = []
            else: G[q] = v
    return L, Ev, end, nw, m
def group(L, Ev):
    """counter of each draw: clear just in front, report just behind; everything else is an error"""
    R = {}; E = {}; op = None
    for k, w, v in Ev:
        if w == 'clear':
            if op is not None: E.setdefault('clear without report', []).append(k)
            op = k
        elif w == 'rep':
            if op is None: E.setdefault('report without clear', []).append(k)
            elif k != op + 1: E.setdefault('draws between clear and report: %d' % (k - op), []).append(k)
            else: R[k - 1] = v
            op = None
    if op is not None: E['open counter at the end'] = [op]
    return R, E
def plain(st, fn): return st.get(0xa6c, 0x204) == fn and st.get(0xa74, 1) == 1 and not st.get(0x304, 0) and not any(st.get(r, 0) for r in (0xa60, 0xa64, 0xa68)) and st.get(0x183c, 1) == 1 and st.get(0x1830, 0x405) == 0x405
def main(dv='Dm', lv='Lm', order=False):
    global bad; bad = []; say = lambda *a: bad.append(' '.join(str(x) for x in a)); out = []
    for s, view, fb in (('r20', '1b7e510', 0x1a8ac80), ('fire', '1b7ef40', 0x1997400)):
        snap(s); lo = 28672 if fb & 128 else 16384; X = {}
        for t, old, new, fn in ((29, 'Dold', dv, 0x206), (2, 'Lold', lv, 0x206)):
            a, ea, enda, wa, _ = walk(old, s, view, t, fb); b, eb, endb, wb, mb = walk(new, s, view, t, fb); ra, xa = group(a, ea); rb, xb = group(b, eb)
            if xa or xb or enda != endb: say(s, t, 'counter commands', xa, xb, enda, endb)
            if len(a) != len(b): say(s, t, 'number of draws', len(a), len(b))
            mine = {k: v for k, v in rb.items() if lo <= v[1] < lo + 4096}; oth = {k: v for k, v in rb.items() if not lo <= v[1] < lo + 4096}
            if t == 29 and not order and oth != ra: say(s, t, 'counters of the game changed', len(oth), len(ra))
            if not order:
                for k, (p, q) in enumerate(zip(a, b)):
                    if p['ind'] != q['ind'] or p['prim'] != q['prim'] or p['C'] != q['C']: say(s, t, 'draw', k, 'other geometry or constants'); break
                    d = {r: (p['st'].get(r), q['st'].get(r)) for r in set(p['st']) | set(q['st']) if p['st'].get(r) != q['st'].get(r)}
                    if k in mine: d.pop(0xa6c, None) if q['st'].get(0xa6c) == 0x206 and p['st'].get(0xa6c, 0x204) == 0x204 else None
                    if d == {0xa6c: (None, 0x204)}: d = {}       # the list says now what the step in front of it had set (GREATER)
                    if d: say(s, t, 'draw', k, 'state', {hex(r): v for r, v in d.items()}); break
            if t == 29:
                no = [v[1] for v in mine.values()]
                if len(set(no)) != len(no) or not all(lo <= x < lo + 4096 for x in no) or any(v[0] != 1 for v in mine.values()): say(s, 'numbers', min(no), max(no), len(no), len(set(no)))
                for k in mine:
                    if not plain(b[k]['st'], 0x206): say(s, 29, 'counted draw', k, 'not plain'); break
                for k in range(len(b)):
                    if k not in mine and b[k]['st'].get(0xa6c, 0x204) != a[k]['st'].get(0xa6c, 0x204) and not order: say(s, 29, 'draw', k, 'behind ours has another depth function'); break
                if any(mb.P.get(0x39d00000 + 16 * k) != struct.pack('>4I', 1, 1, 1, 1) for k in range(lo, lo + 4096)): say(s, 'range not filled with 1')
                X['c'] = {v[1]: b[k] for k, v in mine.items()}; X['big'] = sum(1 for q in b if q['n'] > 24)
            else:
                asked = {k: q['cond'] for k, q in enumerate(b) if q['cond']}
                if any(q['cond'] for q in a): say(s, 'original has conditions in list 2?')
                if eb and eb[-1][1] == 'cond' and eb[-1][2] is not None: say(s, 'condition left open at the end')
                if len({v for v in asked.values()}) != len(asked): say(s, 'a condition covers more than one draw')
                for k, v in asked.items():
                    if v[0] != 2 or not lo <= v[1] < lo + 4096: say(s, 'condition number', v); break
                    if not plain(b[k]['st'], 0x206): say(s, 2, 'asked draw', k, 'not plain'); break
                    w = X['c'].get(v[1])
                    if w and (w['ind'] != b[k]['ind'] or any(w['C'].get(i) != b[k]['C'].get(i) for i in range(4 * 376, 4 * 380))): say(s, 2, 'draw', k, 'asks the counter of another surface'); break
                    if w and any(w['st'].get(r) != b[k]['st'].get(r) for r in (0x1830, 0x1834, 0x183c, 0x1680, 0x1740) if r in w['st'] and r in b[k]['st']): say(s, 2, 'draw', k, 'other culling or vertices than its partner'); break
                if len(X['c']) < 100 or len(asked) < 100: say(s, 'hardly anything counted or asked', len(X['c']), len(asked))
                X['pair'] = sum(1 for v in asked.values() if v[1] in X['c'])
                out.append('%s: depth pass %d draws, counted %d of %d above 24 indices; light pass %d draws, asked %d (partner %d, without %d) of %d; words +%d' % (s, X.setdefault('nd', 0) or nd, len(X['c']), X['big'], len(b), len(asked), X['pair'], len(asked) - X['pair'], sum(1 for q in b if q['n'] > 24), wb - wa))
            nd = len(b); 
    return out
if __name__ == '__main__':
    o = main(*(AR[:2] if len(AR) >= 2 else ()), order='order' in AR); print('\n'.join(o)); print('ALL RIGHT' if not bad else 'NOT RIGHT:\n  ' + '\n  '.join(bad)); sys.exit(1 if bad else 0)
