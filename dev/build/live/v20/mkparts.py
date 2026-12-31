"""mkparts.py: build parts for version 20 out of the accepted parts of processor round 2 -> part_r2.json, part_dpvs.json, part_cache.json (same folder)"""
import json, os
D = '@BO3@/build/live/v20/'; W1 = '@BO3@/build/wf1/'
def out(n, parts, note): json.dump({'note': note, 'at': 'd3ed00', 'work': '2c9b900', 'parts': parts}, open(D + n, 'w', encoding='utf8', newline='\n'), indent=1); print(n, {k: len(v['places']) for k, v in parts.items()})
J = json.load(open('@BO3@/build/live/r2b/live.json'))['parts']
J.pop('r2_wake')                                            # brings nothing (03:14: +0.12 +- 0.10)
J.update(json.load(open(W1 + 'r2_main/p2/live.json'))['parts'])     # second package: ev3, med, lists (-0.11)
J.update(json.load(open(W1 + 'attack_r2_main/part.json'))['parts'])   # checked form: one more place 58bff8
# the live parts were made for the running build, where calls lead straight into other parts: the build needs the words of version 19 (checked: the function called there starts with a jump to the same part)
import sys; sys.path.insert(0, '@BO3@/src'); from elfppc import Elf
A10, T35 = Elf('@BO3@/build/patch/zm_all10.elf'), Elf('@BO3@/build/patch/zm_t35s.elf'); tgt = lambda a, w: a + (((w & 0x3fffffc) ^ 0x2000000) - 0x2000000)
for k, v in J.items():
    for q in v['places']:
        a = int(q[0], 16); x, y = A10.u(a), T35.u(a); assert y == int(q[1], 16), (k, q)
        if x != y: assert x >> 26 == y >> 26 == 18 and tgt(tgt(a, x), T35.u(tgt(a, x))) == tgt(a, y), (k, q); print(k, q[0], 'word of version 19: %08x' % x); q[1] = '%08x' % x
out('part_r2.json', J, 'r2_main sys, spin, lob, ev3, med, lists + fig (r2_rays) + occ (r2_server)')
# the new program of the job r_dpvs_static: address and size of its registration
open(D + 'dpvs.S', 'w', newline='\n').write('.text\n.balign 128\n.globl dp_static\ndp_static: .incbin "@BO3@/build/wf1/r2_waitdraw/dpvs/near.bin"\n.balign 128\n')
n = os.path.getsize(W1 + 'r2_waitdraw/dpvs/near.bin'); assert n == 0x4600 or n % 16 == 0
out('part_dpvs.json', {'dpvs': {'files': ['build/live/v20/dpvs.S'], 'places': [['43e358', '3ce000be', 'ha:3ce0 dp_static'], ['43e370', '30e71300', 'lo:30e7 dp_static'], ['43e374', '31084430', '%08x' % (0x31080000 | n)]]}}, 'r2_waitdraw: new culling of r_dpvs_static, %d bytes' % n)
# the memory of lines in the figures program: words of the image in their old place + the extension
IMG = 0xda5280; X = W1 + 'r2_waitscene/cache2/'; W = json.load(open(X + 'words.json')); old = open(W1 + 'r2_waitscene/spe_entity_offload_spu.bin', 'rb').read()
open(D + 'cache.S', 'w', newline='\n').write('.text\n.balign 128\n.globl sc_ext\nsc_ext: .incbin "%sext.bin"\n.balign 128\n' % X)
P = []
for a in sorted(W, key=lambda x: int(x, 16)):
    o, w = W[a]; k = int(a, 16) - 0x4000; assert old[k:k + 4].hex() == o; v = int(w, 16)
    if a == '1f648': assert v & 0xff80007f == 0x41000004 and v >> 7 & 0xffff == 0xd8; w = 'spuhi:41000004 sc_ext'
    if a == '1f650': assert v & 0xff80007f == 0x60800004 and v >> 7 & 0xffff == 0x4400; w = 'spulo:60800004 sc_ext'
    if '%x' % (IMG + k) in ('dbb424', 'dbb484', 'dbb4ac'): continue      # attack_cache 03:46: the list of constant sets grows while the jobs run, these three reads stay as in the game
    P.append(['%x' % (IMG + k), o, w])
out('part_cache.json', {'cache': {'files': ['build/live/v20/cache.S'], 'places': P}}, 'r2_waitscene: memory of lines in entity_offload_spu (d3ed00 = image da5280 + local store - 4000)')
# rays: the tree of the map (attack_r2_main's form with the look at finite numbers) and the box in front of the patches (attack_fig: right)
out('part_rays.json', {'rmap': {'files': ['build/wf1/attack_r2_main/parts/map.S'], 'places': [['59a8a8', 'f821fed1', 'b t_tree']]}, 'rpbox': {'files': ['build/wf1/r2_rays/parts/pbox.S'], 'places': [['966828', 'f821ffb1', 'b t_box']]}}, 'r2_rays map + pbox')
# physics solver: 31 fast ways (32 KB, fetched by the program itself; its address stands in the two glue words c52ad0 / c52ad4) + 660 glue words + the switch word c52418
F = json.load(open(W1 + 'spe_phys/live2/live.json'))['parts']['phys']; P = []; n = 0
for q in F['places']:
    a, o, w = q[0], q[1], q[2]; v = int(w, 16)
    if a == 'c52ad0': assert v & 0xff80007f == 0x41000022 and v >> 7 & 0xffff == 0xda, w; w = 'spuhi:41000022 phys_ovl'; n += 1
    if a == 'c52ad4': assert v & 0xff80007f == 0x60800022 and v >> 7 & 0xffff == 0x8000, w; w = 'spulo:60800022 phys_ovl'; n += 1
    P.append([a, o, w])
assert n == 2 and all(q[0] != 'c52418' for q in P); P.append(['c52418', '337bad00', '3300ba80'])
import os as _o; assert _o.path.getsize(W1 + 'spe_phys/live2/phys.bin') == 32768
open(D + 'phys.S', 'w', newline='\n').write('.text\n.balign 128\n.globl phys_ovl\nphys_ovl: .incbin "%sspe_phys/live2/phys.bin"\n.balign 128\n' % W1)      # the author's file has no alignment of its own
out('part_phys.json', {'phys': {'files': ['build/live/v20/phys.S'], 'places': P}}, 'spe_phys live2: fast ways of nuge_physics')
# network status asked every 500 ms instead of every 100 ms (r2_main p3; place in the own code of version 19, which stays where it is)
S = open(W1 + 'r2_main/p3/small.S', encoding='utf8').read(); k = S.index('# ---- pdat'); S = S[:k]; assert '.globl np_due' in S and 'pdat' not in S.split('np_due:')[1]
open(D + 'np2.S', 'w', newline='\n').write(S.rstrip() + '\n .align 4\n')
out('part_np2.json', {'np2': {'files': ['build/live/v20/np2.S'], 'places': [['dc8244', '480000e1', 'bl np_due']]}}, 'r2_main np2')
