"""mkpartb.py: both forms of the part with the common filter filt/filt.bin (author's program + corrections of attack_models_a + guards of attack_models_b).
The 100 words for the three drawing jobs are the author's (../models/part/final/part.json, unchanged); only the program differs.
 part/live/part.json   running game (partlive.py): filter at d98000, counters at 2c9e600, switch = word d98004 (0 off, 1 depth pass + weapon's depth, 4 fixed models, 8 walls, d all, +2 count)
 part/final/part.json  patch (addparts.py): may lie anywhere (multiple of 128), all on, no counters, no work memory"""
import json, struct, os
A = '@BO3@/build/wf2/attack_models_b/'; M = '@BO3@/build/wf2/models/part/'; AT, WORK = 0xd98000, 0x2c9e600
b = bytearray(open(A + 'filt/filt.bin', 'rb').read()); assert struct.unpack_from('>8I', b) == (0x0de715f1, 13, 3, 0x300000, 0, 0, 0, 0) and len(b) % 128 == 0 and 0x4000 < len(b) <= 0x8000
W = json.load(open(M + 'final/part.json'))['parts']['ilists']['places']; assert W == json.load(open(M + 'live/part.json'))['parts']['ilists']['places'] == json.load(open('@BO3@/build/wf2/attack_models_a/part/final/part.json'))['parts']['ilists']['places'] and len(W) == 100
for k in ('live', 'final'):
    d = bytearray(b); P = json.load(open(M + '%s/part.json' % k)); S = open(M + '%s/filt.S' % k).read()
    if k == 'live': struct.pack_into('>I', d, 4, 0); struct.pack_into('>I', d, 16, WORK)
    os.makedirs(A + 'part/' + k, exist_ok=True); open(A + 'part/%s/filt.bin' % k, 'wb').write(d); assert S.count('wf2/models/part/%s/filt.bin' % k) == 1 and S.count('made by mkpart.py') == 1
    open(A + 'part/%s/filt.S' % k, 'w', newline='\n').write(S.replace('wf2/models/part/', 'wf2/attack_models_b/part/').replace('made by mkpart.py', 'made by attack_models_b/mkpartb.py'))
    P['parts']['ilists']['files'] = ['build/wf2/attack_models_b/part/%s/filt.S' % k]; P['parts']['ilists']['places'] = W
    P['note'] = 'CORRECTED (attack_models_a: rules; attack_models_b: limit of the command memory, addresses outside of the memory). ' + P['note']
    json.dump(P, open(A + 'part/%s/part.json' % k, 'w', newline='\n'), indent=1); print(k, len(W), 'words,', len(d), 'bytes', P['at'], P['work'])
