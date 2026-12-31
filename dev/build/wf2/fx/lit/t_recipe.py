"""t_recipe.py: sprite borders + effect programs in pass order (attack_sprite/part.json) + rain and marks inside r_draw_lit (part_marks.json) as ONE config over version 19: old words right, no word twice, sizes; order v4 and models final2 beside it"""
import os, sys, json; os.environ['BUILD'] = 'bo3zm19s'; sys.argv = ['x']; sys.path[:0] = ['@BO3@/src', '@BO3@/src/layout']; import partlive as pl
W = '@BO3@/build/wf2/'; pl.O = W + 'fx/lit/x/rec/'; os.makedirs(pl.O, exist_ok=True); P = {}
ORD = ('ord', 'attack_order4/final/part.json'); MOD = ('mod', 'attack_models_b/part2/final/part.json')
SETS = {'fxp4': (('spr', 'attack_sprite/part.json'), ('fxl', 'fx/lit/pc/part/part_marks.json'), ORD, MOD), 'nd': (('spr', 'attack_sprite/part2/part.json'), ('nd', 'post/nd/final/part.json'), ('fxl', 'fx/lit/pc/part/part_marks_nd.json'), ORD, MOD)}
for n, f in SETS[os.environ.get('SET', 'fxp4')]:
    J = json.load(open(W + f))
    for k, v in J['parts'].items(): P['%s_%s' % (n, k)] = dict(v)
C = dict(at='d66000', work='2c9b900', final=True, parts=P, variants={'0': [], '1': list(P)})
try: B, V, info = pl.make(C); print('blocks', [('%x' % a, len(b)) for a, b in B], 'words', len(V['1']))
except AssertionError as e: print('ASSERT', str(e)[:600])
