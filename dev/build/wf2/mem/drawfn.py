"""drawfn.py: every function of the four drawing jobs that writes a draw with report / condition: its start, the place where the number is kept, the branch hint"""
import re, sys
JOB = {'r_draw_depth': (0xbc8280, [0xd10, 0xfe0, 0x309c, 0x336c]), 'r_draw_lit': (0xb81e80, [0x1bd8, 0x5d7c, 0x6a6c, 0x71a4]), 'r_draw_lit_bsp': (0xba2500, [0x1378]), 'r_draw_lit_static_model': (0xbb4a80, [0x31cc, 0x446c, 0x4ba4])}
def load(f):
    I = {}
    for l in open('@BO3@/build/wf2/mem/%s.txt' % f):
        m = re.match(r'\s+([0-9a-f]+):\t([0-9a-f ]{11}) \t(.*)', l)
        if m: I[int(m[1], 16)] = (m[2].replace(' ', ''), m[3].split('#')[0].strip().replace('\t', ' '))
    return I
if __name__ == '__main__':
    for f, (base, L) in JOB.items():
        I = load(f); seen = set()
        for c in L:
            a = c
            while not I[a][1].startswith('bi $0'): a -= 4
            s = a + 4
            while I[s][1] in ('lnop', 'nop'): s += 4
            if s in seen: continue
            seen.add(s); who = ['%x' % x for x, t in I.items() if re.match(r'brsl \$0,0x%x$' % s, t[1]) or re.match(r'br 0x%x$' % s, t[1])]
            print('%s function %x (exe %x) first call %x; called from %s' % (f, s, base + s, c, ' '.join(who)))
            for x in range(s, s + 0xe0, 4): print('   %x %s %s' % (x, *I[x])) if len(sys.argv) > 1 else None
