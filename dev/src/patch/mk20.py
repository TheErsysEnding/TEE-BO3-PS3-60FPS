"""mk20.py config.json out.elf [in=elf] [nodirect] [hi=d46280|all7]     Version 20 out of version 19: moves the first SPE program (fx_add_mark, 104 KB; hi=d46280: also the second one, fx_update, together 195 KB) into the unused third segment, puts the new parts into the freed room,
their work memory behind the data (2c96300..2ca0000) and leads every call straight into the new code. "words": [[address, old, new], ...] in the config = data words that change for good."""
import sys, json, struct, os; sys.stdout.reconfigure(encoding='utf8', errors='replace'); A = sys.argv[1:]; sys.path[:0] = ['@BO3@/src', '@BO3@/src/layout', '@BO3@/src/patch']
from move import move, LO, DELTA; import addparts as AP; from seg import off
def make(cfg, src='@BO3@/build/patch/zm_all10.elf', straight=True, all7=False, HI=0xd2f780):
    f = open(src, 'rb').read(); f, lo, hi = move(f) if all7 else move(f, HI); C = json.load(open(cfg)); start = lo + 0x7f & ~0x7f
    f, J = AP.add(f, [cfg], start, (lo, hi, DELTA)); end = max(int(p['at'], 16) + p['size'] for p in J.values()); assert end <= hi, 'too much code: %d bytes over' % (end - hi); f = bytearray(f)
    for a, old, new in C.get('words', []):
        a = int(a, 16); x = struct.unpack_from('>I', f, off(f, a))[0]; assert x == int(old, 16), 'at %x stands %08x' % (a, x); struct.pack_into('>I', f, off(f, a), int(new, 16))
    n = {}
    if straight: f, n = AP.direct(bytes(f), (0xdc3700, 0xdd0000), (lo, hi))
    print('new code %x..%x (%d KB), free up to %x: %d KB' % (start, end, end - start >> 10, hi, hi - end >> 10)); return bytes(f), J, n
if __name__ == '__main__':
    s = next((x[3:] for x in A if x.startswith('in=')), '@BO3@/build/patch/zm_all10.elf'); f, J, n = make(A[0], s, 'nodirect' not in A, 'all7' in A, int(next((x[3:] for x in A if x.startswith('hi=')), 'd2f780'), 16)); open(A[1], 'wb').write(f)
    json.dump(dict(config=os.path.abspath(A[0]).replace(os.sep, '/'), parts=J, direct={'%x' % k: ['%x' % x for x in v] for k, v in n.items()}), open(os.path.splitext(A[1])[0] + '.parts.json', 'w', newline='\n'), indent=1)
