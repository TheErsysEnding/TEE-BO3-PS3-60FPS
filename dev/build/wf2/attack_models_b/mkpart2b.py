"""mkpart2b.py: the COMPLETE part (first part: depth pass, fixed models, walls; second part: rigid draws of r_draw_lit) with the newest common filter filt/filt.bin and the author's driver models/lit/lit.c, linked against it (lit2/mk.py -> lit2/run/lit.lit).
The 153 words are the author's (models/part/final2/part.json, unchanged); both programs have the same sizes as his, so every word fits.
 part2/live/part.json   running game (partlive.py): filter at d98000, driver behind it, counters at 2c9e600, switch = word d98004: 0 off, 1 depth pass + weapon's depth, 4 fixed models, 8 walls, 10 weapon (step 14), 20 movable models (step 15), 3d all, +2 count
 part2/final/part.json  patch (addparts.py): may lie anywhere (multiple of 128), all on, no counters, no work memory"""
import json, struct, os
A = '@BO3@/build/wf2/attack_models_b/'; M = '@BO3@/build/wf2/models/part/'; AT, WORK = 0xd98000, 0x2c9e600
b = bytearray(open(A + 'filt/filt.bin', 'rb').read()); l = open(A + 'lit2/run/lit.lit', 'rb').read(); assert struct.unpack_from('>8I', b) == (0x0de715f1, 13, 3, 0x300000, 0, 0, 0, 0) and os.path.getmtime(A + 'lit2/run/lit.lit') > os.path.getmtime(A + 'filt/filt.bin')
assert open(A + 'lit2/lit.c').read() == open('@BO3@/build/wf2/models/lit/lit.c').read() and len(b) == os.path.getsize(M + 'final2/filt.bin') and len(l) == os.path.getsize(M + 'final2/lit.bin') and len(b) % 128 == len(l) % 128 == 0
W = json.load(open(M + 'final2/part.json'))['parts']['ilists']['places']; assert W == json.load(open(M + 'live2/part.json'))['parts']['ilists']['places'] and len(W) == 153
for k in ('live', 'final'):
    d = bytearray(b); P = json.load(open(M + '%s2/part.json' % k)); S = open(M + '%s2/filt.S' % k).read(); struct.pack_into('>I', d, 4, 0 if k == 'live' else 0x3d)
    if k == 'live': struct.pack_into('>I', d, 16, WORK)
    o = open(M + '%s2/filt.bin' % k, 'rb').read(); assert o[:32] == d[:32], 'other header'
    os.makedirs(A + 'part2/' + k, exist_ok=True); open(A + 'part2/%s/filt.bin' % k, 'wb').write(d); open(A + 'part2/%s/lit.bin' % k, 'wb').write(l); assert S.count('wf2/models/part/%s2/' % k) == 2 and S.count('made by lit/mkpart2.py') == 1
    open(A + 'part2/%s/filt.S' % k, 'w', newline='\n').write(S.replace('wf2/models/part/%s2/' % k, 'wf2/attack_models_b/part2/%s/' % k).replace('made by lit/mkpart2.py', 'made by attack_models_b/mkpart2b.py'))
    P['parts']['ilists']['files'] = ['build/wf2/attack_models_b/part2/%s/filt.S' % k]; P['note'] = 'CHECKED (attack_models_a: rules; attack_models_b: course on the SPEs, command memory). ' + P['note']
    json.dump(P, open(A + 'part2/%s/part.json' % k, 'w', newline='\n'), indent=1); print(k, len(W), 'words,', len(d) + len(l), 'bytes', P['at'], P['work'])
