"""togg.py new.elf base.elf config.json part[,part] : commands that switch a built-in part off and on in the running game: two lines, 'aus' = words of base.elf at the part's places, 'an' = words of new.elf (for parts with few places; as variants of stepts.py / statab.py)"""
import sys, json, struct
def words(p):
    b = open(p, 'rb').read(); S = []
    for i in range(struct.unpack_from('>H', b, 56)[0]):
        t, fl, off, va, pa, fs, ms, al = struct.unpack_from('>IIQQQQQQ', b, struct.unpack_from('>Q', b, 32)[0] + 56 * i)
        if t == 1 and fs: S.append((va, off, fs))
    def g(a):
        for va, off, fs in S:
            if va <= a < va + fs: return struct.unpack_from('>I', b, off + a - va)[0]
        raise SystemExit('%x not in %s' % (a, p))
    return g
if __name__ == '__main__':
    n, o = words(sys.argv[1]), words(sys.argv[2]); J = json.load(open(sys.argv[3])); A = [int(p[0], 16) for k in sys.argv[4].split(',') for p in J['parts'][k]['places']]
    for t, g in (('aus', o), ('an', n)): print(t + '=' + ','.join('code %x %08x' % (a, g(a)) for a in A))
