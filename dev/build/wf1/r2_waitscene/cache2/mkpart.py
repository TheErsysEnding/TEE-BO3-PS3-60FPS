"""mkpart.py: the second form of the memory of lines as a build part (same form as build/live/v20/part_cache.json: 200 words in the image at its place of version 19, extension wherever the build puts it)"""
import json
X = '@BO3@/build/wf1/r2_waitscene/cache2/'; IMG = 0xda5280; W = json.load(open(X + 'words.json')); old = open('@BO3@/build/wf1/r2_waitscene/spe_entity_offload_spu.bin', 'rb').read()
n = len(open(X + 'ext.bin', 'rb').read())
open(X + 'sc_ext.S', 'w', newline='\n').write('.text\n.balign 128\n.globl sc_ext\nsc_ext: .incbin "%sext.bin"\n.balign 128\n' % X)
P = []
for a in sorted(W, key=lambda x: int(x, 16)):
    o, w = W[a]; k = int(a, 16) - 0x4000; assert old[k:k + 4].hex() == o; v = int(w, 16)
    if a == '1f648': assert v & 0xff80007f == 0x41000004 and v >> 7 & 0xffff == 0xd8; w = 'spuhi:41000004 sc_ext'
    if a == '1f650': assert v & 0xff80007f == 0x60800004 and v >> 7 & 0xffff == 0x4400; w = 'spulo:60800004 sc_ext'
    P.append(['%x' % (IMG + k), o, w])
json.dump({'note': 'r2_waitscene: memory of lines in entity_offload_spu, second form (d3ed00 = image da5280 + local store - 4000)', 'at': 'd3ed00', 'work': '2c9b900', 'parts': {'cache': {'files': ['build/wf1/r2_waitscene/cache2/sc_ext.S'], 'places': P}}}, open(X + 'part.json', 'w', encoding='utf8', newline='\n'), indent=1)
print('part.json', len(P), 'places, extension', n, 'bytes; loader words', [p for p in P if ' ' in p[2]])
