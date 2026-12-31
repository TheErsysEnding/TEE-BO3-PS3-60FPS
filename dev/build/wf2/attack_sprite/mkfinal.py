"""mkfinal.py: the two parts in one file.
part.json      = for the patch: trimtab (sprite borders, second form, corrected) + fxp (effect programs in pass order + marks per draw, fx's part_fxp4.json as it is); takes the place of trim@... and fxp@... in the recipe
part_fx3.json  = the same with the effect programs of part_fxp.json (order of the instructions as in version 20)
live_<build>.json = live test: words over a build that is running.  bo3zmt34s: both parts; builds that already hold the sprite borders: only the marks per draw (hooks + 17 words in the job fx_draw).
Work memory: trimtab 2c9e100 (32 bytes used, 256 kept free, so that the switch word of the marks per draw stays at 2c9e200 as in all commands of fx)."""
import json, os; H = '@BO3@/build/wf2/'; O = H + 'attack_sprite/'
def rd(f): return json.load(open(H + f, encoding='utf8'))
def out(name, J):
    s = json.dumps(J, indent=1); s = s.replace('[\n     "', '["').replace('",\n     "', '", "').replace('"\n    ]', '"]').replace('[\n    "', '["').replace('",\n    "', '", "').replace('"\n   ]', '"]'); json.loads(s); open(O + name, 'w', newline='\n').write(s); print(name, {n: len(p['places']) for n, p in J['parts'].items()})
T = rd('attack_sprite/part2/part.json')['parts']['trimtab']
def own(p): return dict(p, files=[x.replace('build/wf2/fx/pd/c/', 'build/wf2/attack_sprite/fxp/') for x in p['files']])      # frozen copies of fx's sources: exactly what was tested
def both(src): p = own(rd(src)['parts']['fxp']); A = {q[0] for q in T['places']} & {q[0] for q in p['places']}; assert not A, A; return dict(trimtab=T, fxp=p)
N = 'SPRITE BORDERS (second form, corrected by attack_sprite) + EFFECT PROGRAMS with MARKS PER DRAW (fx). In the recipe this file takes the place of trim@... and fxp@... . The two parts do not need each other. trimtab = tables worked out at the end of a batch of files + 308 own words in the job fx_draw_sprite_geo; fxp = 8 effect programs exchanged at the end of a batch of files, two hooks in the loop 3ddd78 and 17 words in the job fx_draw (switch word of fxp: 0 = all, 8 = marks of the material only, as in version 20).'
V = {'0': [], '1': ['trimtab', 'fxp'], '2': ['fxp'], '3': ['trimtab']}
out('part.json', dict(note=N, at='d90000', work='2c9e100', parts=both('fx/pd/part/part_fxp4.json'), variants=V))
out('part_fx3.json', dict(note=N + ' (effect programs in the old order of instructions)', at='d90000', work='2c9e100', parts=both('fx/pd/part/part_fxp.json'), variants=V))
D = own(rd('fx/pd/part/part_fxd_live.json')['parts']['fxd']); L = rd('attack_sprite/part2/live_bo3zmt34s.json')['parts']['trimtab']; L = dict(L, zero=256); assert not {q[0] for q in L['places']} & {q[0] for q in D['places']}
out('live_bo3zmt34s.json', dict(note='LIVE over bo3zmt34s: sprite borders second form + marks per draw. words 1 = both, 2 = only the marks per draw, 3 = only the sprite borders, 0 = the build as it is.', at='d90000', work='2c9e100', parts=dict(trimtab=L, fxd=D), variants={'0': [], '1': ['trimtab', 'fxd'], '2': ['fxd'], '3': ['trimtab']}))
out('live_bo3zmt35s.json', dict(note='LIVE over bo3zmt35s, which already holds the sprite borders (second form): only the marks per draw, the same as fx/pd/part/part_fxd_live.json.', at='d3f000', work='2c9e200', parts=dict(fxd=D), variants={'0': [], '1': ['fxd']}))
