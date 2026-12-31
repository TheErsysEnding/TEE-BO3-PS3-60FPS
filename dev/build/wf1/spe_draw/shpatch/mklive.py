"""mklive.py: copy_words.json -> live.json (variant 1 = the new code in the dead function, without the switch word) and part.json (everything, final form)"""
import json, struct
H = '@BO3@/build/wf1/spe_draw/shpatch/'; IMG = 0xbe8680; W = {int(k, 16): v for k, v in json.load(open(H + 'copy_words.json')).items()}
P = [['%x' % (IMG + a - 0x4000), o, n] for a, (o, n) in sorted(W.items()) if o != n]; SW = '%x' % (IMG + 0x100); sw = next(p for p in P if p[0] == SW)
json.dump({'at': 'db0000', 'work': '2c9e200', 'parts': {'shcopy': {'files': ['build/wf1/spe_draw/shpatch/mark.S'], 'places': [p for p in P if p[0] != SW]}}, 'variants': {'0': [], '1': ['shcopy']}}, open(H + 'live.json', 'w', newline='\n'), indent=0)
json.dump({'parts': {'shcopy': {'files': [], 'places': P}}}, open(H + 'part.json', 'w', newline='\n'), indent=0)
print(len(P), 'words, switch', sw)
