"""final.py: the build part: words that are changed in place in the images of the effect programs (addresses of version 19) and one block (fx.bin) that all of them share.  The first job of a program on an SPE fetches the block (loader in the room of the old memcpy, which nobody calls any more); a second job of the same program without loading finds the flag and leaves the block where it is.
out: final/fx.bin, final/fx.S, final/part.json, final/words.json (for the simulator)"""
import sys, json, struct; sys.path.insert(0, '@BO3@/build/wf1/spe_fx/ov'); import mk; from mk import *
F = D + os.environ.get('FDIR', 'final2') + '/'; os.makedirs(F, exist_ok=True)
V19 = {'fx_update_portalled': 0xd46280, 'fx_update_remaining': 0xd5ee80, 'fx_update': 0xd2f780, 'fx_spawn': 0xd77300}
def loader(at, n, size, nr, which):
    """code at `at` (16 byte border): words of the loader and [flag quad, constant quad] in front of it"""
    asm('ldr', '.text\nflag: .long 0, 0, 0, 0\nwho: .long %d, 0, 0, 0\nlqr $79,flag\n brnz $79,1f\n ila $78,%#x\n il $77,0\n wrch $16,$78\n wrch $17,$77\n .long 0x4100004c\n .long 0x6080004c\n wrch $18,$76\n ila $75,%d\n wrch $19,$75\n il $74,22\n wrch $20,$74\n il $73,0x40\n wrch $21,$73\n ilhu $72,0x40\n wrch $22,$72\n il $71,2\n wrch $23,$71\n rdch $70,$24\n lqr $69,who\n ila $68,%#x\n stqd $69,0($68)\n stqr $75,flag\n sync\n1: .long %#x\n' % (nr, LSB, size, which, 0))
    run(B + 'objcopy.exe', '-O', 'binary', '-j', '.text', O + 'out/ldr.o', O + 'out/ldr.bin'); b = bytearray(open(O + 'out/ldr.bin', 'rb').read()); b = b[:max(i for i in range(0, len(b), 4) if b[i:i + 4] == bytes(4)) + 4]; k = len(b) - 4; struct.pack_into('>I', b, k, br(at + k, LSB))
    return [struct.unpack_from('>I', b, i)[0] for i in range(0, len(b), 4)]
def make(only=None):
    J = mk.build(out='final', only=only, flags=('-O2', '-DE160'), final=True); b = open(O + 'out/final.bin', 'rb').read(); open(F + 'fx.bin', 'wb').write(b); PL = []; X = {}
    for n, q in J['prog'].items():
        g = image(n); L = [(a, o, w) for a, o, w in q['words'] if a != 0x4004]; m = next(a for a, o, w in L if P[n]['memcpy'][0] == a); at = m + 4 + 15 & ~15; W = loader(at, n, len(b), q['nr'], J['sym']['which']); assert at + 4 * len(W) <= P[n]['memcpy'][1], (n, '%x' % at, len(W))
        L = [(0x4004, struct.unpack_from('>I', g, 4)[0], br(0x4004, at + 32))] + L + [(at + 4 * i, struct.unpack_from('>I', g, at - 0x4000 + 4 * i)[0], w) for i, w in enumerate(W)]; assert len({a for a, _, _ in L}) == len(L); X[n] = L
        PL += [['%x' % (V19[n] + a - 0x4000), '%08x' % o, 'spuhi:%08x fx_block' % w if w == 0x4100004c else 'spulo:%08x fx_block' % w if w == 0x6080004c else '%08x' % w] for a, o, w in L if o != w or w in (0x4100004c, 0x6080004c)]
    open(F + 'fx.S', 'w', newline='\n').write('# common block of the changed effect programs of the SPEs (spe_fx/ov/ov.c, mk.py, final.py): %s\n.text\n.balign 128\nfx_block: .incbin "%sfx.bin"\n.balign 128\n' % (', '.join(J['prog']), F))
    json.dump({'note': 'spe_fx: ' + ', '.join(J['prog']) + ': memory of lines, words in place in the images of version 19 + one block of %d bytes; all words together' % len(b), 'at': 'd3ed00', 'work': '2c9b900', 'parts': {'fx': {'files': [F.split('bo3-patcher/')[1] + 'fx.S'], 'places': PL}}, 'variants': {'0': [], '1': ['fx']}}, open(F + 'part.json', 'w', newline='\n'), indent=1)
    json.dump({'block': len(b), 'sym': J['sym'], 'prog': {n: {'img': q['img'], 'size': q['size'], 'words': X[n]} for n, q in J['prog'].items()}}, open(F + 'words.json', 'w')); return J, PL, len(b)
def setup_final(S, names=None, block=0xd8d400, at=0x41200000):
    """for the simulator: changed copies of the images at 41200000.., the block at `block`"""
    J = json.load(open(F + "words.json")); m = S.m; m.map(at, 0x100000); m.write(block, open(F + 'fx.bin', 'rb').read()); R = {}
    for n, q in J['prog'].items():
        if names and n not in names: continue
        g = image(n); assert m.read(q['img'], q['size']) == bytes(g), n
        for a, o, w in q['words']:
            assert struct.unpack_from('>I', g, a - 0x4000)[0] == o; w = w | (block >> 16) << 7 if w == 0x4100004c else w | (block & 0xffff) << 7 if w == 0x6080004c else w; struct.pack_into('>I', g, a - 0x4000, w)
        m.write(at, bytes(g)); R[n] = (at, q['size']); at += len(g) + 0x3fff & ~0x3fff
    return R
if __name__ == '__main__':
    J, PL, z = make(); print('block', z, 'bytes, places', len(PL), {n: len(q['words']) for n, q in J['prog'].items()})
