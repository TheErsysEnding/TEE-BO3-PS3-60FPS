"""up.py depth addr ...: tree of callers (functions) upwards, each function once"""
import sys, io, contextlib, re, struct
sys.path.insert(0, '@BO3@/build/wf1/attack_fig'); from same_elf import Elf
E = Elf('@BO3@/build/patch/zm_all10.elf'); LO, HI = 0x10200, 0xb00000
code = E.read(LO, 0xa40000 - LO); W = struct.unpack('>%dI' % (len(code) // 4), code)
call = {}
for i, w in enumerate(W):
    if w >> 26 == 18 and not w & 2:
        d = w & 0x3fffffc; d -= (d & 0x2000000) << 1; call.setdefault(LO + 4 * i + d, []).append((LO + 4 * i, w & 1))
import bisect
starts = [LO + 4 * i for i, w in enumerate(W) if (w & 0xffff0003) == 0xf8210001]      # stdu r1,-n(r1)
data = None
def fn(a): return starts[bisect.bisect_right(starts, a) - 1]
def opd(a):
    global data
    if data is None: data = E.read(0xdd40d0, 0xe00000 - 0xdd40d0) or b''
    q = data.find(struct.pack('>I', a)); return 0xdd40d0 + q if q >= 0 and q % 4 == 0 else 0
def up(a, dep, ind=0, seen=None):
    seen = seen if seen is not None else set()
    for c in sorted({fn(x) for x, l in call.get(a, ())}):
        new = c not in seen; o = opd(c); print('  ' * ind + '%x%s%s' % (c, ' opd %x' % o if o else '', '' if new else ' ...'))
        if new: seen.add(c); (dep > 1) and up(c, dep - 1, ind + 1, seen)
if __name__ == '__main__':
    for x in sys.argv[2:]: a = int(x, 16); print('==', x, 'opd %x' % opd(a)); up(a, int(sys.argv[1]))
