import sys; sys.argv = ['rand_bsp.py', sys.argv[1], '../world/r_add_bsp.bin', '0']; src = open('rand_bsp.py', encoding='utf8').read().replace('S.m.close()\n', ''); exec(src)
def prof(): m.call(SPUOPT, 4); return {int(l.split()[0], 16): int(l.split()[1]) for l in open(D + 'sim/out/spuprof.txt')}
for w in V: print('view %x' % w, U(w + 1808))
for w in V:
    p32(w + 1808, 4)
    for k in range(4): s = 500 + k; c = struct.unpack('>6f', m.read(BOX + 96 * s + 68, 24)); pf(w + 400 + 352 * k + 32, *[(c[q] + c[q + 3]) / 2 for q in range(3)], 9000.); poke(w + 400 + 352 * k + 13, bytes([1]))
poke(BITSA[0], b'\xff' * (4 * words)); prof(); x = struct.unpack('>32I', J[0].b); m.write(A, J[0].b); S.spudepth = 1; m.call(SPUOPT, 6, 0); m.call(SPUOPT, 11, 1); m.keep(); real(J[0], x[0x78 // 4], x[0x7c // 4], A); P = prof(); print('old: visible', P.get(0x4c88), 'light tests', P.get(0x4e00) or P.get(0x4ec0), 'hits', P.get(0x4edc), 'kind 5', P.get(0x4efc), 'culls', P.get(0x4f08), '61c8', P.get(0x61c8)); print({('%x' % a): P.get(a) for a in range(0x4e80, 0x4f20, 4) if P.get(a)}.__repr__()[:600])
print(m.read(V[0] + 400, 64).hex(' ', 4)); S.m.close()
