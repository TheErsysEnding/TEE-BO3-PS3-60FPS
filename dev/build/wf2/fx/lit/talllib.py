"""talllib.py: everything out of a finished build (env TALL = path of the ELF, parts list beside it): bytes, my part, post's nd part, the drawing job with and without my words"""
import os, struct, json, sys
TALL = os.environ.get('TALL', '@BO3@/build/patch/zm_talls.elf'); _E = open(TALL, 'rb').read(); _S = [struct.unpack_from('>2I6Q', _E, struct.unpack_from('>Q', _E, 32)[0] + 56 * i) for i in range(struct.unpack_from('>H', _E, 56)[0])]
_O = open('@BO3@/input/EBOOT.elf', 'rb').read(); _SO = [struct.unpack_from('>2I6Q', _O, struct.unpack_from('>Q', _O, 32)[0] + 56 * i) for i in range(struct.unpack_from('>H', _O, 56)[0])]
def _rd(E, S, a, n):
    for t, fl, o, v, p, fs, ms, al in S:
        if t == 1 and v <= a and a + n <= v + ms: b = E[o + a - v:o + a - v + n] if a - v < fs else b''; b = b[:max(0, fs - (a - v))]; return b + bytes(n - len(b))
    return None
rd = lambda a, n: _rd(_E, _S, a, n); rd0 = lambda a, n: _rd(_O, _SO, a, n); u32 = lambda a: struct.unpack('>I', rd(a, 4))[0]
J = json.load(open(TALL.replace('.elf', '.parts.json'))); P = J['parts']; MINE, ND = P['fxl_fxl'], P.get('fxp_ndz'); AT, SIZE, WORK = int(MINE['at'], 16), MINE['size'], int(MINE['work'], 16); SYM = {k: int(v, 16) for k, v in MINE['sym'].items()}
PLACES = json.load(open('@BO3@/build/wf2/fx/lit/pc/part/part_marks_nd.json'))['parts']['fxl']['places']; EXE, LEN = 0xb81e80, 0x20660
def job(mine=True):
    """the program r_draw_lit of the build; mine False: my words back to the old ones"""
    d = bytearray(rd(EXE, LEN))
    if not mine:
        for a, o, w in PLACES:
            a = int(a, 16)
            if EXE <= a < EXE + LEN: struct.pack_into('>I', d, a - EXE, int(o, 16))
    return bytes(d)
