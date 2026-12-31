"""mkglow.py: writes part/glow.S (entries + our two pixel programs, glowp.py) and part/part_glow.json"""
import sys, struct, json; sys.argv = ['x']; sys.path[:0] = ['@BO3@/build/wf2/post', '@BO3@/src']
import pm, glowp; from fx import asm
m = pm.M('frame1', None); s = x = 0; M = (1 << 64) - 1
for v in struct.unpack('>112Q', m.rd(0xc31dc600, 56 * 16)): s = (s * 3 + v) & M; x ^= v; x = (x << 7 | x >> 57) & M
a, b = asm(glowp.SPLIT), asm(glowp.CCG); assert len(a) <= 128 and len(b) == 400; d = a.ljust(128, b'\0') + b; L = struct.unpack('>%dI' % (len(d) // 4), d)
o = ['# glow.S (post): made by mkglow.py: the two entries of glow.c and our two pixel programs (glowp.py: SPLIT at +0, CCG at +128)', '.text', '.globl glow_split, glow_apply', 'glow_split:', '    li 4,0', '    b 1f', 'glow_apply:', '    li 4,1',
     '1:  mflr 0', '    bcl 20,31,2f', '2:  mflr 3', '    mtlr 0', '    addi 3,3,glow_prog-2b', '    b .glow_c', '    .balign 16', 'glow_prog:'] + ['    .long ' + ', '.join('0x%08x' % v for v in L[i:i + 8]) for i in range(0, len(L), 8)]
P = '@BO3@/build/wf2/post/part/'; open(P + 'glow.S', 'w', newline='\n').write('\n'.join(o) + '\n')
J = {"note": "glow in two 8 bit pictures; w32 <work> 1 = as the game, 0 = new", "at": "d3a500", "work": "2c9ea40", "parts": {"glow": {"files": ["build/wf2/post/part/glow.S", "build/wf2/post/part/glow.c"], "defs": {"GLOWW": "work+0", "OA1": s >> 32, "OA0": s & 0xffffffff, "OB1": x >> 32, "OB0": x & 0xffffffff}, "zero": 128, "places": [["3d580c", "60000000", "bl glow_split"], ["3d5908", "60000000", "bl glow_apply"]]}}, "variants": {"0": [], "1": ["glow"]}}
json.dump(J, open(P + 'part_glow.json', 'w', newline='\n')); print('OLDA %x OLDB %x' % (s, x))
