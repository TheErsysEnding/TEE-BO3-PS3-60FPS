"""mkpart3.py : the BIG part (both parts together) + "only while the chip has not much time left" (switch bit 40): filter = attack_models_b's last one (418b8fe0) with idle(), driver lit.c with the same question,
 and late/late.S (two more changed words, 3c60a8 and 3e5448). Run it only after proof.sh, lit/prooflit.sh and lit/auto.sh have said that everything is right
 part/live3/part.json   for the running game (partlive.py): filter at d98000, lit.bin and late.S directly behind it, 128 bytes of counters at 2c9e600, state of late.S at 2c9e680; switch = word d98004: as in live2 (3d all), +40 = only while the chip needs it: 7d
 part/final3/part.json  for the patch: may lie anywhere (128 byte border), second word 7d, no counters, 16 bytes of work memory (0 at the start)"""
import sys, os, json, struct; H = '@BO3@/build/wf2/models/v2/'; sys.path[:0] = [H + 'hook', H + 'lit']; import mkhook, mklit
AT, WORK = 0xd98000, 0x2c9e600
def main():
    b = bytearray(open(H + 'filt/filt.bin', 'rb').read()); l = open(H + 'lit/lit.bin', 'rb').read(); assert struct.unpack_from('>4I', b) == (0x0de715f1, 13, 3, 0x300000) and len(b) % 128 == 0 and len(l) % 128 == 0
    for f in ('run/proof_ok', 'run/prooflit_ok', 'run/auto_ok'): assert os.path.getmtime(H + f) > max(os.path.getmtime(H + x) for x in (('filt/filt.bin',) if f == 'run/proof_ok' else ('filt/filt.bin', 'lit/lit.bin', 'lit/stub.s', 'late/late.S', 'late/late.c') if f == 'run/auto_ok' else ('filt/filt.bin', 'lit/lit.bin', 'lit/stub.s'))), f + ' is older than the program'
    R = mkhook.build(); R['lit'] = mklit.build(); refs = {n: mkhook.J[n]['ref'] for n in ('bsp', 'sm', 'depth')}; pl = [w for n in ('bsp', 'sm', 'depth', 'lit') for w in R[n]]
    ref = ''.join('    .globl filt_ref_%s\n    .set filt_ref_%s, filt_prog + %#x\n' % (n, n, a & 0xffff) for n, a in refs.items()) + '    .globl filt_ref_lit\n    .set filt_ref_lit, lit_prog + %#x\n' % (mklit.REF & 0xffff)
    for k in ('live3', 'final3'):
        os.makedirs(H + 'part/' + k, exist_ok=True); d = bytearray(b); struct.pack_into('>I', d, 4, 0 if k == 'live3' else 0x7d)
        if k == 'live3': struct.pack_into('>I', d, 16, WORK)
        open(H + 'part/%s/filt.bin' % k, 'wb').write(d); open(H + 'part/%s/lit.bin' % k, 'wb').write(l)
        open(H + 'part/%s/filt.S' % k, 'w', newline='\n').write('# made by lit/mkpart3.py: the filter for the drawing jobs and its driver for the end of r_draw_lit (SPE code); filt_ref_*: the words with these jumps lie in the job programs and only tell them where the programs are\n    .text\n    .balign 128\n    .globl filt_prog\nfilt_prog:\n    .incbin "%spart/%s/filt.bin"\n    .globl lit_prog\nlit_prog:\n    .incbin "%spart/%s/lit.bin"\n%s' % (H, k, H, k, ref))
        open(H + 'part/%s/late.S' % k, 'w', newline='\n').write(open(H + 'late/late.S').read())
        open(H + 'part/%s/late.c' % k, 'w', newline='\n').write(open(H + 'late/late.c').read())
        note = {'live3': 'own index lists for depth pass, fixed models, walls and the rigid draws of steps 14 + 15. Loaded = still off (words 1 puts the hooks into the four drawing jobs, switch 0 = lists of the game). Switch: code %x n   n = 0 off, 1 depth pass (lists 29, 30), 4 fixed models, 8 walls, 10 step 14 (weapon), 20 step 15 (movable models), 3d all, +40 = only when the chip is late (7d), +2 = count into %x' % (AT + 4, WORK), 'final3': 'own index lists for depth pass, fixed models, walls and the rigid draws of steps 14 + 15, form for the patch; may lie anywhere; switch = second word of the part (7d = all, but only when the chip is late; 3d = all, always; 1d = without step 15, d = without steps 14 + 15, 0 = off)'}[k]
        # Flush-before-shaderpatch fix (33 SPU words in SM/BSP/LIT): prevents r_shaderpatch_ps3 from racing flush() DMA on map start
        sp_fix = [
            # r_draw_lit_static_model (bbec8c..bbecb4)
            ['bbec8c', '04002883', '1c080083'], ['bbec90', '40800084', '3fe02804'], ['bbec94', '33048c80', '33088a80'],
            ['bbec98', '04002883', '1c080083'], ['bbec9c', '337cae80', '04002804'], ['bbeca0', '1c080083', '3308df00'],
            ['bbeca4', '3fe02804', '04002883'], ['bbeca8', '33088800', '40800084'], ['bbecac', '1c080083', '33048980'],
            ['bbecb0', '04002804', '40200000'], ['bbecb4', '3308dc80', '00200000'],
            # r_draw_lit_bsp (bab114..bab13c)
            ['bab114', '04002883', '1c080083'], ['bab118', '40800084', '3fe02804'], ['bab11c', '3304ca80', '3308c880'],
            ['bab120', '04002883', '1c080083'], ['bab124', '337cae80', '04002804'], ['bab128', '1c080083', '33091d00'],
            ['bab12c', '3fe02804', '04002883'], ['bab130', '3308c600', '40800084'], ['bab134', '1c080083', '3304c780'],
            ['bab138', '04002804', '40200000'], ['bab13c', '33091a80', '00200000'],
            # r_draw_lit (b91c4c..b91c74)
            ['b91c4c', '04002883', '1c080083'], ['b91c50', '40800084', '3fe02804'], ['b91c54', '3305a680', '33163080'],
            ['b91c58', '04002883', '1c080083'], ['b91c5c', '337c9f80', '04002804'], ['b91c60', '1c080083', '33168300'],
            ['b91c64', '3fe02804', '04002883'], ['b91c68', '33162e00', '40800084'], ['b91c6c', '1c080083', '3305a380'],
            ['b91c70', '04002804', '40200000'], ['b91c74', '33168080', '00200000'],
        ]
        P = {'files': ['build/wf2/models/v2/part/%s/filt.S' % k, 'build/wf2/models/v2/part/%s/late.S' % k, 'build/wf2/models/v2/part/%s/late.c' % k], 'defs': {'CNT': 'work+0', 'LATEW': 'work+128'} if k == 'live3' else {'LATEW': 'work+0'}, 'zero': 256 if k == 'live3' else 64, 'places': pl + [['3c6160', '48016e75', 'bl late_beg'], ['3cdf9c', 'f821ff41', 'b late_end']] + sp_fix}
        json.dump({'note': note, 'at': '%x' % AT, 'work': '%x' % (WORK if k == 'live3' else WORK + 128), 'parts': {'ilists': P}, 'variants': {'0': [], '1': ['ilists']}}, open(H + 'part/%s/part.json' % k, 'w', newline='\n'), indent=1); print(k, len(pl) + 2 + len(sp_fix), 'words,', len(d) + len(l), 'bytes + late.S/late.c')
main()
