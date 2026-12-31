"""mkpart.py: the corrected part A alone (../partA/part.json) for tests: table maker (trimtab.c, main processor) + the words of the job fx_draw_sprite_geo (trimspe.S)"""
import sys, json, os; sys.argv = ['x']; import mktrim
P, b = mktrim.places()
J = dict(note='sprite borders, corrected by attack_sprite', at='d90000', work='2c9e100', parts=dict(trimtab=dict(files=['build/wf2/attack_sprite/t/trimtab.c'], defs=dict(TRIMW='work+0'), zero=32, places=[['42ff70', '60000000', 'bl .trim_end']] + [['%x' % a, '%08x' % o, '%08x' % w] for a, o, w in P])), variants={'0': [], '1': ['trimtab']})
os.makedirs(mktrim.D + '../partA', exist_ok=True); open(mktrim.D + '../partA/part.json', 'w', newline='\n').write(json.dumps(J, indent=1).replace('[\n     "', '["').replace('",\n     "', '", "').replace('"\n    ]', '"]')); print(len(P) + 1, 'places')
