"""mkpart.py: writes vphook.S = dual5 (recommended), vphook_safe.S = safe5, vphook_full.S = full5, vphook_dual.S = the same as vphook.S (hook + the table of our own instructions as .long) for the part files part_vpregen*.json and for the patch.
(5 = the order of sched2.py with the measured waiting times of the vertex unit; the first tables without it are not used any more.)
In the running game: src/partlive.py build/wf2/vp/part/part_vpregen.json upload, then 'words 1' BEFORE the map is loaded (the programs are rewritten while it is loaded).
For the final patch: c/vpregen.c beside vpconv.c, the text of vphook.S from 'vp_table' on behind vptpl in hooks.S, and in hook_vp behind 'bl .vp_loaded' the six lines from 'ld 3' to 'bl .vp_better'."""
import sys, struct
D = '@BO3@/build/wf2/vp/'
HOOK = ''' .machine ppc64
 .text
# 1f34c0 "bl vp_hook2" (was "bl hook_vp" of version 19): a vertex program has been loaded, r4 = its record. First the old hook, then the shorter programs
 .globl vp_hook2
vp_hook2: mflr 0
 std 0,16(1)
 stdu 1,-0x80(1)
 std 4,0x70(1)
 bl adc3700
 ld 3,0x70(1)
 lis 4,vp_table@h; ori 4,4,vp_table@l
 lis 5,VPST@h; ori 5,5,VPST@l
 bl .vp_better
 addi 1,1,0x80
 ld 0,16(1)
 mtlr 0
 blr
'''
def make(fn, name):
    b = open(D + 'c/tab_%s.bin' % fn, 'rb').read(); T = struct.unpack('>%dI' % (len(b) // 4), b); s = HOOK + '# our own instructions for the new vertex programs, form %s, made by c/mktab.py\n .align 2\nvp_table:\n' % fn + ''.join(' .long %s\n' % ','.join('%#x' % x for x in T[i:i + 12]) for i in range(0, len(T), 12))
    open(D + 'part/vphook%s.S' % name, 'w', newline='\n').write(s); print(name or '(standard)', fn, len(T) * 4, 'bytes of table')
for fn, name in (('dual5', ''), ('dual5', '_dual'), ('safe5', '_safe'), ('full5', '_full')): make(fn, name)
