"""mkpart.py [address] [work memory]: writes part/part.json: table maker (trimtab.c, main processor) + the words of the job fx_draw_sprite_geo (trimspe.S).  The same file serves the live test (src/partlive.py) and the patch (src/patch/mk20.py)"""
import sys, json, os; A = sys.argv[1:]; sys.argv = ['x']; import mktrim
P, b = mktrim.places(); at, wk = (A + ['d90000', '2c9e100'][len(A):])[:2]
J = dict(note='sprite borders: effect sprites are only drawn where their picture is not empty. trimtab = tables, worked out at the end of a batch of files; the other places = own code inside the job fx_draw_sprite_geo (all of them are needed together)', at=at, work=wk,
         parts=dict(trimtab=dict(files=['build/wf2/mem/trim/trimtab.c'], defs=dict(TRIMW='work+0'), zero=32, places=[['42ff70', '60000000', 'bl .trim_end']] + [['%x' % a, '%08x' % o, '%08x' % w] for a, o, w in P])), variants={'0': [], '1': ['trimtab']})
os.makedirs(mktrim.D + 'part', exist_ok=True); open(mktrim.D + 'part/part.json', 'w', newline='\n').write(json.dumps(J, indent=1).replace('[\n     "', '["').replace('",\n     "', '", "').replace('"\n    ]', '"]')); print(len(P) + 1, 'places')
