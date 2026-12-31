"""makes walk/walk.S: the lists of entities in the two walks through the entity tree of the client (192c40 movement, 192278 rays)"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); from sched import *
D = '@BO3@/build/wf1/r2_rays/walk/'; LAT.setdefault('vcmpequw', 4)
def ops(s, **k): return [re.sub(r'\{(\w+)\}', lambda q: str(k[q.group(1)]), x.strip()) for x in s.strip().split('\n') if x.strip()]
# constants: v19 begin, v18 way D, v17 |D|, v16 D.yzx, v15 |D|.yzx, v14/v13 smaller/larger end of the way up to the nearest hit, v12/v8 half sizes of the body (small and large side), v11 order yzx, v10 0.5, v9 -0.0, v24 any hit
LOAD = """
 lvlx %a{n},r0,{p}
 lvrx %c{n},r3,{p}
 lvlx %b{n},r4,{p}
 lvrx %d{n},r5,{p}
 vor %mi{n},%a{n},%c{n}
 vor %me{n},%b{n},%d{n}"""
MOVE = """
 vsldoi %ma{n},%me{n},%me{n},4
 vaddfp %mn{n},%mi{n},v12
 vaddfp %mx{n},%ma{n},v8"""
RAY = """
 vsldoi %mx{n},%me{n},%me{n},4"""
# the operations of 5a1e04, same order and rounding
TEST = """
 vsubfp %u{n},v14,%mx{n}
 vsubfp %w{n},{mn}{n},v13
 vmaxfp %m{n},%u{n},%w{n}
 vaddfp %cs{n},%mx{n},{mn}{n}
 vsubfp %hs{n},%mx{n},{mn}{n}
 vcmpgtfp %g{n},v9,%m{n}
 vmaddfp %e{n},%cs{n},v10,v9
 vmaddfp %h{n},%hs{n},v10,v9
 vsubfp %r{n},v19,%e{n}
 vperm %hy{n},%h{n},%h{n},v11
 vperm %ry{n},%r{n},%r{n},v11
 vmaddfp %p1{n},%h{n},v15,v9
 vmaddfp %p2{n},%hy{n},v17,v9
 vmaddfp %p3{n},%r{n},v16,v9
 vmaddfp %p4{n},%ry{n},v18,v9
 vaddfp %s1{n},%p1{n},%p2{n}
 vsubfp %s2{n},%p3{n},%p4{n}
 vandc %s3{n},%s2{n},v9
 vsubfp %s{n},%s1{n},%s3{n}
 vcmpgefp %q{n},%s{n},v9
 vand %ok{n},%g{n},%q{n}"""
END = ops("""
 lvx %pk,r7,r8
 vspltisw %one,-1
 vperm %z,%ok0,%ok1,%pk
 vcmpequw v25,%z,%one""")
F = ['v%d' % i for i in range(8)] + ['v20', 'v21', 'v22', 'v23']
def block(kind):
    o = []
    for n, p in ((0, 'r6'), (1, 'r9')): o += ops(LOAD, n=n, p=p) + ops(MOVE if kind == 'move' else RAY, n=n)
    for n in (0, 1): o += ops(TEST, n=n, mn='%mn' if kind == 'move' else '%mi')
    return '\n'.join(num(l) for l in schedule(o + END, F, 1, kind)[0])
T = open(D + 'walk.txt', encoding='utf8').read().replace('@MOVE@', block('move')).replace('@RAY@', block('ray'))
open(D + 'walk.S', 'w', encoding='utf8', newline='\n').write(T)
