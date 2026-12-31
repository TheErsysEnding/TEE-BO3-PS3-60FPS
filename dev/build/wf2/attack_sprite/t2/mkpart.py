"""mkpart.py [address] [work memory]: writes part2/part.json (patch: old words = the game's) and part2/live_<build>.json (live test over a build that already contains the first form: old words = the words of that build).
Parts: trimtab (trimtab.c, main processor) + the words of the job fx_draw_sprite_geo (trimspe.S)"""
import sys, json, os, struct; A = sys.argv[1:]; sys.argv = ['x']; sys.path.insert(0, '@BO3@/build/wf2/attack_sprite/t2'); import mktrim
P, b = mktrim.places(); at, wk = (A + ['d90000', '2c9e100'][len(A):])[:2]; O = '@BO3@/build/wf2/attack_sprite/part2/'
note = 'sprite borders, second form, corrected by attack_sprite: effect sprites are only drawn where their picture is not empty (also turned sprites without soft edge, and per brightness of the sprite; margin = 3.3 pixels worked out from the angle of the camera). trimtab = tables, worked out at the end of a batch of files; the other places = own code inside the job fx_draw_sprite_geo (all of them are needed together).'
PL = [['42ff70', '60000000', 'bl .trim_end']] + [['%x' % a, '%08x' % o, '%08x' % w] for a, o, w in P]
def out(name, places, note):
    J = dict(note=note, at=at, work=wk, parts=dict(trimtab=dict(files=['build/wf2/attack_sprite/t2/trimtab.c'], defs=dict(TRIMW='work+0'), zero=32, places=places)), variants={'0': [], '1': ['trimtab']})
    open(O + name, 'w', newline='\n').write(json.dumps(J, indent=1).replace('[\n     "', '["').replace('",\n     "', '", "').replace('"\n    ]', '"]'))
out('part.json', PL, note); print(len(PL), 'places')
GAME = mktrim.b0 if hasattr(mktrim, 'b0') else b; first = json.load(open('@BO3@/build/wf2/attack_sprite/partA/part.json'))['parts']['trimtab']['places']; F = {int(a, 16): (o, n) for a, o, n in first}
for bn in [x for x in os.environ.get('LIVE', 'bo3zmt34s bo3zmt34m').split() if x]:
    f = '@BO3@/build/%s.elf' % bn
    if not os.path.exists(f): continue
    E = open(f, 'rb').read(); S = [struct.unpack_from('>2I6Q', E, struct.unpack_from('>Q', E, 32)[0] + 56 * i) for i in range(struct.unpack_from('>H', E, 56)[0])]
    word = lambda a: next(struct.unpack_from('>I', E, o + a - v)[0] for t, fl, o, v, p, fs, ms, al in S if t == 1 and v <= a < v + fs)
    Q = [list(p) for p in PL]; have = {int(p[0], 16) for p in Q}; Q += [['%x' % a, n, o] for a, (o, n) in F.items() if a not in have]; n = 0
    for p in Q:
        a = int(p[0], 16); w = word(a); f1 = F.get(a); assert f1 is None or f1[1].startswith('bl') or int(f1[1], 16) == w, '%s: at %x the build does not have the first form (%08x)' % (bn, a, w); n += '%08x' % w != p[1]; p[1] = '%08x' % w
    out('live_%s.json' % bn, Q, note + ' LIVE over ' + bn + ' (which has the first form inside).'); print(bn, len(Q), 'places,', n, 'old words are not the game\'s')
