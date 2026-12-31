"""chkfinal.py: the combined files against the tested pieces: machine code of the effect part the same as fx's own file gives at the same address, words of the jobs fx_draw and fx_draw_sprite_geo together = the tested images, no word twice"""
import os, sys, json, struct; os.environ['BUILD'] = 'bo3zm19s'; sys.argv = ['x']; sys.path[:0] = ['@BO3@/src']; import partlive as pl; H = '@BO3@/build/wf2/'; pl.O = H + 'attack_sprite/x/obj/'
E = open('@BO3@/input/EBOOT.elf', 'rb').read(); rd = lambda a, n: E[a - 0x10000:a - 0x10000 + n]
NEW = open(H + 'attack_sprite/t2/new.bin', 'rb').read(); FXD = open(H + 'attack_sprite/job/run/fxnew.img', 'rb').read()
for f, ref in (('part.json', 'part_fxp4.json'), ('part_fx3.json', 'part_fxp.json')):
    C = json.load(open(H + 'attack_sprite/' + f)); B, V, info = pl.make(C); at, wk = B[2][0], int(info['fxp']['work'], 16); R = json.load(open(H + 'fx/pd/part/' + ref)); R['at'], R['work'] = '%x' % at, '%x' % wk; B2, V2, _ = pl.make(R); print(f, 'effect part at %x: %d bytes, the same machine code as %s: %s, the same %d words: %s' % (at, len(B[2][1]), ref, B[2][1] == B2[0][1], len(V2['1']), set(V2['1']) <= set(V['1'])))
    W = dict(V['1']); O = dict(V['0'])
    for nm, base, want, stub in (('fx_draw_sprite_geo', 0xcf1d00, NEW, ()), ('fx_draw', 0xce1900, FXD, (0xcbf0, 0xcd10))):
        J = bytearray(rd(base, len(want))); n = 0
        for a, w in W.items():
            if base <= a < base + len(want): assert struct.unpack_from('>I', J, a - base)[0] == O[a]; struct.pack_into('>I', J, a - base, w); n += 1
        bad = [k for k in range(0, len(want) & ~3, 4) if J[k:k + 4] != want[k:k + 4] and k not in stub]; print('   job %s: %d words changed, %d words are not those of the tested image' % (nm, n, len(bad)))
    print('   places outside of the two jobs:', ['%x' % a for a in sorted(W) if not 0xce1900 <= a < 0xcfa814])
