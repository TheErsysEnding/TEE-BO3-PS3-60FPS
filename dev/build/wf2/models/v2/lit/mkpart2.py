"""mkpart2.py : both forms of the BIG part = first part (part/mkpart.py: depth pass, fixed models, walls) + rigid draws of r_draw_lit (steps 14 and 15). Run it only after proof.sh and lit/prooflit.sh have said ALL RIGHT
 part/live2/part.json   for the running game (partlive.py): filter at d98000 and lit.bin directly behind it (128 bytes of counters at 2c9e600), switch = word d98004: 0 off, 1 depth pass + weapon's depth list, 4 fixed models, 8 walls, 10 (hex) step 14 (weapon), 20 step 15 (movable models), 3d all, +2 = count
 part/final2/part.json  for the patch (addparts.py): the same words, may lie anywhere (128 byte border), everything on, no counters, no work memory"""
import sys, os, json, struct; H = '@BO3@/build/wf2/models/v2/'; sys.path[:0] = [H + 'hook', H + 'lit']; import mkhook, mklit
AT, WORK = 0xd98000, 0x2c9e600
def main():
    b = bytearray(open(H + 'filt/filt.bin', 'rb').read()); l = open(H + 'lit/lit.bin', 'rb').read(); assert struct.unpack_from('>4I', b) == (0x0de715f1, 13, 3, 0x300000) and len(b) % 128 == 0 and len(l) % 128 == 0
    for f in ('run/proof_ok', 'run/prooflit_ok'): assert os.path.getmtime(H + f) > max(os.path.getmtime(H + x) for x in (('filt/filt.bin',) if f == 'run/proof_ok' else ('filt/filt.bin', 'lit/lit.bin', 'lit/stub.s'))), f + ' is older than the program'
    R = mkhook.build(); R['lit'] = mklit.build(); refs = {n: mkhook.J[n]['ref'] for n in ('bsp', 'sm', 'depth')}; pl = [w for n in ('bsp', 'sm', 'depth', 'lit') for w in R[n]]
    ref = ''.join('    .globl filt_ref_%s\n    .set filt_ref_%s, filt_prog + %#x\n' % (n, n, a & 0xffff) for n, a in refs.items()) + '    .globl filt_ref_lit\n    .set filt_ref_lit, lit_prog + %#x\n' % (mklit.REF & 0xffff)
    for k in ('live2', 'final2'):
        os.makedirs(H + 'part/' + k, exist_ok=True); d = bytearray(b); struct.pack_into('>I', d, 4, 0 if k == 'live2' else 0x3d)
        if k == 'live2': struct.pack_into('>I', d, 16, WORK)
        open(H + 'part/%s/filt.bin' % k, 'wb').write(d); open(H + 'part/%s/lit.bin' % k, 'wb').write(l)
        open(H + 'part/%s/filt.S' % k, 'w', newline='\n').write('# made by lit/mkpart2.py: the filter for the drawing jobs and its driver for the end of r_draw_lit (SPE code); filt_ref_*: the words with these jumps lie in the job programs and only tell them where the programs are\n    .text\n    .balign 128\n    .globl filt_prog\nfilt_prog:\n    .incbin "%spart/%s/filt.bin"\n    .globl lit_prog\nlit_prog:\n    .incbin "%spart/%s/lit.bin"\n%s' % (H, k, H, k, ref))
        note = {'live2': 'own index lists for depth pass, fixed models, walls and the rigid draws of steps 14 + 15. Loaded = still off (words 1 puts the hooks into the four drawing jobs, switch 0 = lists of the game). Switch: code %x n   n = 0 off, 1 depth pass (lists 29, 30), 4 fixed models, 8 walls, 10 step 14 (weapon), 20 step 15 (movable models), 3d all, +2 = count into %x' % (AT + 4, WORK), 'final2': 'own index lists for depth pass, fixed models, walls and the rigid draws of steps 14 + 15, form for the patch; may lie anywhere; switch = second word of the part (3d = all, 1d = without step 15, d = without steps 14 + 15, 0 = off)'}[k]
        P = {'files': ['build/wf2/models/v2/part/%s/filt.S' % k], 'defs': {'CNT': 'work+0'} if k == 'live2' else {}, 'places': pl}
        if k == 'live2': P['zero'] = 128
        json.dump({'note': note, 'at': '%x' % AT, 'work': '%x' % WORK, 'parts': {'ilists': P}, 'variants': {'0': [], '1': ['ilists']}}, open(H + 'part/%s/part.json' % k, 'w', newline='\n'), indent=1); print(k, len(pl), 'words,', len(d) + len(l), 'bytes')
main()
