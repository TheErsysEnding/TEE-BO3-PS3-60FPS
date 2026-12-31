"""Import stubs of the game by library and number: imports.py [library part]; table() -> {(lib, nid): (stub code, callers)}"""
import sys, struct; sys.path.insert(0, '@BO3@/src')
from strref import *
NAME = {0x887572d5: 'cellVideoOutGetState', 0xe558748d: 'cellVideoOutGetResolution', 0x0bae8772: 'cellVideoOutConfigure', 0xa322db75: 'cellVideoOutGetResolutionAvailability', 0x15b0b0cd: 'cellVideoOutGetConfiguration', 0x75bbb672: 'cellVideoOutGetNumberOfDevice',
        0x1e930eef: 'cellVideoOutGetDeviceInfo', 0xa53d12ae: 'cellGcmSetDisplayBuffer', 0x4ae8d215: 'cellGcmSetFlipMode', 0xdc09357e: 'cellGcmSetFlip', 0x15bae46b: '_cellGcmInitBody', 0x24a1ea07: 'sys_ppu_thread_create'}
def table():
    f = e.f; ph = e.ph[0]; r = {}; cs = lambda a: f[a - ph[3] + ph[2]:f.index(b'\0', a - ph[3] + ph[2])].decode('latin1')
    for o in range(ph[2], ph[2] + ph[5] - 0x2c, 4):
        if f[o] == 0x2c and f[o + 1] == 0 and struct.unpack_from('>H', f, o + 2)[0] == 1:
            n = struct.unpack_from('>H', f, o + 6)[0]; name, nid, stub = struct.unpack_from('>3I', f, o + 0x10)
            if 0 < n < 400 and ph[3] <= name < ph[3] + ph[5] and ph[3] <= nid < ph[3] + ph[5]:
                for k in range(n): c = e.u(stub + 4 * k); r[cs(name), e.u(nid + 4 * k)] = (c, e.calls.get(c, []))
    return r
if __name__ == '__main__':
    for (l, n), (c, k) in sorted(table().items()):
        if (len(sys.argv) < 2 and n in NAME) or (len(sys.argv) > 1 and sys.argv[1] in l): print('%-16s %08x %-38s Stub %x  Aufrufer %s' % (l, n, NAME.get(n, ''), c, [(hex(x), hex(own(x))) for x in k][:8]))
