"""mkpart.py: writes live/part.json (running game) and part/part.json (patch) from mkpiece.build()"""
import json, sys; sys.path[:0] = ['@BO3@/build/wf2/fx/lit/pc']; import mkpiece
R = mkpiece.build(); P = [['%x' % a, '%08x' % o, w if type(w) is str else '%08x' % w] for a, o, w in R['words']]
note = 'own code in the drawing job r_draw_lit: 1. particle clouds (rain, snow, dust: 4 to 6 per picture on zm_zod, always 1024 drops = 2048 triangles each) only where the camera looks; 2. the marks per draw of the effect programs (fxp) reach the draws. Work word 0: 1 = clouds as the game draws them, 2 = no marks, 4 = no clouds at all (only for measurements), 0 = both on.'
F = ['build/wf2/fx/lit/pc/fxl.S', 'build/wf2/fx/lit/pc/cldset.c']; D = {'CLW': 'work+0'}
MK17 = [q for q in json.load(open('@BO3@/build/wf2/fx/pd/part/part_fxd_live.json'))['parts']['fxd']['places'] if ' ' not in q[2]]; assert len(MK17) == 17     # the job fx_draw writes the marks into the surfaces (in the patch these words belong to the part fxp)
def put(p, J): open(p, 'w', newline='\n').write(json.dumps(J, indent=1) + '\n')
put('@BO3@/build/wf2/fx/lit/pc/live/part.json', dict(note=note + ' Live form: words 1, then once mcall .cld_live 32b7e000 (makes the copy of the drops).', at='d42000', work='2c9e700', parts=dict(fxl=dict(files=F, defs=D, zero=16, places=P + MK17)), variants={'0': [], '1': ['fxl']}))
PP = [['3e4f44', '38603080', '38604880'], ['3e5260', 'e8010160', 'b .cld_new']] + P; FN = note + ' Form for the patch: the buffer of the game gets 6144 bytes more (3e4f44), the copy is made at the end of the function that fills it (3e5260).'
put('@BO3@/build/wf2/fx/lit/pc/part/part.json', dict(note=FN + ' THIS FILE: only the clouds (work word 0 starts with 2), fits beside every version of fxp.', at='d42000', work='2c9e700', parts=dict(fxl=dict(files=F, defs=D, zero=16, final={'CLW': 2}, places=PP)), variants={'0': [], '1': ['fxl']}))
put('@BO3@/build/wf2/fx/lit/pc/part/part_marks.json', dict(note=FN + ' THIS FILE: clouds and marks per draw; ONLY together with fxp from build/wf2/fx/pd/part/part_fxp.json or part_fxp4.json (or attack_sprite/part.json), because only these programs know the number -1.', at='d42000', work='2c9e700', parts=dict(fxl=dict(files=F, defs=D, zero=16, places=PP)), variants={'0': [], '1': ['fxl']}))
print(len(P), 'words in the job,', R['n'], 'bytes')
