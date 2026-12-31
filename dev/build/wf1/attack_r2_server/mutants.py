"""mutants.py [names]: deliberate mistakes in pose2.c; which of my tests finds them (race complete / race random / weakly ordered memory / long sequence / two models exchanged)?"""
import sys, os, time, io, contextlib; D = '@BO3@/build/wf1/attack_r2_server/'; os.environ['OPENBLAS_NUM_THREADS'] = '1'; sys.path[:0] = [D]; import mk, races, seq, keytest
SRC = open(D + 'pose2/pose2.c', encoding='utf8').read(); ENT = open(D + 'pose2/pose2.S', encoding='utf8').read()
MU = {
 'none': [],
 'no lwsync behind version odd': [('e->ver = v + 1; sync_();', 'e->ver = v + 1; __asm__ volatile("" ::: "memory");')],
 'no lwsync before version even': [('C_(misses); sync_(); e->ver = v + 2;', 'C_(misses); __asm__ volatile("" ::: "memory"); e->ver = v + 2;')],
 'no lwsync before the lock is free': [('e->ver = v + 2; sync_(); W->lock = 0;', 'e->ver = v + 2; __asm__ volatile("" ::: "memory"); W->lock = 0;')],
 'no isync behind the lock': [('li %0,1\\n isync\\n b 2f', 'li %0,1\\n nop\\n b 2f')],
 'no lwsync behind the first look at the version': [('u32 x = VER(e); sync_();', 'u32 x = VER(e); __asm__ volatile("" ::: "memory");')],
 'no lwsync before the second look (look)': [('d = nw == 4 ? s[3] : 0; sync_();', 'd = nw == 4 ? s[3] : 0; __asm__ volatile("" ::: "memory");')],
 'no lwsync before the second look (pb_par)': [('sync_(); if (k && !w && VER(e) == v)', '__asm__ volatile("" ::: "memory"); if (k && !w && VER(e) == v)')],
 'no second look at the version (look)': [('if (VER(e) == v) { out[0]', 'if (v | 1) { out[0]')],
 'no second look at the version (pb_par)': [('if (k && !w && VER(e) == v)', 'if (k && !w)')],
 'odd version is read': [('if (!(x & 1) && same(e, o))', 'if (same(e, o))')],
 'version is not odd while writing': [('e->ver = v + 1; sync_();', 'sync_();')],
 'version the same again behind writing': [('sync_(); e->ver = v + 2;', 'sync_(); e->ver = v;')],
 'lock without reservation': [('if (!take(&W->lock))', 'if (*(volatile u32 *)&W->lock || !(*(volatile u32 *)&W->lock = 1))')],
 'no lock': [('if (!take(&W->lock)) { C_(busy); return; }', '')],
 'lock stays taken': [('sync_(); W->lock = 0;', 'sync_();')],
 'fourth hidden word not in the key': [('if (BIG(b)) x = HID3(e) ^ o->hide[3];', '')],
 'third hidden word not in the key': [(' | (e->hide[2] ^ o->hide[2]);', ';')],
 'attach bones not in the key': [('| (*t++ ^ *at++);', ';')],
 'models switched off not in the key': [(' | (e->off ^ o->off)', '')],
 'dup not in the key': [('(e->dup ^ (b << 16 | o->dup))', '((e->dup ^ (b << 16 | o->dup)) >> 16)')],
 'weak check value of the models': [('#define CHK(c, m) (ROL(ROL((c) + (m)->name, 7) ^ (m)->bones, 11) + (m)->shapes)', '#define CHK(c, m) ((c) * 5 + ((m)->name ^ (m)->bones) + (m)->shapes)')],
 'no check value of the models': [('return !(x | (c ^ e->chk));', 'return !x;')],
 'contents not cleared for a new kind': [('for (i = 0; i < ns; i++) e->p[nw + i * (nw + 1)] = 0;', '')],
 'have not cleared for a new kind': [('e->have = e->next = e->full = 0;', 'e->next = e->full = 0;')],
 'full not cleared for a new kind': [('e->have = e->next = e->full = 0;', 'e->have = e->next = 0;')],
 'full always 1': [('f = !f;', 'f = 1;')],
 'full bit of the old set stays': [('e->full = (e->full & ~(1 << j)) | f << j;', 'e->full |= f << j;')],
 'bones behind the last word ignored (pb_par)': [('if (k && !w && VER(e) == v)', 'if (k && VER(e) == v)')],
 'words 4 and 5 ignored (pb_par)': [('u32 h = b[4] | b[5] ? 0 : hash(o), v;', 'u32 h = hash(o), v;')],
 'limit 129 bones': [('#define BB 128u', '#define BB 160u'), ('if (f) return;', '')],
 'limit 4 words from 98 bones on': [('#define BIG(bones) ((bones) > 96)', '#define BIG(bones) ((bones) > 97)'), ('if (f) return;', '')],
 'inverse kinematics not asked (look)': [('if (!h || (!asked && a68c7cc(o)))', 'if (!h)')],
 'inverse kinematics not asked (pb_both)': [('    if (a68c7cc(o)) return;\n', '')],
 'calculated with inverse kinematics': [('c.flags |= 128;', '')],
 'result of the old object under the key of the new one': [('key(&k, &c); sync_(); HIDE(mask);', 'HIDE(mask);'), ('if (k.n) store(', 'key(&k, o); if (k.n) store(')],
 'one word of the set missing': [('for (i = 0; i < nw; i++) q[i] = b[i];', 'for (i = 0; i < nw - 1; i++) q[i] = b[i];')],
 'next set runs over the end': [('e->next = j == ns - 1 ? 0 : j + 1;', 'e->next = j == 2 ? 0 : j + 1;')],
}
def build(n, subs):
    s = SRC
    for a, b in subs: assert s.count(a) == 1, (n, s.count(a), a); s = s.replace(a, b)
    os.makedirs(D + 't/mu%d/' % os.getpid() + 'pose2', exist_ok=True); os.makedirs(D + 't/mu%d/' % os.getpid() + 'parts', exist_ok=True); os.makedirs(D + 't/mu%d/' % os.getpid() + 't', exist_ok=True); open(D + 't/mu%d/' % os.getpid() + 'pose2/pose2.c', 'w', newline='\n').write(s); open(D + 't/mu%d/' % os.getpid() + 'pose2/pose2.S', 'w', newline='\n').write(ENT)
    old = mk.D; mk.D = D + 't/mu%d/' % os.getpid() + ''
    try: return mk.gen('pose2', ['-DSETS=16u'])
    finally: mk.D = old
def test(f, seqfirst=False):
    """-> list of (test, what it found), stops at the first finding"""
    def w(t): return {k[6:]: v for k, v in t.items() if k.startswith('wrong ') and v}
    def race(**k): t = races.main(f, verbose=False, **k); return w(t) if t['wrong'] else None
    T = [('race, all schedules', lambda: race(seed=4, cases=26, rounds=300)), ('race, weakly ordered', lambda: race(seed=3, cases=52, quick=True, weak=True, rounds=3000)),
         ('race, weakly ordered, three threads', lambda: race(seed=5, cases=16, quick=True, weak=True, rounds=60000, names=['three', 'samekey', 'parset', 'parevict'])), ('sequence', lambda: (lambda c, bad: {k: v for k, v in c.items() if k.startswith('wrong')} if bad else None)(*seq.run(f, 7, 3000, ik=True, stop=1, say=False)))]
    if seqfirst: T = [('keytest', lambda: (lambda c, bad: dict(bad))(*keytest.run(f, 1, 14, say=False, stop=1))), ('sequence', lambda: (lambda c, bad: {k: v for k, v in c.items() if k.startswith('wrong')} if bad else None)(*seq.run(f, 7, 1200, ik=True, stop=1, say=False)))]
    for n, g in T:
        r = g()
        if r: return n, r
    return None
if __name__ == '__main__':
    only = [x for x in sys.argv[1:] if '/' not in x]; part = [x for x in sys.argv[1:] if '/' in x]; t0 = time.time(); i_ = -1
    for n, subs in MU.items():
        if only and not any(x in n for x in only): continue
        i_ += 1
        if part and i_ % int(part[0][2:]) != int(part[0][0]): continue
        f = build(n, subs); T = time.time(); r = test(f, any(x in n for x in ('key', 'check value', 'cleared', 'full', 'ignored', 'limit', 'not asked', 'under the', 'missing', 'runs over'))); print('%-58s %s  (%.0f s)' % (n, 'FOUND by %s: %s' % r if r else 'not found', time.time() - T), flush=True)
    print('%.0f s' % (time.time() - t0))
