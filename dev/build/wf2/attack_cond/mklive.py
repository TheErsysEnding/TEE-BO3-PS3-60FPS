"""mklive.py [build]: live_cd.json = my repairs of C and D as a live test over a build that already has post's mask and the word 3cec20 inside (default bo3zmt34s): the old words are read from build/<build>.elf.
Also part_cd.json = C + D alone for the recipe (old words of version 19): takes the place of the entry 'mask', and the line 3cec20 leaves words20.json; everything else of the recipe can stay as it is"""
import json, struct, sys
A = '@BO3@/build/wf2/attack_cond/'; BU = sys.argv[1] if len(sys.argv) > 1 else 'bo3zmt34s'; P = json.load(open(A + 'parts_cd.json')); E = open('@BO3@/build/%s.elf' % BU, 'rb').read()
S = [struct.unpack_from('>2I6Q', E, struct.unpack_from('>Q', E, 32)[0] + 56 * i) for i in range(5)]
def old(a):
    for t, fl, o, v, p, fs, ms, al in S:
        if t == 1 and v <= a < v + fs: return struct.unpack_from('>I', E, o + a - v)[0]
R = json.loads(json.dumps(P)); R['note'] = "attack_cond: C + D alone (mask2.S, far.S). In the recipe: instead of post/part/part_mask.json, and without the line 3cec20 in live/words20.json"; R['variants'] = {'0': [], '1': ['mask', 'far']}; json.dump(R, open(A + 'part_cd.json', 'w', newline='\n'), indent=1)
for n, p in P['parts'].items():
    for q in p['places']: q[1] = '%08x' % old(int(q[0], 16))
at = int(P['at'], 16); assert 0xd3e580 <= at < 0xd46280 - 0x400           # free in both builds: bo3zmt34s and the final layout bo3zmt34m (lead, 00:59)
P['note'] = "live test over the build %s (it has post's mask and the word 3cec20 inside; code only in d3e600..d3e8c8, free in the final layout too). words 0 = the build as it is, 1 = both repairs, 2 = mask alone, 3 = far alone. Switch of far while words 1 or 3 is on: w32 2c9e480 1 = colour cleared as in the game, 0 = new" % BU
P['variants'] = {'0': [], '1': ['mask', 'far'], '2': ['mask'], '3': ['far']}; json.dump(P, open(A + 'live_cd.json', 'w', newline='\n'), indent=1); print(BU, {n: p['places'] for n, p in P['parts'].items()})
