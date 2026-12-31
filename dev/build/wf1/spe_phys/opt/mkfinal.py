"""mkfinal.py prefix folder name image_main_address: build part (part.json) out of the files of mkover.py: glue words + call word in place, the block of fast ways as one piece of code whose address the glue words get from the loader"""
import sys, json, struct, os
pre, out, name, main = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4], 16)
sys.path.insert(0, '..'); from lst import image
J = json.load(open(pre + '.json')); O = open(pre + '_ovl.bin', 'rb').read(); img = open(sys.argv[5], 'rb').read(); ea = int(J['ea'], 16)
old = lambda ls: struct.unpack_from('>I', img, ls - 0x4000)[0]; P = []; w = {}
for part in ('first', 'resident', 'call'): w.update({int(k, 16): int(v, 16) for k, v in J[part].items()})
hi = lo = 0
for ls, v in sorted(w.items()):
    n = '%08x' % v
    if v >> 23 == 0x82 and v >> 7 & 0xffff == ea >> 16: n = 'spuhi:%08x %s_ovl' % (v & ~0x7fff80, name); hi += 1
    elif v >> 23 == 0xc1 and v >> 7 & 0xffff == ea & 0xffff: n = 'spulo:%08x %s_ovl' % (v & ~0x7fff80, name); lo += 1
    P.append(['%x' % (main + ls - 0x4000), '%08x' % old(ls), n])
assert hi == lo == 1, (hi, lo)
os.makedirs(out, exist_ok=True); W = struct.unpack('>%dI' % (len(O) // 4), O)
open('%s/%s_ovl.S' % (out, name), 'w', newline='\n').write('# fast ways of the SPE program nuge_%s, made by opt/mkover.py; %d bytes, fetched by the program itself (glue words); must lie at a multiple of 128\n .globl %s_ovl\n%s_ovl:\n' % (name, len(O), name, name) + ''.join(' .long ' + ','.join('0x%08x' % x for x in W[k:k + 4]) + '\n' for k in range(0, len(W), 4)))
json.dump({'note': 'FINAL BUILD: fast ways of the SPE program nuge_%s: %d words in place in the image at %x (all together, no job may run while they are written) + one block of %d bytes that must lie at a multiple of 128 (the program fetches it itself, once per loading); no work memory, no registration word' % (name, len(P), main, len(O)),
  'at': sys.argv[6] if len(sys.argv) > 6 else 'd43680', 'work': '2c9e200', 'parts': {'solver' if name == 'phys' else name: {'files': ['build/wf1/spe_phys/%s/%s_ovl.S' % (os.path.basename(out), name)], 'places': P}}, 'variants': {'0': [], '1': ['solver' if name == 'phys' else name]}}, open(out + '/part.json', 'w', newline='\n'), indent=0)
print(len(P), 'places', len(O), 'bytes')
