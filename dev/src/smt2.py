"""Hardware thread priority through switch words: server low / main high"""
import sys; sys.path.insert(0, '@BO3@/src'); from abw import *; import ldfile, smt, struct
WS, WM, ST = 0x32a80200, 0x32a80204, 0xdcf000
def stub(w, op): return [0x3d800000 | w >> 16, 0x818c0000 | w & 0xffff, 0x2c0c0000, 0x4d820020, op, 0x4e800020]
nop = lambda *R: [b for a, e in R for b in nops(a, e)]
f0 = open('@BO3@/build/patch/zm_all2.elf', 'rb').read(); po = struct.unpack_from('>Q', f0, struct.unpack_from('>Q', f0, 32)[0] + 8)[0]; u = lambda a: struct.unpack_from('>I', f0, a - 0x10000 + po)[0]
def nops(a, n):
    """nops right behind a call: the link register is free there"""
    return [b for b in range(a, a + n, 4) if u(b) == 0x60000000 and (u(b - 4) >> 26 == 18 and u(b - 4) & 1 or u(b - 4) == 0x4e800421)]
SRV = [b for n in smt.S for b in smt.S[n]] + nops(0x5e7f48, 0x200)
MAIN = nops(0xe48d0, 0x1500) + nops(0x16dee0, 0x2000) + nops(0xd1288, 0xa00) + nops(0x41d668, 0x1800) + nops(0x118ac8, 0x900) + nops(0x3e72e0, 0x220) + nops(0xe2630, 0x800)
if __name__ == '__main__':
    print(len(SRV), len(MAIN), 'Stellen'); srv = [b for b in SRV if u(b - 4) >> 26 == 18 and u(b - 4) & 1]; f = ftp()
    B = [ldfile.words(ST, *stub(WS, 0x7c210b78)), ldfile.words(ST + 32, *stub(WM, 0x7c631b78))] + [ldfile.words(a, bl(a, ST)) for a in srv] + [ldfile.words(a, bl(a, ST + 32)) for a in MAIN]
    print(send(f, 'w32 %x 0; w32 %x 0' % (WS, WM), 20)[-60:]); print(ldfile.load(f, B).strip()[-90:])
    abw(f, [('normal', 'w32 %x 0; w32 %x 0' % (WS, WM)), ('Server niedrig', 'w32 %x 1; w32 %x 0' % (WS, WM)), ('Hauptthread hoch', 'w32 %x 0; w32 %x 1' % (WS, WM)), ('beides', 'w32 %x 1; w32 %x 1' % (WS, WM))], 14, 1500)
    print(ldfile.load(f, [ldfile.words(a, 0x60000000) for a in srv + MAIN]).strip()[-90:]); f.quit()
