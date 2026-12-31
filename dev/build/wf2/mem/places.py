"""places.py: finds in the four draw programs of the SPE the instructions that build the filter word and the sampler tables; checks them against zm_all10.elf"""
import struct
P = {'r_draw_lit': 0xb81e80, 'r_draw_lit_bsp': 0xba2500, 'r_draw_lit_static_model': 0xbb4a80, 'r_draw_depth': 0xbc8280}
E = open('@BO3@/build/patch/zm_all10.elf', 'rb').read(0xe00000)
ew = lambda a: struct.unpack_from('>I', E, a - 0x10000)[0]
def rtxt(n):
    L = {}
    for l in open('@BO3@/build/wf2/mem/%s.txt' % n):
        p = l.rstrip('\n').split('\t')
        if len(p) >= 3 and p[0].strip().endswith(':'):
            try: L[int(p[0].strip()[:-1], 16)] = (int(p[1].replace(' ', ''), 16), ' '.join(p[2:]))
            except ValueError: pass
    return L
if __name__ == '__main__':
    for n, base in P.items():
        T = rtxt(n); b = open('@BO3@/build/wf2/mem/%s.bin' % n, 'rb').read(); print('==', n, hex(base), 'same as executable:', b == E[base - 0x10000:base - 0x10000 + len(b)])
        for a, (h, t) in sorted(T.items()):
            if t.startswith('iohl') and (',8192' in t or ',16384' in t): print('  filter low half at image %05x  exe %07x  %08x %s' % (a, base + a, ew(base + a), t))
        # everything between the use of the table and the filter word
        f = [a for a, (h, t) in T.items() if t.startswith('iohl') and ',8192' in t][0]
        for a in range(f - 0x130, f + 0x48, 4): print('   %05x %07x %08x  %s' % (a, base + a, T[a][0], T[a][1]))
