"""mkpart.py program folder image label: live.json, part.json (words in place, old words out of zm_all10) and checks"""
import json, struct, sys, hashlib
R = dict(r_add_bsp=(0x1cc5700, 0xb63080), r_add_bsp_sun=(0x1cc5728, 0xb67e80), r_add_staticmodel=(0x1cc5750, 0xb6be80), r_add_staticmodel_sun=(0x1cc5778, 0xb72400), r_dpvs_dynmodel=(0x1cc58e0, 0xbe5780))
def segs(p):
    d = open(p, 'rb').read(); po = struct.unpack_from('>Q', d, 32)[0]; n = struct.unpack_from('>H', d, 56)[0]; S = []
    for i in range(n):
        t, fl, off, va, pa, fs, ms, al = struct.unpack_from('>IIQQQQQQ', d, po + 56 * i)
        if t == 1: S.append((va, fs, off))
    return d, S
def rd(e, a, n):
    for va, fs, off in e[1]:
        if va <= a < va + fs: return e[0][off + a - va:off + a - va + n]
W = '@BO3@/build/wf1/spe_ents/'
def main(name, folder, image, at):
    rec, base = R[name]; old = open('@BO3@/build/wf1/r2_waitdraw/spe/%s.bin' % name, 'rb').read(); new = open(W + folder + '/' + image + '.bin', 'rb').read(); assert len(old) == len(new)
    for f in ('zm_t36s', 'zm_t35s', 'zm_all10'):
        e = segs('@BO3@/build/patch/%s.elf' % f); assert rd(e, base, len(old)) == old, f
    P = [['%x' % (base + i), old[i:i + 4].hex(), new[i:i + 4].hex()] for i in range(0, len(old), 4) if old[i:i + 4] != new[i:i + 4]]
    json.dump(dict(name=name + ': new loop (spe_ents)', note='program at %x (record %x), changed in place; all words together (the SPE jobs must not run while they are written); nothing else' % (base, rec), places=P), open(W + folder + '/part.json', 'w', newline='\n'), indent=0)
    lab = image.rstrip('0123456789'); json.dump({'note': '%s: new loop (spe_ents). One word: program address in the module record %x+12' % (name, rec), 'at': at, 'work': '2c9e200', 'parts': {lab: {'files': ['build/wf1/spe_ents/%s/%s.S' % (folder, lab)], 'places': []}}, 'variants': {'0': [], '1': [lab]}}, open(W + folder + '/live.json', 'w', newline='\n'), indent=1)
    print(name, 'word %x: old %x new %s' % (rec + 12, base, at), 'size', len(new), 'places', len(P), P[0][0], P[-1][0], 'md5', hashlib.md5(new).hexdigest())
if __name__ == '__main__': main(*sys.argv[1:5])
